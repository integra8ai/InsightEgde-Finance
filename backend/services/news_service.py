"""
News service for financial news ingestion and analysis using Hugging Face
"""

import requests
import json
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from transformers import pipeline, AutoTokenizer, AutoModel
import torch

from backend.models.models import News, UserPreferences, RiskAlert
from backend.config.settings import settings


class NewsService:
    def __init__(self):
        # Initialize Hugging Face pipelines
        self.summarizer = pipeline("summarization")
        self.sentiment_analyzer = pipeline("sentiment-analysis", model="cardiffnlp/twitter-roberta-base-sentiment-latest")
        self.classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
        
        # Risk categories for classification
        self.risk_categories = [
            "fraud", "inflation", "regulatory", "volatility", 
            "crypto_volatility", "market_crash", "earnings", "interest_rates"
        ]
    
    def fetch_and_process_news(self, db: Session, risk_categories: List[str], user_id: int):
        """Fetch news from NewsAPI and process it"""
        try:
            # Fetch news from NewsAPI
            url = "https://newsapi.org/v2/everything"
            params = {
                "apiKey": settings.NEWSAPI_KEY,
                "q": "finance OR market OR stock OR economic OR fraud OR inflation OR crypto",
                "language": "en",
                "sortBy": "publishedAt",
                "pageSize": 50,
                "from": (datetime.utcnow() - timedelta(days=1)).isoformat()
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            # Process each article
            for article in data.get("articles", []):
                # Check if article already exists
                existing = db.query(News).filter(
                    News.source_url == article.get("url")
                ).first()
                
                if existing:
                    continue
                
                # Create news article
                news_article = News(
                    title=article.get("title", ""),
                    content=article.get("content", "") or article.get("description", ""),
                    summary="",
                    source=article.get("source", {}).get("name", "Unknown"),
                    source_url=article.get("url"),
                    author=article.get("author"),
                    published_at=datetime.fromisoformat(article.get("publishedAt").replace("Z", "+00:00")),
                    sentiment_score=0.0,
                    sentiment_label="neutral",
                    risk_category=None,
                    relevance_score=0.0,
                    keywords=""
                )
                
                db.add(news_article)
                db.commit()
                db.refresh(news_article)
                
                # Analyze the article
                self.analyze_article(news_article.id, db)
                
        except Exception as e:
            print(f"Error fetching news: {str(e)}")
    
    def analyze_article(self, news_id: int, db: Session):
        """Analyze a news article using NLP"""
        try:
            news_article = db.query(News).filter(News.id == news_id).first()
            if not news_article:
                return
            
            # Summarization
            if len(news_article.content) > 500:
                summary = self.summarizer(
                    news_article.content[:1024], 
                    max_length=150, 
                    min_length=50, 
                    do_sample=False
                )[0]["summary_text"]
                news_article.summary = summary
            else:
                news_article.summary = news_article.content[:200] + "..."
            
            # Sentiment analysis
            if news_article.content:
                sentiment_result = self.sentiment_analyzer(news_article.content[:512])[0]
                news_article.sentiment_score = {
                    "LABEL_0": -1.0,  # Negative
                    "LABEL_1": 0.0,   # Neutral
                    "LABEL_2": 1.0    # Positive
                }.get(sentiment_result["label"], 0.0)
                
                news_article.sentiment_label = sentiment_result["label"].lower()
            
            # Risk classification
            if news_article.content:
                classification_result = self.classifier(
                    news_article.content[:512],
                    candidate_labels=self.risk_categories
                )
                
                # Get highest scoring category
                max_score_idx = classification_result["scores"].index(max(classification_result["scores"]))
                predicted_category = classification_result["labels"][max_score_idx]
                
                if classification_result["scores"][max_score_idx] > 0.5:  # Confidence threshold
                    news_article.risk_category = predicted_category
                
                # Calculate relevance score (this would be more sophisticated in production)
                news_article.relevance_score = max(classification_result["scores"])
            
            # Update the article
            db.commit()
            
            # Create risk alert if necessary
            if news_article.risk_category in ["fraud", "volatility", "market_crash"] and news_article.relevance_score > 0.7:
                self.create_risk_alert(db, news_article)
                
        except Exception as e:
            print(f"Error analyzing article {news_id}: {str(e)}")
    
    def create_risk_alert(self, db: Session, news_article: News):
        """Create a risk alert for high-relevance financial news"""
        try:
            # Determine severity based on sentiment and risk category
            severity_map = {
                "fraud": "high",
                "volatility": "medium",
                "market_crash": "critical",
                "inflation": "medium",
                "regulatory": "medium"
            }
            
            severity = severity_map.get(news_article.risk_category, "low")
            
            alert = RiskAlert(
                user_id=1,  # This would be user-specific in production
                alert_type=f"news_{news_article.risk_category}",
                severity=severity,
                title=f"{news_article.risk_category.title()}: {news_article.title[:100]}",
                description=f"News article analyzed with {news_article.relevance_score:.2f} relevance score. Sentiment: {news_article.sentiment_label}",
                triggered_by=f"news_{news_article.id}"
            )
            
            db.add(alert)
            db.commit()
            
        except Exception as e:
            print(f"Error creating risk alert: {str(e)}")