"""
Transactions router for transaction analysis and fraud detection
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import statistics

from backend.database.database import get_db
from backend.models.models import Transaction, User, UserPreferences, RiskAlert
from backend.schemas.schemas import Transaction as TransactionSchema, TransactionCreate, TransactionAnomaly
from backend.config.settings import settings
from backend.services.transaction_service import TransactionService
from backend.routers.users import get_current_user

router = APIRouter()
transaction_service = TransactionService()

@router.get("/", response_model=List[TransactionSchema])
async def get_transactions(
    skip: int = 0,
    limit: int = 100,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's transactions"""
    query = db.query(Transaction).filter(Transaction.user_id == current_user.id)
    
    if start_date:
        query = query.filter(Transaction.date >= start_date)
    if end_date:
        query = query.filter(Transaction.date <= end_date)
    
    transactions = query.order_by(Transaction.date.desc()).offset(skip).limit(limit).all()
    return transactions

@router.get("/anomalies", response_model=List[TransactionAnomaly])
async def get_anomalous_transactions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get transactions flagged as anomalous"""
    anomalies = db.query(Transaction).filter(
        Transaction.user_id == current_user.id,
        Transaction.is_anomaly == True
    ).order_by(Transaction.date.desc()).all()
    
    return [
        TransactionAnomaly(
            transaction_id=t.id,
            amount=t.amount,
            anomaly_reason=t.anomaly_reason,
            risk_score=t.risk_score,
            merchant_name=t.merchant_name,
            date=t.date
        )
        for t in anomalies
    ]

@router.post("/analyze", response_model=dict)
async def analyze_transactions(
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze transactions for fraud/anomaly detection"""
    # Get user fraud threshold
    prefs = db.query(UserPreferences).filter(UserPreferences.user_id == current_user.id).first()
    fraud_threshold = prefs.fraud_threshold if prefs else settings.FRAUD_AMOUNT_THRESHOLD
    
    # Analyze recent transactions in background
    background_tasks.add_task(
        transaction_service.analyze_user_transactions,
        db=db,
        user_id=current_user.id,
        fraud_threshold=fraud_threshold
    )
    
    return {"message": "Transaction analysis started in background"}

@router.get("/statistics", response_model=dict)
async def get_transaction_statistics(
    days: int = 30,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get transaction statistics for the user"""
    since_date = datetime.utcnow() - timedelta(days=days)
    
    recent_transactions = db.query(Transaction).filter(
        Transaction.user_id == current_user.id,
        Transaction.date >= since_date
    ).all()
    
    if not recent_transactions:
        return {
            "total_transactions": 0,
            "total_amount": 0.0,
            "average_amount": 0.0,
            "anomalous_count": 0,
            "high_risk_count": 0
        }
    
    amounts = [t.amount for t in recent_transactions]
    total_amount = sum(amounts)
    avg_amount = total_amount / len(amounts)
    anomalous_count = len([t for t in recent_transactions if t.is_anomaly])
    high_risk_count = len([t for t in recent_transactions if t.risk_score > 0.7])
    
    return {
        "period_days": days,
        "total_transactions": len(recent_transactions),
        "total_amount": round(total_amount, 2),
        "average_amount": round(avg_amount, 2),
        "max_transaction": round(max(amounts), 2),
        "min_transaction": round(min(amounts), 2),
        "anomalous_count": anomalous_count,
        "high_risk_count": high_risk_count,
        "risk_distribution": {
            "low": len([t for t in recent_transactions if t.risk_score < 0.3]),
            "medium": len([t for t in recent_transactions if 0.3 <= t.risk_score < 0.7]),
            "high": len([t for t in recent_transactions if t.risk_score >= 0.7])
        }
    }

@router.get("/spending-patterns", response_model=dict)
async def get_spending_patterns(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze spending patterns and trends"""
    recent_transactions = db.query(Transaction).filter(
        Transaction.user_id == current_user.id
    ).order_by(Transaction.date.desc()).limit(100).all()
    
    if not recent_transactions:
        return {"message": "No transaction data available"}
    
    # Category analysis
    category_spending = {}
    merchant_spending = {}
    daily_spending = {}
    
    for t in recent_transactions:
        # By category
        category = t.category or "Uncategorized"
        category_spending[category] = category_spending.get(category, 0) + t.amount
        
        # By merchant
        merchant = t.merchant_name or t.name
        merchant_spending[merchant] = merchant_spending.get(merchant, 0) + t.amount
        
        # By day
        day = t.date.date().isoformat()
        daily_spending[day] = daily_spending.get(day, 0) + t.amount
    
    # Find top categories and merchants
    top_categories = sorted(category_spending.items(), key=lambda x: x[1], reverse=True)[:10]
    top_merchants = sorted(merchant_spending.items(), key=lambda x: x[1], reverse=True)[:10]
    
    return {
        "total_transactions": len(recent_transactions),
        "date_range": {
            "start": recent_transactions[-1].date.date().isoformat(),
            "end": recent_transactions[0].date.date().isoformat()
        },
        "top_categories": [{"category": cat, "amount": round(amt, 2)} for cat, amt in top_categories],
        "top_merchants": [{"merchant": merchant, "amount": round(amt, 2)} for merchant, amt in top_merchants],
        "daily_spending": daily_spending
    }

@router.post("/{transaction_id}/flag", response_model=dict)
async def flag_transaction(
    transaction_id: int,
    reason: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Manually flag a transaction as suspicious"""
    transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id,
        Transaction.user_id == current_user.id
    ).first()
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    # Update transaction
    transaction.is_anomaly = True
    transaction.anomaly_reason = f"Manually flagged: {reason}"
    transaction.risk_score = max(transaction.risk_score, 0.8)
    
    # Create risk alert
    alert = RiskAlert(
        user_id=current_user.id,
        alert_type="manual_flag",
        severity="medium",
        title=f"Transaction Flagged: {transaction.name}",
        description=f"Transaction of ${transaction.amount} flagged manually: {reason}",
        triggered_by=f"transaction_{transaction_id}"
    )
    
    db.add(alert)
    db.commit()
    
    return {"message": "Transaction flagged successfully"}