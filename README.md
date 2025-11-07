# InsightEdge Finance - Real-Time Financial Risk & News Intelligence Dashboard

## Overview

InsightEdge Finance is a comprehensive financial risk intelligence platform that combines real-time data analysis, AI-powered insights, and risk detection to help investors, CFOs, and businesses stay ahead of financial threats.

## Features

### AI-Powered Financial Intelligence

- **Real-time news analysis** using Hugging Face transformers
- **Sentiment analysis** and risk categorization
- **Transaction anomaly detection** with ML-based fraud detection
- **Portfolio forecasting** using Prophet time series models

### Professional Dashboard

- **Investor View**: Portfolio tracking with risk metrics and market trends
- **CFO View**: Transaction monitoring with fraud detection and spending analytics
- **Risk Alerts**: Real-time notifications for anomalies and market events

### Data Sources & Integration

- **NewsAPI**: Real-time financial news ingestion
- **Plaid API**: Secure banking transaction analysis
- **Yahoo Finance**: Market data and portfolio analytics
- **Elasticsearch**: Fast search and document indexing

### Collaboration & Alerts

- **Daily AI Briefings**: Personalized financial summaries
- **Slack Integration**: Team notifications and alerts
- **Email Alerts**: Customizable notification system
- **Webhooks**: Real-time API integrations

## Architecture

```mermaid
graph TD
    A[Financial Data Sources] --> B[Data Ingestion Layer]
    C[News APIs] --> B
    D[Transaction APIs] --> B
    
    B --> E[NLP Processing]
    E --> F[Text Classification]
    E --> G[Summarization]
    E --> H[Sentiment Analysis]
    
    B --> I[Risk Analysis Engine]
    F --> I
    H --> I
    
    B --> J[Forecasting Engine]
    J --> K[Time Series Models]
    
    I --> L[Dashboard UI]
    J --> L
    G --> L
    
    L --> M[Real-time Alerts]
    L --> N[AI Daily Briefings]
    
    M --> O[Slack Integration]
    M --> P[Email Integration]
    N --> O
    N --> P
```

## Tech Stack

### Backend

- **FastAPI** - Modern Python web framework
- **PostgreSQL** - Primary database
- **Elasticsearch** - Search and analytics
- **Redis** - Caching and queues
- **Hugging Face Transformers** - NLP processing
- **Prophet** - Time series forecasting
- **Scikit-learn** - ML algorithms

### Frontend

- **Next.js 14** - React framework with App Router
- **TypeScript** - Type-safe development
- **Tailwind CSS** - Utility-first styling
- **Recharts** - Data visualization
- **Framer Motion** - Animations

### Infrastructure

- **Docker** - Containerization
- **GitHub Actions** - CI/CD
- **Vercel/Netlify** - Frontend hosting
- **Railway/Heroku** - Backend hosting

## Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- PostgreSQL 14+
- Docker (optional)

### Backend Setup

1. **Clone and navigate to the project**

   ```bash
   cd insightedge-finance
   ```

2. **Create virtual environment**

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**

   ```bash
   cp .env.example .env
   # Edit .env with your API keys and database credentials
   ```

5. **Initialize database**

   ```bash
   python backend/database/setup.py
   ```

6. **Start the backend server**

   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

### Frontend Setup

1. **Navigate to frontend directory**

   ```bash
   cd frontend
   ```

2. **Install dependencies**

   ```bash
   npm install
   ```

3. **Set up environment variables**

   ```bash
   echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
   ```

4. **Start the development server**

   ```bash
   npm run dev
   ```

### Docker Setup

1. **Build and run with Docker Compose**

   ```bash
   docker-compose up -d
   ```

## Project Structure

```
insightedge-finance/
├── backend/
│   ├── config/          # Application configuration
│   ├── database/        # Database models and setup
│   ├── models/          # SQLAlchemy models
│   ├── routers/         # FastAPI route handlers
│   ├── schemas/         # Pydantic schemas
│   ├── services/        # Business logic services
│   └── utils/           # Utility functions
├── frontend/
│   ├── src/
│   │   ├── app/         # Next.js App Router
│   │   ├── components/  # Reusable UI components
│   │   ├── contexts/    # React contexts
│   │   ├── lib/         # API utilities
│   │   └── types/       # TypeScript definitions
│   └── public/          # Static assets
├── docker-compose.yml   # Docker orchestration
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Configuration

### API Keys Required

1. **NewsAPI** - Get your free API key at [newsapi.org](https://newsapi.org/)
2. **Plaid** - Sign up at [plaid.com](https://plaid.com/)
3. **Hugging Face** - Get your token at [huggingface.co](https://huggingface.co/)

### Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/insightedge_finance

# External APIs
NEWSAPI_KEY=your_newsapi_key
PLAID_CLIENT_ID=your_plaid_client_id
PLAID_SECRET_KEY=your_plaid_secret
HUGGING_FACE_TOKEN=your_hf_token

# Application
SECRET_KEY=your_secret_key
DEBUG=True
```

## API Documentation

Once the backend is running, visit:

- **Swagger UI**: <http://localhost:8000/api/docs>
- **ReDoc**: <http://localhost:8000/api/redoc>

### Key Endpoints

- `GET /api/portfolio/` - Get user portfolios
- `GET /api/transactions/` - Get user transactions
- `GET /api/news/` - Get financial news
- `POST /api/transactions/analyze` - Analyze transactions for fraud
- `GET /api/news/sentiment/market` - Get market sentiment

## Testing

### Backend Testing

```bash
pytest backend/tests/
```

### Frontend Testing

```bash
cd frontend
npm test
```

## Deployment

### Backend (Railway/Heroku)

1. Connect your GitHub repository
2. Set environment variables
3. Deploy automatically on push

### Frontend (Vercel)

1. Connect to GitHub repository
2. Configure build settings
3. Deploy with zero configuration

### Full Stack (Docker)

```bash
docker-compose -f docker-compose.prod.yml up -d
```

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Hugging Face](https://huggingface.co/) for transformers
- [FastAPI](https://fastapi.tiangolo.com/) for the web framework
- [Next.js](https://nextjs.org/) for the frontend framework
- [Prophet](https://facebook.github.io/prophet/) for time series forecasting

## 📞 Support

For support and questions:

- Create an issue on GitHub
- Email: <info@integra8ai.com>
- Documentation: [docs.insightedge.finance](https://docs.insightedge.finance)
