"""
Portfolio router for portfolio management and analytics
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, date, timedelta
import yfinance as yf
import numpy as np
from prophet import Prophet
import pandas as pd

from backend.database.database import get_db
from backend.models.models import Portfolio, PortfolioHolding, User
from backend.schemas.schemas import Portfolio as PortfolioSchema, PortfolioCreate, PortfolioHolding as PortfolioHoldingSchema, PortfolioHoldingCreate, PortfolioAnalytics
from backend.routers.users import get_current_user

router = APIRouter()

@router.get("/", response_model=List[PortfolioSchema])
async def get_portfolios(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's portfolios"""
    portfolios = db.query(Portfolio).filter(Portfolio.user_id == current_user.id).all()
    
    # Update portfolio values
    for portfolio in portfolios:
        update_portfolio_value(portfolio, db)
    
    db.commit()
    return portfolios

@router.post("/", response_model=PortfolioSchema)
async def create_portfolio(
    portfolio: PortfolioCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new portfolio"""
    db_portfolio = Portfolio(
        user_id=current_user.id,
        name=portfolio.name,
        description=portfolio.description,
        currency=portfolio.currency
    )
    
    db.add(db_portfolio)
    db.commit()
    db.refresh(db_portfolio)
    
    return db_portfolio

@router.get("/{portfolio_id}", response_model=PortfolioSchema)
async def get_portfolio(
    portfolio_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific portfolio"""
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    update_portfolio_value(portfolio, db)
    db.commit()
    
    return portfolio

@router.get("/{portfolio_id}/holdings", response_model=List[PortfolioHoldingSchema])
async def get_portfolio_holdings(
    portfolio_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get holdings for a portfolio"""
    # Verify portfolio ownership
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    # Update current prices
    update_current_prices(portfolio.holdings)
    
    # Update portfolio value
    update_portfolio_value(portfolio, db)
    db.commit()
    
    return portfolio.holdings

@router.post("/{portfolio_id}/holdings", response_model=PortfolioHoldingSchema)
async def add_holding(
    portfolio_id: int,
    holding: PortfolioHoldingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a holding to a portfolio"""
    # Verify portfolio ownership
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    # Get current market price
    current_price = get_current_market_price(holding.symbol)
    
    db_holding = PortfolioHolding(
        portfolio_id=portfolio_id,
        symbol=holding.symbol,
        asset_type=holding.asset_type,
        quantity=holding.quantity,
        purchase_price=holding.purchase_price,
        current_price=current_price,
        purchase_date=datetime.combine(holding.purchase_date, datetime.min.time())
    )
    
    db.add(db_holding)
    db.commit()
    db.refresh(db_holding)
    
    # Update portfolio value
    update_portfolio_value(portfolio, db)
    db.commit()
    
    return db_holding

@router.get("/{portfolio_id}/analytics", response_model=PortfolioAnalytics)
async def get_portfolio_analytics(
    portfolio_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get portfolio analytics and performance"""
    # Verify portfolio ownership
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    # Update current prices
    update_current_prices(portfolio.holdings)
    
    # Calculate analytics
    total_value = sum(h.quantity * (h.current_price or h.purchase_price) for h in portfolio.holdings)
    
    # Get top holdings
    top_holdings = sorted(
        portfolio.holdings,
        key=lambda h: h.quantity * (h.current_price or h.purchase_price),
        reverse=True
    )[:5]
    
    top_holdings_data = [
        {
            "symbol": h.symbol,
            "quantity": h.quantity,
            "value": h.quantity * (h.current_price or h.purchase_price),
            "percentage": (h.quantity * (h.current_price or h.purchase_price) / total_value * 100) if total_value > 0 else 0
        }
        for h in top_holdings
    ]
    
    # Generate performance chart data (simplified)
    performance_chart = generate_performance_chart(portfolio.holdings)
    
    return PortfolioAnalytics(
        total_value=round(total_value, 2),
        daily_change=0.0,  # Would need historical data
        daily_change_percent=0.0,
        risk_score=portfolio.risk_score,
        volatility=portfolio.volatility,
        top_holdings=top_holdings_data,
        performance_chart=performance_chart
    )

@router.get("/{portfolio_id}/forecast", response_model=dict)
async def forecast_portfolio_performance(
    portfolio_id: int,
    days: int = 30,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Forecast portfolio performance using Prophet"""
    # Verify portfolio ownership
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    if not portfolio.holdings:
        raise HTTPException(status_code=400, detail="Portfolio has no holdings")
    
    # Generate forecast data
    try:
        # For simplicity, we'll create a mock time series
        # In production, this would fetch historical data for all holdings
        dates = pd.date_range(start=datetime.now() - timedelta(days=180), end=datetime.now(), freq='D')
        values = np.random.normal(100000, 5000, len(dates))  # Mock portfolio values
        
        # Create DataFrame for Prophet
        df = pd.DataFrame({
            'ds': dates,
            'y': values
        })
        
        # Train Prophet model
        model = Prophet(daily_seasonality=False, weekly_seasonality=True, yearly_seasonality=False)
        model.fit(df)
        
        # Make forecast
        future = model.make_future_dataframe(periods=days)
        forecast = model.predict(future)
        
        # Return forecast data
        forecast_data = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].tail(days).to_dict('records')
        
        return {
            "portfolio_id": portfolio_id,
            "forecast_days": days,
            "forecast_data": [
                {
                    "date": row['ds'].isoformat(),
                    "predicted_value": round(row['yhat'], 2),
                    "lower_bound": round(row['yhat_lower'], 2),
                    "upper_bound": round(row['yhat_upper'], 2)
                }
                for row in forecast_data
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating forecast: {str(e)}")

def update_portfolio_value(portfolio: Portfolio, db: Session):
    """Update portfolio total value"""
    total_value = 0.0
    for holding in portfolio.holdings:
        current_price = get_current_market_price(holding.symbol)
        if current_price:
            holding.current_price = current_price
            total_value += holding.quantity * current_price
        else:
            total_value += holding.quantity * holding.purchase_price
    
    portfolio.total_value = total_value

def update_current_prices(holdings: List[PortfolioHolding]):
    """Update current market prices for holdings"""
    for holding in holdings:
        current_price = get_current_market_price(holding.symbol)
        if current_price:
            holding.current_price = current_price

def get_current_market_price(symbol: str) -> Optional[float]:
    """Get current market price for a symbol"""
    try:
        # For stocks
        ticker = yf.Ticker(symbol)
        info = ticker.info
        if 'regularMarketPrice' in info:
            return info['regularMarketPrice']
        
        # Alternative method
        hist = ticker.history(period="1d")
        if not hist.empty:
            return float(hist['Close'].iloc[-1])
    except:
        pass
    
    return None

def generate_performance_chart(holdings: List[PortfolioHolding]) -> List[dict]:
    """Generate portfolio performance chart data"""
    # This is a simplified version - in production, you'd fetch historical data
    days = 30
    chart_data = []
    
    for i in range(days):
        date = datetime.now() - timedelta(days=days-i)
        
        # Mock portfolio value calculation
        total_value = sum(
            h.quantity * h.purchase_price * (1 + np.random.normal(0, 0.02))  # 2% daily volatility
            for h in holdings
        )
        
        chart_data.append({
            "date": date.strftime("%Y-%m-%d"),
            "value": round(total_value, 2)
        })
    
    return chart_data