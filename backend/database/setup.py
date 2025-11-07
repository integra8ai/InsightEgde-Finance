"""Database setup and initialization"""

from sqlalchemy import create_engine
from backend.models.models import User, Transaction, News, Portfolio, PortfolioHolding, RiskAlert, UserPreferences
from backend.database.database import Base, engine
from backend.config.settings import settings
from passlib.context import CryptContext
from datetime import datetime
import os

def create_tables():
    """Create all database tables"""
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully")

def create_sample_data():
    """Create sample data for development"""
    from backend.database.database import SessionLocal
    
    db = SessionLocal()
    
    try:
        # Create sample user
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        
        # Check if sample user already exists
        existing_user = db.query(User).filter(User.email == "demo@insightedge.finance").first()
        if existing_user:
            print("Sample user already exists")
            return
        
        # Create demo user
        demo_user = User(
            email="demo@insightedge.finance",
            hashed_password=pwd_context.hash("demo123"),
            full_name="Demo User",
            phone="+1234567890",
            role="user",
            is_active=True
        )
        
        db.add(demo_user)
        db.commit()
        db.refresh(demo_user)
        
        # Create sample user preferences
        preferences = UserPreferences(
            user_id=demo_user.id,
            email_alerts=True,
            slack_alerts=False,
            fraud_alerts=True,
            volatility_alerts=True,
            news_alerts=True,
            fraud_threshold=500.0,
            volatility_threshold=5.0,
            news_relevance_threshold=0.7
        )
        
        db.add(preferences)
        
        # Create sample portfolios
        portfolio1 = Portfolio(
            user_id=demo_user.id,
            name="Growth Portfolio",
            description="Long-term growth focused portfolio",
            currency="USD",
            total_value=50000.0,
            risk_score=0.6,
            volatility=0.15
        )
        
        portfolio2 = Portfolio(
            user_id=demo_user.id,
            name="Conservative Portfolio", 
            description="Low-risk income focused portfolio",
            currency="USD",
            total_value=30000.0,
            risk_score=0.3,
            volatility=0.08
        )
        
        db.add_all([portfolio1, portfolio2])
        db.commit()
        db.refresh(portfolio1)
        db.refresh(portfolio2)
        
        # Create sample portfolio holdings
        holdings = [
            PortfolioHolding(
                portfolio_id=portfolio1.id,
                symbol="AAPL",
                asset_type="stock",
                quantity=100,
                purchase_price=150.0,
                current_price=175.0,
                purchase_date=datetime(2023, 1, 15)
            ),
            PortfolioHolding(
                portfolio_id=portfolio1.id,
                symbol="MSFT",
                asset_type="stock",
                quantity=50,
                purchase_price=280.0,
                current_price=310.0,
                purchase_date=datetime(2023, 2, 1)
            ),
            PortfolioHolding(
                portfolio_id=portfolio2.id,
                symbol="BND",
                asset_type="bond",
                quantity=200,
                purchase_price=80.0,
                current_price=82.5,
                purchase_date=datetime(2023, 3, 1)
            )
        ]
        
        db.add_all(holdings)
        
        # Create sample transactions
        import random
        from datetime import timedelta
        
        merchants = [
            "Amazon", "Starbucks", "McDonald's", "Shell Gas", "Grocery Store",
            "Netflix", "Spotify", "Target", "Walmart", "Apple Store"
        ]
        
        categories = [
            "Shopping", "Food & Drink", "Transportation", "Entertainment",
            "Bills & Utilities", "Healthcare", "Transfer", "Cash"
        ]
        
        for i in range(50):  # Create 50 sample transactions
            # Generate realistic amounts
            if random.random() < 0.8:
                amount = round(random.uniform(10, 200), 2)
            else:
                amount = round(random.uniform(200, 800), 2)
            
            date = datetime.now() - timedelta(days=random.randint(0, 30))
            
            transaction = Transaction(
                user_id=demo_user.id,
                account_id="demo_account_123",
                amount=amount,
                currency="USD",
                date=date,
                name=f"Purchase at {random.choice(merchants)}",
                merchant_name=random.choice(merchants),
                category=random.choice(categories),
                risk_score=round(random.uniform(0.0, 0.8), 3),
                is_anomaly=random.random() < 0.1,  # 10% anomalous
                anomaly_reason=None if random.random() > 0.1 else "Amount exceeds typical spending pattern"
            )
            
            db.add(transaction)
        
        # Create sample news articles
        news_articles = [
            News(
                title="Fed Raises Interest Rates by 0.25%",
                content="The Federal Reserve announced a 0.25% interest rate increase in response to ongoing inflation concerns.",
                summary="Fed raises rates 0.25% to combat inflation.",
                source="Reuters",
                source_url="https://example.com/fed-rates",
                author="Financial News Team",
                published_at=datetime.now() - timedelta(hours=2),
                sentiment_score=-0.3,
                sentiment_label="negative",
                risk_category="regulatory",
                relevance_score=0.85,
                keywords="federal reserve, interest rates, inflation, monetary policy"
            ),
            News(
                title="Tech Stocks Rally on AI Optimism",
                content="Major technology companies saw significant gains following positive AI market outlook and earnings reports.",
                summary="Tech stocks surge on AI market optimism.",
                source="Bloomberg",
                source_url="https://example.com/tech-rally",
                author="Tech Desk",
                published_at=datetime.now() - timedelta(hours=5),
                sentiment_score=0.6,
                sentiment_label="positive", 
                risk_category="volatility",
                relevance_score=0.75,
                keywords="technology, stocks, artificial intelligence, earnings"
            )
        ]
        
        db.add_all(news_articles)
        
        # Create sample risk alerts
        alerts = [
            RiskAlert(
                user_id=demo_user.id,
                alert_type="fraud_risk",
                severity="medium",
                title="Unusual Transaction Pattern Detected",
                description="Recent spending pattern shows anomalies in transaction amounts and timing.",
                triggered_by="transaction_pattern_analysis"
            ),
            RiskAlert(
                user_id=demo_user.id,
                alert_type="news_volatility",
                severity="high",
                title="Market Volatility Alert",
                description="High volatility detected in portfolio holdings due to recent market events.",
                triggered_by="market_analysis"
            )
        ]
        
        db.add_all(alerts)
        
        db.commit()
        print("Sample data created successfully")
        
    except Exception as e:
        db.rollback()
        print(f"Error creating sample data: {e}")
    finally:
        db.close()

def main():
    """Main setup function"""
    print("Setting up InsightEdge Finance database...")
    
    # Create tables
    create_tables()
    
    # Create sample data for development
    if settings.ENVIRONMENT == "development":
        create_sample_data()
    
    print("Database setup complete!")

if __name__ == "__main__":
    main()