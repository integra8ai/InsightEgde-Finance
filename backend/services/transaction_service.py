"""
Transaction service for fraud detection and anomaly analysis
"""

import statistics
import numpy as np
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

from backend.models.models import Transaction, User, UserPreferences, RiskAlert
from backend.config.settings import settings


class TransactionService:
    def __init__(self):
        # ML models for anomaly detection
        self.anomaly_detector = IsolationForest(contamination=0.1, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
    
    def analyze_user_transactions(self, db: Session, user_id: int, fraud_threshold: float):
        """Analyze transactions for fraud/anomaly detection"""
        try:
            # Get user's recent transactions (last 90 days)
            since_date = datetime.utcnow() - timedelta(days=90)
            
            transactions = db.query(Transaction).filter(
                Transaction.user_id == user_id,
                Transaction.date >= since_date
            ).order_by(Transaction.date).all()
            
            if len(transactions) < 10:  # Need sufficient data for analysis
                self._create_sample_transactions(db, user_id)
                transactions = db.query(Transaction).filter(
                    Transaction.user_id == user_id
                ).order_by(Transaction.date).all()
            
            # Extract features for anomaly detection
            features = self._extract_transaction_features(transactions)
            
            if len(features) > 0:
                # Train or update the anomaly detection model
                self._train_anomaly_detector(features)
                
                # Detect anomalies
                anomalies = self._detect_anomalies(features)
                
                # Update transactions with risk scores
                self._update_transaction_risk_scores(db, transactions, anomalies)
                
                # Create alerts for high-risk transactions
                self._create_risk_alerts(db, transactions, fraud_threshold)
                
        except Exception as e:
            print(f"Error analyzing transactions for user {user_id}: {str(e)}")
    
    def _extract_transaction_features(self, transactions: List[Transaction]) -> np.ndarray:
        """Extract features for anomaly detection"""
        features = []
        
        for transaction in transactions:
            # Basic features
            amount = transaction.amount
            
            # Time-based features
            hour = transaction.date.hour
            day_of_week = transaction.date.weekday()
            days_since_epoch = (transaction.date - datetime(1970, 1, 1)).days
            
            # Historical features (calculated from transaction history)
            historical_amounts = [t.amount for t in transactions if t.id != transaction.id]
            
            if historical_amounts:
                historical_mean = statistics.mean(historical_amounts)
                historical_std = statistics.stdev(historical_amounts) if len(historical_amounts) > 1 else 1
                
                # Z-score for amount deviation
                z_score = (amount - historical_mean) / historical_std if historical_std > 0 else 0
                
                # Percentile rank
                percentile = statistics.quantiles(historical_amounts, n=100)[int((amount / max(historical_amounts)) * 100)]
            else:
                z_score = 0
                percentile = 50
            
            feature_vector = [
                amount,
                np.log1p(amount),  # Log transformation for amount
                hour,
                day_of_week,
                days_since_epoch,
                z_score,
                percentile / 100.0  # Normalize to 0-1
            ]
            
            features.append(feature_vector)
        
        return np.array(features)
    
    def _train_anomaly_detector(self, features: np.ndarray):
        """Train the anomaly detection model"""
        try:
            # Normalize features
            normalized_features = self.scaler.fit_transform(features)
            
            # Train isolation forest
            self.anomaly_detector.fit(normalized_features)
            self.is_trained = True
            
        except Exception as e:
            print(f"Error training anomaly detector: {str(e)}")
    
    def _detect_anomalies(self, features: np.ndarray) -> np.ndarray:
        """Detect anomalous transactions"""
        if not self.is_trained or len(features) == 0:
            return np.zeros(len(features))
        
        try:
            # Normalize features
            normalized_features = self.scaler.transform(features)
            
            # Predict anomalies (-1 for anomaly, 1 for normal)
            predictions = self.anomaly_detector.predict(normalized_features)
            
            # Convert to binary (1 for anomaly, 0 for normal)
            anomalies = np.where(predictions == -1, 1, 0)
            
            return anomalies
            
        except Exception as e:
            print(f"Error detecting anomalies: {str(e)}")
            return np.zeros(len(features))
    
    def _update_transaction_risk_scores(self, db: Session, transactions: List[Transaction], anomalies: np.ndarray):
        """Update transactions with risk scores"""
        try:
            for i, (transaction, is_anomaly) in enumerate(zip(transactions, anomalies)):
                # Calculate risk score based on multiple factors
                risk_score = 0.0
                
                # Anomaly detection score
                if is_anomaly:
                    risk_score += 0.6
                
                # Amount-based risk
                if transaction.amount > 1000:
                    risk_score += 0.2
                elif transaction.amount > 500:
                    risk_score += 0.1
                
                # Time-based risk (late night transactions)
                if transaction.date.hour < 6 or transaction.date.hour > 22:
                    risk_score += 0.1
                
                # Merchant risk (could be expanded with known fraud merchants)
                if any(word in transaction.name.lower() for word in ['unknown', 'suspicious', 'test']):
                    risk_score += 0.3
                
                # Category-based risk
                if transaction.category and any(word in transaction.category.lower() for word in ['gambling', 'adult', 'cash advance']):
                    risk_score += 0.2
                
                # Cap risk score at 1.0
                risk_score = min(risk_score, 1.0)
                
                # Update transaction
                transaction.risk_score = risk_score
                transaction.is_anomaly = bool(is_anomaly)
                
                if is_anomaly:
                    transaction.anomaly_reason = "Statistical anomaly detected in transaction patterns"
            
            db.commit()
            
        except Exception as e:
            print(f"Error updating transaction risk scores: {str(e)}")
    
    def _create_risk_alerts(self, db: Session, transactions: List[Transaction], fraud_threshold: float):
        """Create risk alerts for high-risk transactions"""
        try:
            for transaction in transactions:
                # Check if transaction exceeds fraud threshold
                if transaction.amount > fraud_threshold and transaction.risk_score > 0.7:
                    # Check if alert already exists
                    existing_alert = db.query(RiskAlert).filter(
                        RiskAlert.triggered_by == f"transaction_{transaction.id}"
                    ).first()
                    
                    if not existing_alert:
                        # Determine severity
                        if transaction.risk_score > 0.9 or transaction.amount > fraud_threshold * 2:
                            severity = "critical"
                        elif transaction.risk_score > 0.8 or transaction.amount > fraud_threshold * 1.5:
                            severity = "high"
                        else:
                            severity = "medium"
                        
                        alert = RiskAlert(
                            user_id=transaction.user_id,
                            alert_type="fraud_risk",
                            severity=severity,
                            title=f"High-Risk Transaction: ${transaction.amount}",
                            description=f"Transaction of ${transaction.amount} to {transaction.merchant_name or transaction.name} flagged with {transaction.risk_score:.2f} risk score",
                            triggered_by=f"transaction_{transaction.id}"
                        )
                        
                        db.add(alert)
            
            db.commit()
            
        except Exception as e:
            print(f"Error creating risk alerts: {str(e)}")
    
    def _create_sample_transactions(self, db: Session, user_id: int):
        """Create sample transactions for development/testing"""
        try:
            import random
            
            merchants = [
                "Amazon", "Starbucks", "McDonald's", "Gas Station", "Grocery Store",
                "Online Shopping", "Restaurant", "Pharmacy", "ATM", "Bank Transfer"
            ]
            
            categories = [
                "Shopping", "Food & Drink", "Transportation", "Healthcare",
                "Entertainment", "Bills & Utilities", "Transfer", "Cash"
            ]
            
            for i in range(30):  # Create 30 sample transactions
                # Generate realistic transaction amounts
                if random.random() < 0.8:  # 80% normal transactions
                    amount = round(random.uniform(5, 150), 2)
                else:  # 20% larger transactions
                    amount = round(random.uniform(150, 800), 2)
                
                # Generate random date within last 30 days
                days_ago = random.randint(0, 30)
                date = datetime.utcnow() - timedelta(days=days_ago)
                date = date.replace(
                    hour=random.randint(6, 22),
                    minute=random.randint(0, 59),
                    second=random.randint(0, 59)
                )
                
                merchant = random.choice(merchants)
                category = random.choice(categories)
                
                transaction = Transaction(
                    user_id=user_id,
                    account_id=f"account_{user_id}",
                    amount=amount,
                    currency="USD",
                    date=date,
                    name=f"Payment to {merchant}",
                    merchant_name=merchant,
                    category=category,
                    subcategory=None,
                    risk_score=0.0,
                    is_anomaly=False,
                    anomaly_reason=None
                )
                
                db.add(transaction)
            
            db.commit()
            
        except Exception as e:
            print(f"Error creating sample transactions: {str(e)}")
    
    def get_fraud_metrics(self, db: Session, user_id: int) -> Dict:
        """Get fraud detection metrics for a user"""
        try:
            # Get last 30 days of transactions
            since_date = datetime.utcnow() - timedelta(days=30)
            
            transactions = db.query(Transaction).filter(
                Transaction.user_id == user_id,
                Transaction.date >= since_date
            ).all()
            
            if not transactions:
                return {"error": "No transactions found"}
            
            # Calculate metrics
            total_transactions = len(transactions)
            anomalous_transactions = len([t for t in transactions if t.is_anomaly])
            high_risk_transactions = len([t for t in transactions if t.risk_score > 0.7])
            
            total_amount = sum(t.amount for t in transactions)
            anomalous_amount = sum(t.amount for t in transactions if t.is_anomaly)
            high_risk_amount = sum(t.amount for t in transactions if t.risk_score > 0.7)
            
            # Risk distribution
            low_risk = len([t for t in transactions if t.risk_score < 0.3])
            medium_risk = len([t for t in transactions if 0.3 <= t.risk_score < 0.7])
            critical_risk = len([t for t in transactions if t.risk_score >= 0.9])
            
            return {
                "period_days": 30,
                "total_transactions": total_transactions,
                "total_amount": round(total_amount, 2),
                "fraud_metrics": {
                    "anomalous_transactions": anomalous_transactions,
                    "anomalous_percentage": round((anomalous_transactions / total_transactions) * 100, 2),
                    "anomalous_amount": round(anomalous_amount, 2),
                    "high_risk_transactions": high_risk_transactions,
                    "high_risk_amount": round(high_risk_amount, 2)
                },
                "risk_distribution": {
                    "low_risk": low_risk,
                    "medium_risk": medium_risk,
                    "high_risk": high_risk_transactions - critical_risk,
                    "critical_risk": critical_risk
                },
                "average_risk_score": round(sum(t.risk_score for t in transactions) / total_transactions, 3)
            }
            
        except Exception as e:
            print(f"Error getting fraud metrics: {str(e)}")
            return {"error": str(e)}