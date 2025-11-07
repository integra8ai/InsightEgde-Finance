// API Response types
export interface User {
  id: number;
  email: string;
  full_name: string;
  phone?: string;
  role: string;
  created_at: string;
  updated_at?: string;
  is_active: boolean;
}

export interface UserPreferences {
  id: number;
  user_id: number;
  email_alerts: boolean;
  slack_alerts: boolean;
  fraud_alerts: boolean;
  volatility_alerts: boolean;
  news_alerts: boolean;
  fraud_threshold: number;
  volatility_threshold: number;
  news_relevance_threshold: number;
  preferred_sources?: string[];
  risk_categories?: string[];
  created_at: string;
  updated_at?: string;
}

export interface Transaction {
  id: number;
  user_id: number;
  plaid_transaction_id?: string;
  account_id: string;
  amount: number;
  currency: string;
  date: string;
  name: string;
  merchant_name?: string;
  category?: string;
  subcategory?: string;
  risk_score: number;
  is_anomaly: boolean;
  anomaly_reason?: string;
  created_at: string;
  updated_at?: string;
}

export interface TransactionAnomaly {
  transaction_id: number;
  amount: number;
  anomaly_reason: string;
  risk_score: number;
  merchant_name?: string;
  date: string;
}

export interface News {
  id: number;
  title: string;
  content: string;
  summary?: string;
  source: string;
  source_url?: string;
  author?: string;
  published_at: string;
  sentiment_score?: number;
  sentiment_label?: string;
  risk_category?: string;
  relevance_score: number;
  keywords?: string;
  created_at: string;
  updated_at?: string;
}

export interface Portfolio {
  id: number;
  user_id: number;
  name: string;
  description?: string;
  total_value: number;
  currency: string;
  risk_score: number;
  volatility: number;
  created_at: string;
  updated_at?: string;
  holdings?: PortfolioHolding[];
}

export interface PortfolioHolding {
  id: number;
  portfolio_id: number;
  symbol: string;
  asset_type: 'stock' | 'crypto' | 'bond' | 'etf' | 'commodity';
  quantity: number;
  purchase_price: number;
  current_price?: number;
  purchase_date: string;
  created_at: string;
  updated_at?: string;
}

export interface RiskAlert {
  id: number;
  user_id: number;
  alert_type: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  title: string;
  description: string;
  triggered_by?: string;
  resolved: boolean;
  resolved_at?: string;
  created_at: string;
}

export interface PortfolioAnalytics {
  total_value: number;
  daily_change: number;
  daily_change_percent: number;
  risk_score: number;
  volatility: number;
  top_holdings: Array<{
    symbol: string;
    quantity: number;
    value: number;
    percentage: number;
  }>;
  performance_chart: Array<{
    date: string;
    value: number;
  }>;
}

export interface RiskSummary {
  high_risk_transactions: number;
  active_alerts: number;
  portfolio_risk_level: string;
  market_sentiment: string;
  recent_risks: RiskAlert[];
}

export interface DailyBriefing {
  date: string;
  key_insights: string[];
  portfolio_performance: Record<string, any>;
  important_news: News[];
  risk_alerts: RiskAlert[];
  recommended_actions: string[];
}

// Component Props types
export interface DashboardProps {
  user: User;
  preferences: UserPreferences;
}

export interface ChartData {
  labels: string[];
  datasets: Array<{
    label: string;
    data: number[];
    backgroundColor?: string;
    borderColor?: string;
    borderWidth?: number;
    fill?: boolean;
  }>;
}

// Form types
export interface LoginForm {
  email: string;
  password: string;
}

export interface RegisterForm {
  email: string;
  password: string;
  full_name: string;
  phone?: string;
}

export interface PortfolioForm {
  name: string;
  description?: string;
  currency: string;
}

export interface HoldingForm {
  symbol: string;
  asset_type: 'stock' | 'crypto' | 'bond' | 'etf' | 'commodity';
  quantity: number;
  purchase_price: number;
  purchase_date: string;
}

// API Error type
export interface APIError {
  detail: string;
}