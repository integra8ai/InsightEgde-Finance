"""
News router for financial news ingestion and analysis
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
import requests
import json
from datetime import datetime, timedelta

from backend.database.database import get_db
from backend.models.models import News, User, UserPreferences
from backend.schemas.schemas import News as NewsSchema, NewsCreate, NewsAnalysis, RiskSummary
from backend.config.settings import settings
from backend.services.news_service import NewsService
from backend.routers.users import get_current_user

router = APIRouter()
news_service = NewsService()

@router.get("/", response_model=List[NewsSchema])
async def get_news(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    source: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get financial news articles"""
    query = db.query(News)
    
    # Filter by user preferences if set
    prefs = db.query(UserPreferences).filter(UserPreferences.user_id == current_user.id).first()
    if prefs and prefs.preferred_sources:
        try:
            sources = json.loads(prefs.preferred_sources)
            query = query.filter(News.source.in_(sources))
        except:
            pass
    
    if category:
        query = query.filter(News.risk_category == category)
    
    if source:
        query = query.filter(News.source == source)
    
    news = query.order_by(News.published_at.desc()).offset(skip).limit(limit).all()
    return news

@router.post("/ingest", response_model=dict)
async def ingest_news(
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Ingest new financial news from external APIs"""
    if not settings.NEWSAPI_KEY:
        raise HTTPException(status_code=500, detail="NewsAPI key not configured")
    
    # Get user preferences for news filtering
    prefs = db.query(UserPreferences).filter(UserPreferences.user_id == current_user.id).first()
    risk_categories = ["fraud", "inflation", "regulatory", "volatility", "crypto_volatility"]
    
    if prefs and prefs.risk_categories:
        try:
            risk_categories = json.loads(prefs.risk_categories)
        except:
            pass
    
    # Fetch news in background
    background_tasks.add_task(
        news_service.fetch_and_process_news,
        db=db,
        risk_categories=risk_categories,
        user_id=current_user.id
    )
    
    return {"message": "News ingestion started in background"}

@router.get("/{news_id}", response_model=NewsSchema)
async def get_news_article(
    news_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific news article"""
    news = db.query(News).filter(News.id == news_id).first()
    if not news:
        raise HTTPException(status_code=404, detail="News article not found")
    return news

@router.post("/analyze/{news_id}", response_model=dict)
async def analyze_news(
    news_id: int,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze a news article using NLP"""
    news = db.query(News).filter(News.id == news_id).first()
    if not news:
        raise HTTPException(status_code=404, detail="News article not found")
    
    # Perform analysis in background
    background_tasks.add_task(
        news_service.analyze_article,
        news_id=news_id,
        db=db
    )
    
    return {"message": "News analysis started"}

@router.get("/sentiment/market", response_model=dict)
async def get_market_sentiment(
    days: int = 7,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get overall market sentiment from recent news"""
    since_date = datetime.utcnow() - timedelta(days=days)
    
    recent_news = db.query(News).filter(
        News.published_at >= since_date
    ).all()
    
    if not recent_news:
        return {"sentiment": "neutral", "score": 0.0, "articles_analyzed": 0}
    
    # Calculate aggregate sentiment
    total_score = sum(n.sentiment_score or 0 for n in recent_news)
    avg_score = total_score / len(recent_news)
    
    if avg_score > 0.1:
        sentiment = "positive"
    elif avg_score < -0.1:
        sentiment = "negative"
    else:
        sentiment = "neutral"
    
    return {
        "sentiment": sentiment,
        "score": round(avg_score, 3),
        "articles_analyzed": len(recent_news),
        "period_days": days
    }

@router.get("/trending/risk-topics", response_model=List[dict])
async def get_trending_risk_topics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get trending financial risk topics"""
    since_date = datetime.utcnow() - timedelta(days=7)
    
    recent_news = db.query(News).filter(
        News.published_at >= since_date,
        News.risk_category.isnot(None)
    ).all()
    
    # Group by risk category
    category_counts = {}
    for news in recent_news:
        category = news.risk_category
        if category:
            category_counts[category] = category_counts.get(category, 0) + 1
    
    # Sort by frequency
    trending = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)
    
    return [
        {"category": cat, "articles_count": count} 
        for cat, count in trending
    ]