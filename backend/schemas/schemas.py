"""
Pydantic models for API requests and responses
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum


# Enums
class RiskCategory(str, Enum):
    FRAUD = "fraud"
    VOLATILITY = "volatility"
    REGULATORY = "regulatory"
    INFLATION = "inflation"
    CRYPTO_VOLATILITY = "crypto_volatility"
    MARKET_CRASH = "market_crash"
    EARNINGS = "earnings"


class AlertSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AssetType(str, Enum):
    STOCK = "stock"
    CRYPTO = "crypto"
    BOND = "bond"
    ETF = "etf"
    COMMODITY = "commodity"


# User models
class UserBase(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=100)
    phone: Optional[str] = None
    role: str = "user"


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None


class User(UserBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime]
    is_active: bool
    
    class Config:
        from_attributes = True


# Transaction models
class TransactionBase(BaseModel):
    account_id: str
    amount: float
    currency: str = "USD"
    date: datetime
    name: str
    merchant_name: Optional[str] = None
    category: Optional[str] = None
    subcategory: Optional[str] = None


class TransactionCreate(TransactionBase):
    plaid_transaction_id: Optional[str] = None


class Transaction(TransactionBase):
    id: int
    user_id: int
    plaid_transaction_id: Optional[str]
    risk_score: float
    is_anomaly: bool
    anomaly_reason: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class TransactionAnomaly(BaseModel):
    transaction_id: int
    amount: float
    anomaly_reason: str
    risk_score: float
    merchant_name: Optional[str]
    date: datetime


# News models
class NewsBase(BaseModel):
    title: str
    content: str
    source: str
    source_url: Optional[str] = None
    author: Optional[str] = None
    published_at: datetime


class NewsCreate(NewsBase):
    pass


class News(NewsBase):
    id: int
    summary: Optional[str]
    sentiment_score: Optional[float]
    sentiment_label: Optional[str]
    risk_category: Optional[RiskCategory]
    relevance_score: float
    keywords: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class NewsAnalysis(BaseModel):
    title: str
    summary: str
    sentiment_score: float
    sentiment_label: str
    risk_category: RiskCategory
    relevance_score: float
    keywords: List[str]


# Portfolio models
class PortfolioBase(BaseModel):
    name: str
    description: Optional[str] = None
    currency: str = "USD"


class PortfolioCreate(PortfolioBase):
    pass


class Portfolio(PortfolioBase):
    id: int
    user_id: int
    total_value: float
    risk_score: float
    volatility: float
    created_at: datetime
    updated_at: Optional[datetime]
    holdings: List['PortfolioHolding']
    
    class Config:
        from_attributes = True


class PortfolioHoldingBase(BaseModel):
    symbol: str
    asset_type: AssetType
    quantity: float
    purchase_price: float
    current_price: Optional[float] = None
    purchase_date: date


class PortfolioHoldingCreate(PortfolioHoldingBase):
    portfolio_id: int


class PortfolioHolding(PortfolioHoldingBase):
    id: int
    portfolio_id: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# Alert models
class RiskAlertBase(BaseModel):
    alert_type: str
    severity: AlertSeverity
    title: str
    description: str


class RiskAlertCreate(RiskAlertBase):
    user_id: int
    triggered_by: Optional[str] = None


class RiskAlert(RiskAlertBase):
    id: int
    user_id: int
    triggered_by: Optional[str]
    resolved: bool
    resolved_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


# User preferences
class UserPreferencesBase(BaseModel):
    email_alerts: bool = True
    slack_alerts: bool = False
    fraud_alerts: bool = True
    volatility_alerts: bool = True
    news_alerts: bool = True
    fraud_threshold: float = 500.0
    volatility_threshold: float = 5.0
    news_relevance_threshold: float = 0.7
    preferred_sources: Optional[List[str]] = None
    risk_categories: Optional[List[RiskCategory]] = None


class UserPreferencesUpdate(BaseModel):
    email_alerts: Optional[bool] = None
    slack_alerts: Optional[bool] = None
    fraud_alerts: Optional[bool] = None
    volatility_alerts: Optional[bool] = None
    news_alerts: Optional[bool] = None
    fraud_threshold: Optional[float] = None
    volatility_threshold: Optional[float] = None
    news_relevance_threshold: Optional[float] = None
    preferred_sources: Optional[List[str]] = None
    risk_categories: Optional[List[RiskCategory]] = None


class UserPreferences(UserPreferencesBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# Analytics models
class PortfolioAnalytics(BaseModel):
    total_value: float
    daily_change: float
    daily_change_percent: float
    risk_score: float
    volatility: float
    top_holdings: List[Dict[str, Any]]
    performance_chart: List[Dict[str, Any]]


class RiskSummary(BaseModel):
    high_risk_transactions: int
    active_alerts: int
    portfolio_risk_level: str
    market_sentiment: str
    recent_risks: List[RiskAlert]


class DailyBriefing(BaseModel):
    date: date
    key_insights: List[str]
    portfolio_performance: Dict[str, Any]
    important_news: List[News]
    risk_alerts: List[RiskAlert]
    recommended_actions: List[str]


# Auth models
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# Update forward references
Portfolio.model_rebuild()
PortfolioHolding.model_rebuild()