import streamlit as st
import yfinance as yf
import openai
import os
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from dotenv import load_dotenv
import requests
import time
import json
import sys
import io
from contextlib import redirect_stdout, redirect_stderr
from crew import StockAnalysisCrew

# Load environment variables
load_dotenv()

# Configure Streamlit page
st.set_page_config(
    page_title="AI Stock Analyzer",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(90deg, #1e3a8a, #3b82f6);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
        border-left: 4px solid #3b82f6;
    }
    
    .analysis-container {
        background: linear-gradient(135deg, #f8fafc 0%, #ffffff 100%);
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        margin: 1.5rem 0;
        border: 1px solid #e5e7eb;
    }
    
    .analysis-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        margin: 1rem 0;
        border-left: 4px solid #3b82f6;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .analysis-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.12);
    }
    
    .analysis-header {
        display: flex;
        align-items: center;
        margin-bottom: 1rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #f1f5f9;
    }
    
    .analysis-icon {
        font-size: 1.5rem;
        margin-right: 0.75rem;
    }
    
    .analysis-title {
        font-size: 1.2rem;
        font-weight: 600;
        color: #1e293b;
        margin: 0;
    }
    
    .analysis-content {
        line-height: 1.7;
        color: #475569;
        font-size: 0.95rem;
    }
    
    .recommendation-badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 25px;
        font-weight: 600;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin: 0.5rem 0;
    }
    
    .buy-badge {
        background: linear-gradient(45deg, #10b981, #059669);
        color: white;
    }
    
    .sell-badge {
        background: linear-gradient(45deg, #ef4444, #dc2626);
        color: white;
    }
    
    .hold-badge {
        background: linear-gradient(45deg, #f59e0b, #d97706);
        color: white;
    }
    
    .recommendation-box {
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        border-left: 4px solid;
    }
    
    .buy-recommendation {
        background-color: #d1fae5;
        border-left-color: #10b981;
    }
    
    .hold-recommendation {
        background-color: #fef3c7;
        border-left-color: #f59e0b;
    }
    
    .sell-recommendation {
        background-color: #fecaca;
        border-left-color: #ef4444;
    }
    
    .disclaimer {
        background-color: #fef3c7;
        border: 1px solid #f59e0b;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }

    .stProgress > div > div > div > div {
        background-image: linear-gradient(to right, #3b82f6, #1e3a8a);
    }
    
    .popular-stocks {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        margin-bottom: 2rem;
        border: 1px solid #e5e7eb;
    }
    
    .stock-button {
        background: linear-gradient(45deg, #3b82f6, #1e40af);
        color: white;
        border: none;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        margin: 0.25rem;
        cursor: pointer;
        transition: all 0.3s ease;
        font-weight: 500;
    }
    
    .stock-button:hover {
        background: linear-gradient(45deg, #1e40af, #1e3a8a);
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
    }
</style>
""", unsafe_allow_html=True)

class StockAnalyzer:
    """Professional stock analysis system using AI"""
    
    def __init__(self):
        self.openai_client = None
        if os.getenv('OPENAI_API_KEY'):
            self.openai_client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.crew = None
        self.agent_traces = []
    
    def validate_ticker(self, ticker):
        """Validate stock ticker format"""
        if not ticker:
            return False, "Please enter a ticker symbol"
        
        if len(ticker) > 5 or len(ticker) < 1:
            return False, "Ticker should be 1-5 characters"
        
        if not ticker.isalpha():
            return False, "Ticker should contain only letters"
        
        return True, "Valid ticker"
    
    def get_financial_data(self, ticker):
        """Extract comprehensive financial data using yfinance"""
        try:
            # Create ticker object
            stock = yf.Ticker(ticker)
            
            # Get basic info with error handling
            try:
                info = stock.info
            except:
                st.error(f"Could not fetch data for {ticker}. Please check if the ticker exists.")
                return None
            
            # Validate that we got valid data
            if not info or 'symbol' not in info and 'shortName' not in info:
                st.error(f"No data found for ticker {ticker}. Please verify the symbol.")
                return None
            
            # Get historical data
            try:
                hist_data = stock.history(period="1y")
                hist_data_5y = stock.history(period="5y")
            except:
                hist_data = pd.DataFrame()
                hist_data_5y = pd.DataFrame()
            
            # Get financial statements with error handling
            try:
                financials = stock.financials
                balance_sheet = stock.balance_sheet
                cash_flow = stock.cashflow
            except:
                financials = pd.DataFrame()
                balance_sheet = pd.DataFrame()
                cash_flow = pd.DataFrame()
            
            # Extract key metrics with safe defaults
            financial_data = {
                # Basic company info
                'symbol': info.get('symbol', ticker.upper()),
                'company_name': info.get('longName', info.get('shortName', 'N/A')),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'website': info.get('website', 'N/A'),
                'business_summary': info.get('longBusinessSummary', 'N/A'),
                
                # Price and market data
                'current_price': info.get('currentPrice', info.get('regularMarketPrice', info.get('previousClose', 0))),
                'market_cap': info.get('marketCap', 0),
                'enterprise_value': info.get('enterpriseValue', 0),
                'shares_outstanding': info.get('sharesOutstanding', 0),
                
                # Valuation metrics
                'pe_ratio': info.get('trailingPE', info.get('forwardPE', 0)),
                'pb_ratio': info.get('priceToBook', 0),
                'peg_ratio': info.get('pegRatio', 0),
                'price_to_sales': info.get('priceToSalesTrailing12Months', 0),
                'ev_to_revenue': info.get('enterpriseToRevenue', 0),
                'ev_to_ebitda': info.get('enterpriseToEbitda', 0),
                
                # Profitability metrics
                'profit_margin': info.get('profitMargins', 0),
                'operating_margin': info.get('operatingMargins', 0),
                'gross_margin': info.get('grossMargins', 0),
                'roe': info.get('returnOnEquity', 0),
                'roa': info.get('returnOnAssets', 0),
                'roic': info.get('returnOnCapital', 0),
                
                # Growth metrics
                'revenue_growth': info.get('revenueGrowth', 0),
                'earnings_growth': info.get('earningsGrowth', 0),
                'revenue_per_share': info.get('revenuePerShare', 0),
                'earnings_per_share': info.get('trailingEps', 0),
                
                # Financial health
                'debt_to_equity': info.get('debtToEquity', 0),
                'current_ratio': info.get('currentRatio', 0),
                'quick_ratio': info.get('quickRatio', 0),
                'cash_per_share': info.get('totalCashPerShare', 0),
                'book_value_per_share': info.get('bookValue', 0),
                
                # Dividend information
                'dividend_yield': info.get('dividendYield', 0),
                'payout_ratio': info.get('payoutRatio', 0),
                'dividend_rate': info.get('dividendRate', 0),
                'ex_dividend_date': info.get('exDividendDate', 'N/A'),
                
                # Market metrics
                'beta': info.get('beta', 0),
                'volume': info.get('volume', 0),
                'avg_volume': info.get('averageVolume', 0),
                '52_week_high': info.get('fiftyTwoWeekHigh', 0),
                '52_week_low': info.get('fiftyTwoWeekLow', 0),
                
                # Analyst data
                'analyst_target_price': info.get('targetMeanPrice', 0),
                'analyst_recommendation': info.get('recommendationMean', 0),
                'number_of_analysts': info.get('numberOfAnalystOpinions', 0),
                
                # Historical data
                'price_history_1y': hist_data['Close'].tolist()[-252:] if not hist_data.empty else [],
                'price_history_5y': hist_data_5y['Close'].tolist() if not hist_data_5y.empty else [],
                'volume_history': hist_data['Volume'].tolist()[-30:] if not hist_data.empty else [],
                
                # Additional calculated metrics
                'market_cap_category': self._categorize_market_cap(info.get('marketCap', 0)),
                'price_performance': self._calculate_price_performance(hist_data),
                'volatility': self._calculate_volatility(hist_data),
                'financial_strength': self._assess_financial_strength(info),
                'growth_score': self._calculate_growth_score(info),
            }
            
            return financial_data
            
        except Exception as e:
            st.error(f"Error fetching financial data for {ticker}: {str(e)}")
            return None
    
    def _categorize_market_cap(self, market_cap):
        """Categorize company by market cap"""
        if market_cap >= 200_000_000_000:
            return "Mega Cap (>$200B)"
        elif market_cap >= 10_000_000_000:
            return "Large Cap ($10B-$200B)"
        elif market_cap >= 2_000_000_000:
            return "Mid Cap ($2B-$10B)"
        elif market_cap >= 300_000_000:
            return "Small Cap ($300M-$2B)"
        elif market_cap >= 50_000_000:
            return "Micro Cap ($50M-$300M)"
        else:
            return "Nano Cap (<$50M)"
    
    def _calculate_price_performance(self, hist_data):
        """Calculate price performance metrics"""
        if hist_data.empty:
            return {"1M": 0, "3M": 0, "6M": 0, "1Y": 0}
        
        try:
            current_price = hist_data['Close'].iloc[-1]
            
            # Calculate returns for different periods
            returns = {}
            periods = {"1M": 22, "3M": 66, "6M": 132, "1Y": 252}
            
            for period, days in periods.items():
                if len(hist_data) > days:
                    past_price = hist_data['Close'].iloc[-days]
                    returns[period] = (current_price - past_price) / past_price * 100
                else:
                    returns[period] = 0
            
            return returns
        except:
            return {"1M": 0, "3M": 0, "6M": 0, "1Y": 0}
    
    def _calculate_volatility(self, hist_data):
        """Calculate annualized volatility"""
        if hist_data.empty or len(hist_data) < 30:
            return 0
        
        try:
            daily_returns = hist_data['Close'].pct_change().dropna()
            volatility = daily_returns.std() * np.sqrt(252) * 100
            return volatility
        except:
            return 0
    
    def _assess_financial_strength(self, info):
        """Assess overall financial strength"""
        score = 0
        factors = []
        
        # Profitability
        roe = info.get('returnOnEquity', 0)
        if roe and roe > 0.15:
            score += 2
            factors.append("Strong ROE")
        elif roe and roe > 0.10:
            score += 1
            factors.append("Good ROE")
        
        # Debt management
        debt_ratio = info.get('debtToEquity', 0)
        if debt_ratio and debt_ratio < 0.5:
            score += 2
            factors.append("Low debt")
        elif debt_ratio and debt_ratio < 1.0:
            score += 1
            factors.append("Moderate debt")
        
        # Liquidity
        current_ratio = info.get('currentRatio', 0)
        if current_ratio and current_ratio > 2.0:
            score += 1
            factors.append("Strong liquidity")
        elif current_ratio and current_ratio > 1.5:
            score += 0.5
            factors.append("Good liquidity")
        
        # Profit margins
        profit_margin = info.get('profitMargins', 0)
        if profit_margin and profit_margin > 0.15:
            score += 1
            factors.append("High margins")
        elif profit_margin and profit_margin > 0.10:
            score += 0.5
            factors.append("Good margins")
        
        if score >= 5:
            strength = "Excellent"
        elif score >= 3:
            strength = "Good"
        elif score >= 2:
            strength = "Fair"
        else:
            strength = "Weak"
        
        return {"score": score, "rating": strength, "factors": factors}
    
    def _calculate_growth_score(self, info):
        """Calculate growth potential score"""
        score = 0
        factors = []
        
        # Revenue growth
        revenue_growth = info.get('revenueGrowth', 0)
        if revenue_growth and revenue_growth > 0.20:
            score += 2
            factors.append("High revenue growth")
        elif revenue_growth and revenue_growth > 0.10:
            score += 1
            factors.append("Good revenue growth")
        
        # Earnings growth
        earnings_growth = info.get('earningsGrowth', 0)
        if earnings_growth and earnings_growth > 0.25:
            score += 2
            factors.append("High earnings growth")
        elif earnings_growth and earnings_growth > 0.15:
            score += 1
            factors.append("Good earnings growth")
        
        # PEG ratio
        peg = info.get('pegRatio', 0)
        if peg and 0 < peg < 1:
            score += 2
            factors.append("Attractive PEG ratio")
        elif peg and 1 <= peg < 1.5:
            score += 1
            factors.append("Reasonable PEG ratio")
        
        if score >= 4:
            growth_rating = "High"
        elif score >= 2:
            growth_rating = "Moderate"
        else:
            growth_rating = "Low"
        
        return {"score": score, "rating": growth_rating, "factors": factors}
    
    def capture_agent_output(self, func, *args, **kwargs):\n        \"\"\"Capture stdout/stderr from CrewAI agents for tracing\"\"\"\n        stdout_buffer = io.StringIO()\n        stderr_buffer = io.StringIO()\n        \n        try:\n            with redirect_stdout(stdout_buffer), redirect_stderr(stderr_buffer):\n                result = func(*args, **kwargs)\n            \n            # Capture the output\n            stdout_content = stdout_buffer.getvalue()\n            stderr_content = stderr_buffer.getvalue()\n            \n            # Parse agent activities from output\n            self._parse_agent_traces(stdout_content)\n            if stderr_content:\n                self._parse_agent_traces(stderr_content)\n                \n            return result\n        except Exception as e:\n            self.agent_traces.append({\n                \"timestamp\": datetime.now().strftime(\"%H:%M:%S\"),\n                \"agent\": \"System\",\n                \"action\": \"Error\",\n                \"message\": str(e),\n                \"status\": \"error\"\n            })\n            raise e\n    \n    def _parse_agent_traces(self, output):\n        \"\"\"Parse CrewAI output to extract agent activities\"\"\"\n        lines = output.split('\\n')\n        current_agent = None\n        \n        for line in lines:\n            line = line.strip()\n            if not line:\n                continue\n                \n            # Detect agent activities\n            if \"Agent:\" in line or \"[Agent]\" in line:\n                current_agent = line.split(\":\")[-1].strip() if \":\" in line else \"Unknown Agent\"\n                self.agent_traces.append({\n                    \"timestamp\": datetime.now().strftime(\"%H:%M:%S\"),\n                    \"agent\": current_agent,\n                    \"action\": \"Started\",\n                    \"message\": f\"Agent {current_agent} is now active\",\n                    \"status\": \"info\"\n                })\n            elif \"Task:\" in line or \"[Task]\" in line:\n                task_info = line.split(\":\")[-1].strip() if \":\" in line else line\n                self.agent_traces.append({\n                    \"timestamp\": datetime.now().strftime(\"%H:%M:%S\"),\n                    \"agent\": current_agent or \"Unknown Agent\",\n                    \"action\": \"Task\",\n                    \"message\": task_info,\n                    \"status\": \"info\"\n                })\n            elif \"Tool:\" in line or \"[Tool]\" in line:\n                tool_info = line.split(\":\")[-1].strip() if \":\" in line else line\n                self.agent_traces.append({\n                    \"timestamp\": datetime.now().strftime(\"%H:%M:%S\"),\n                    \"agent\": current_agent or \"Unknown Agent\",\n                    \"action\": \"Tool Usage\",\n                    \"message\": tool_info,\n                    \"status\": \"info\"\n                })\n            elif \"Final Answer:\" in line or \"Result:\" in line:\n                self.agent_traces.append({\n                    \"timestamp\": datetime.now().strftime(\"%H:%M:%S\"),\n                    \"agent\": current_agent or \"Unknown Agent\",\n                    \"action\": \"Completed\",\n                    \"message\": \"Task completed successfully\",\n                    \"status\": \"success\"\n                })\n    \n    def analyze_with_crewai(self, ticker, financial_data):\n        \"\"\"Analyze stock using CrewAI multi-agent approach\"\"\"\n        try:\n            # Initialize crew if not already done\n            if not self.crew:\n                self.crew = StockAnalysisCrew()\n                self.agent_traces.append({\n                    \"timestamp\": datetime.now().strftime(\"%H:%M:%S\"),\n                    \"agent\": \"System\",\n                    \"action\": \"Initialization\",\n                    \"message\": \"CrewAI multi-agent system initialized\",\n                    \"status\": \"success\"\n                })\n            \n            # Reset traces for new analysis\n            self.agent_traces = []\n            \n            # Add initial trace\n            self.agent_traces.append({\n                \"timestamp\": datetime.now().strftime(\"%H:%M:%S\"),\n                \"agent\": \"System\",\n                \"action\": \"Start Analysis\",\n                \"message\": f\"Starting comprehensive analysis for {ticker}\",\n                \"status\": \"info\"\n            })\n            \n            # Prepare inputs for CrewAI\n            inputs = {\n                'stock_ticker': ticker,\n                'financial_data': financial_data\n            }\n            \n            # Run CrewAI analysis with output capture\n            result = self.capture_agent_output(self.crew.run, inputs)\n            \n            self.agent_traces.append({\n                \"timestamp\": datetime.now().strftime(\"%H:%M:%S\"),\n                \"agent\": \"System\",\n                \"action\": \"Analysis Complete\",\n                \"message\": \"Multi-agent analysis completed successfully\",\n                \"status\": \"success\"\n            })\n            \n            return result\n            \n        except Exception as e:\n            self.agent_traces.append({\n                \"timestamp\": datetime.now().strftime(\"%H:%M:%S\"),\n                \"agent\": \"System\",\n                \"action\": \"Error\",\n                \"message\": f\"CrewAI analysis failed: {str(e)}\",\n                \"status\": \"error\"\n            })\n            # Fallback to OpenAI analysis\n            return self.analyze_with_ai_fallback(ticker, financial_data)\n    \n    def analyze_with_ai_fallback(self, ticker, financial_data):
        """Generate comprehensive AI analysis"""
        if not self.openai_client:
            return "Error: OpenAI API key not configured"
        
        try:
            # Prepare comprehensive prompt
            prompt = f"""
As a senior equity research analyst, provide a comprehensive investment analysis for {ticker} ({financial_data['company_name']}).

COMPANY OVERVIEW:
- Sector: {financial_data['sector']}
- Industry: {financial_data['industry']}
- Market Cap: ${financial_data['market_cap']:,.0f} ({financial_data['market_cap_category']})
- Current Price: ${financial_data['current_price']:.2f}

KEY FINANCIAL METRICS:
- P/E Ratio: {f"{financial_data['pe_ratio']:.2f}" if financial_data['pe_ratio'] is not None else 'N/A'}
- P/B Ratio: {f"{financial_data['pb_ratio']:.2f}" if financial_data['pb_ratio'] is not None else 'N/A'}
- Profit Margin: {f"{financial_data['profit_margin']*100:.1f}%" if financial_data['profit_margin'] is not None else 'N/A'}
- ROE: {f"{financial_data['roe']*100:.1f}%" if financial_data['roe'] is not None else 'N/A'}
- Revenue Growth: {f"{financial_data['revenue_growth']*100:.1f}%" if financial_data['revenue_growth'] is not None else 'N/A'}
- Debt-to-Equity: {f"{financial_data['debt_to_equity']:.2f}" if financial_data['debt_to_equity'] is not None else 'N/A'}
- Current Ratio: {f"{financial_data['current_ratio']:.2f}" if financial_data['current_ratio'] is not None else 'N/A'}
- Dividend Yield: {f"{financial_data['dividend_yield']*100:.2f}%" if financial_data['dividend_yield'] is not None else 'N/A'}

PERFORMANCE METRICS:
- 1-Year Return: {financial_data['price_performance']['1Y']:.1f}%
- Volatility: {financial_data['volatility']:.1f}%
- 52-Week Range: ${financial_data['52_week_low']:.2f} - ${financial_data['52_week_high']:.2f}
- Beta: {f"{financial_data['beta']:.2f}" if financial_data['beta'] is not None else 'N/A'}

ANALYST DATA:
- Target Price: {f"${financial_data['analyst_target_price']:.2f}" if financial_data['analyst_target_price'] is not None else 'N/A'}
- Analyst Rating: {f"{financial_data['analyst_recommendation']:.1f}" if financial_data['analyst_recommendation'] is not None else 'N/A'} (1=Strong Buy, 5=Strong Sell)

Please provide a comprehensive analysis with the following structure:

🎯 INVESTMENT RECOMMENDATION: [BUY/HOLD/SELL] (Confidence: XX%)

📊 EXECUTIVE SUMMARY:
[2-3 sentence investment thesis]

💪 KEY STRENGTHS:
• [List 3-4 main positives]

⚠️ KEY RISKS:
• [List 3-4 main concerns]

📈 VALUATION ASSESSMENT:
• Current valuation vs peers and historical averages
• Fair value estimate and price target

🔮 GROWTH PROSPECTS:
• Short-term outlook (6-12 months)
• Long-term growth drivers

💰 DIVIDEND & RETURNS:
• Dividend sustainability and growth prospects
• Total return potential

🎲 RISK RATING: [LOW/MEDIUM/HIGH]
• Primary risk factors and mitigation

⏰ TIME HORIZON RECOMMENDATION:
• SHORT-TERM (3-6 months): [Recommendation with rationale]
• LONG-TERM (1-3 years): [Recommendation with rationale]

Be specific, quantitative, and professional. Base recommendations on the financial data provided.
"""
            
            # Get AI analysis
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1500,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Error in AI analysis: {str(e)}"

def display_header():
    """Display application header"""
    st.markdown("""
    <div class="main-header">
        <h1>🚀 AI-Powered Stock Analyzer</h1>
        <p>Professional-grade stock analysis powered by artificial intelligence</p>
        <p><em>Get comprehensive BUY/HOLD/SELL recommendations with detailed insights</em></p>
    </div>
    """, unsafe_allow_html=True)

def display_financial_metrics(data):
    """Display key financial metrics in an organized layout"""
    st.subheader("📊 Key Financial Metrics")
    
    # Create metric columns
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Current Price", 
            f"${data['current_price']:.2f}",
            delta=f"{data['price_performance']['1Y']:.1f}% (1Y)" if data['price_performance']['1Y'] else None
        )
        st.metric(
            "Market Cap", 
            f"${data['market_cap']/1e9:.1f}B" if data['market_cap'] >= 1e9 else f"${data['market_cap']/1e6:.1f}M"
        )
    
    with col2:
        st.metric(
            "P/E Ratio", 
            f"{data['pe_ratio']:.2f}" if data['pe_ratio'] else "N/A"
        )
        st.metric(
            "P/B Ratio", 
            f"{data['pb_ratio']:.2f}" if data['pb_ratio'] else "N/A"
        )
    
    with col3:
        st.metric(
            "Profit Margin", 
            f"{data['profit_margin']*100:.1f}%" if data['profit_margin'] else "N/A"
        )
        st.metric(
            "ROE", 
            f"{data['roe']*100:.1f}%" if data['roe'] else "N/A"
        )
    
    with col4:
        st.metric(
            "Revenue Growth", 
            f"{data['revenue_growth']*100:.1f}%" if data['revenue_growth'] else "N/A"
        )
        st.metric(
            "Dividend Yield", 
            f"{data['dividend_yield']*100:.2f}%" if data['dividend_yield'] else "N/A"
        )

def display_company_overview(data):
    """Display company overview information"""
    st.subheader("🏢 Company Overview")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.write(f"**Company:** {data['company_name']}")
        st.write(f"**Sector:** {data['sector']}")
        st.write(f"**Industry:** {data['industry']}")
        st.write(f"**Market Cap Category:** {data['market_cap_category']}")
        
        if data['business_summary'] != 'N/A' and len(data['business_summary']) > 50:
            with st.expander("📋 Business Summary"):
                st.write(data['business_summary'][:500] + "..." if len(data['business_summary']) > 500 else data['business_summary'])
    
    with col2:
        st.write("**Financial Strength**")
        strength = data['financial_strength']
        st.write(f"Rating: {strength['rating']}")
        st.write(f"Score: {strength['score']:.1f}/6")
        
        st.write("**Growth Score**")
        growth = data['growth_score']
        st.write(f"Rating: {growth['rating']}")
        st.write(f"Score: {growth['score']:.1f}/6")

def display_price_chart(data):
    """Display price performance chart"""
    if data['price_history_1y']:
        st.subheader("📈 Price Performance (1 Year)")
        
        # Create DataFrame for chart
        price_data = pd.DataFrame({
            'Price': data['price_history_1y']
        })
        
        # Add index as dates (approximate)
        price_data.index = pd.date_range(
            start=datetime.now() - timedelta(days=len(price_data)), 
            end=datetime.now(), 
            periods=len(price_data)
        )
        
        st.line_chart(price_data)
        
        # Display performance metrics
        col1, col2, col3, col4 = st.columns(4)
        perf = data['price_performance']
        
        with col1:
            st.metric("1 Month", f"{perf['1M']:.1f}%")
        with col2:
            st.metric("3 Months", f"{perf['3M']:.1f}%")
        with col3:
            st.metric("6 Months", f"{perf['6M']:.1f}%")
        with col4:
            st.metric("1 Year", f"{perf['1Y']:.1f}%")

def main():
    """Main application function"""
    
    # Display header
    display_header()
    
    # Initialize session state
    if 'analysis_complete' not in st.session_state:
        st.session_state.analysis_complete = False
    if 'analysis_result' not in st.session_state:
        st.session_state.analysis_result = None
    if 'financial_data' not in st.session_state:
        st.session_state.financial_data = None
    
    # Sidebar
    with st.sidebar:
        # Enhanced sidebar header
        st.markdown("""
        """, unsafe_allow_html=True)
        
        # API Key management
        if not os.getenv('OPENAI_API_KEY'):
            st.warning("⚠️ OpenAI API Key Required")
            api_key = st.text_input(
                "Enter OpenAI API Key", 
                type="password",
                help="Get your API key from https://platform.openai.com"
            )
            if api_key:
                os.environ['OPENAI_API_KEY'] = api_key
                st.success("✅ API Key set for this session")
        else:
            st.success("✅ OpenAI API Key loaded")
        
        st.markdown("---")
        
        # Analysis settings
        st.subheader("📊 Analysis Settings")
        show_charts = st.checkbox("Show Price Charts", value=True)
        show_detailed_metrics = st.checkbox("Show Detailed Metrics", value=True)
        
        st.markdown("---")
        
        # About section
        st.subheader("ℹ️ About")
        st.markdown("""
        **Features:**
        - Real-time financial data
        - AI-powered analysis
        - Professional recommendations
        - Risk assessment
        - Growth evaluation
        - Comparative analysis
        
        **Data Sources:**
        - Yahoo Finance
        - OpenAI GPT-4
        """)
        
        st.markdown("---")
        

    
    # Popular Stocks Section
    st.subheader("🌟 Popular Stocks")
    st.markdown("Click on any stock below to quickly analyze it:")
    
    # Define popular stocks with their symbols and names
    popular_stocks = [
        ("AAPL", "Apple"), ("MSFT", "Microsoft"), ("GOOGL", "Google"), ("AMZN", "Amazon"),
        ("TSLA", "Tesla"), ("NVDA", "NVIDIA"), ("META", "Meta"), ("NFLX", "Netflix"),
        ("AMD", "AMD"), ("INTC", "Intel"), ("CRM", "Salesforce"), ("ORCL", "Oracle")
    ]
    
    # Create columns for stock buttons
    cols = st.columns(6)
    for i, (symbol, name) in enumerate(popular_stocks):
        with cols[i % 6]:
            if st.button(symbol, key=f"stock_{symbol}", help=f"Analyze {name} ({symbol})"):
                st.session_state.selected_ticker = symbol
                st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Main content area
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Modern header for the analyzer
        
        # Ticker input
        default_ticker = st.session_state.get('selected_ticker', '')
        ticker_input = st.text_input(
            "Enter Stock Ticker Symbol",
            value=default_ticker,
            placeholder="e.g., AAPL, TSLA, MSFT, GOOGL",
            help="Enter a valid stock ticker symbol for comprehensive analysis"
        ).strip().upper()
        
        # Clear selected ticker after using it
        if 'selected_ticker' in st.session_state:
            del st.session_state.selected_ticker
        
        
        
        col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 2])
        
        with col_btn1:
            analyze_button = st.button(
                "🚀 Analyze Stock", 
                type="primary",
                use_container_width=True,
                help="Get comprehensive AI-powered analysis"
            )
        
        with col_btn2:
            if st.session_state.financial_data:
                if st.button("📄 Download Report", use_container_width=True):
                    if st.session_state.analysis_result:
                        st.download_button(
                            label="📥 Download Analysis",
                            data=st.session_state.analysis_result,
                            file_name=f"{ticker_input}_analysis_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
                            mime="text/plain"
                        )
        
        # Analysis execution
        if analyze_button and ticker_input:
            # Initialize analyzer
            analyzer = StockAnalyzer()
            
            # Validate ticker
            is_valid, message = analyzer.validate_ticker(ticker_input)
            if not is_valid:
                st.error(message)
                st.stop()
            
            # Check API key
            if not os.getenv('OPENAI_API_KEY'):
                st.error("Please provide your OpenAI API key in the sidebar")
                st.stop()
            
            # Progress tracking
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Initialize execution traces
            if 'execution_traces' not in st.session_state:
                st.session_state.execution_traces = []
            st.session_state.execution_traces = []  # Reset traces for new analysis
            
            # Function to add trace
            def add_trace(step, message, status="info"):
                timestamp = datetime.now().strftime("%H:%M:%S")
                st.session_state.execution_traces.append({
                    "timestamp": timestamp,
                    "step": step,
                    "message": message,
                    "status": status
                })
            
            try:
                # Step 1: Fetch financial data
                add_trace("Data Fetching", "Starting financial data retrieval", "info")
                status_text.text("📊 Fetching financial data...")
                progress_bar.progress(20)
                
                financial_data = analyzer.get_financial_data(ticker_input)
                
                if not financial_data:
                    add_trace("Data Fetching", f"Failed to retrieve data for {ticker_input}", "error")
                    st.error(f"Could not retrieve data for {ticker_input}")
                    st.stop()
                
                add_trace("Data Fetching", f"Successfully retrieved financial data for {ticker_input}", "success")
                progress_bar.progress(50)
                status_text.text("✅ Financial data retrieved successfully")
                
                # Step 2: AI Analysis
                add_trace("AI Analysis", "Starting AI-powered stock analysis", "info")
                status_text.text("🤖 Running AI analysis...")
                progress_bar.progress(70)
                
                add_trace("AI Analysis", "Starting CrewAI multi-agent analysis", "info")
                ai_analysis = analyzer.analyze_with_crewai(ticker_input, financial_data)
                
                # Store agent traces for display
                st.session_state.agent_traces = analyzer.agent_traces
                add_trace("AI Analysis", "CrewAI multi-agent analysis completed successfully", "success")
                
                progress_bar.progress(100)
                status_text.text("✅ Analysis complete!")
                
                # Store results
                add_trace("Results", "Storing analysis results in session state", "info")
                st.session_state.financial_data = financial_data
                st.session_state.analysis_result = ai_analysis
                st.session_state.analysis_complete = True
                add_trace("Complete", f"Analysis for {ticker_input} completed successfully", "success")
                
                # Clear progress indicators
                time.sleep(1)
                progress_bar.empty()
                status_text.empty()
                
            except Exception as e:
                add_trace("Error", f"Analysis failed: {str(e)}", "error")
                st.error(f"Analysis failed: {str(e)}")
                progress_bar.empty()
                status_text.empty()
    
    with col2:
        st.subheader("💡 Quick Tips")
        st.info("""
        **For best results:**
        - Use major stock tickers
        - Analyze during market hours
        - Consider multiple timeframes
        - Review risk factors carefully
        """)
        
        if st.session_state.financial_data:
            st.success(f"✅ Analysis ready for {st.session_state.financial_data['symbol']}")
    
    # Display execution traces if available
    if 'execution_traces' in st.session_state and st.session_state.execution_traces:
        with st.expander("🔍 Execution Traces", expanded=False):
            st.markdown("**Analysis Execution Log:**")
            for trace in st.session_state.execution_traces:
                if trace['status'] == 'success':
                    icon = "✅"
                    color = "#10b981"
                elif trace['status'] == 'error':
                    icon = "❌"
                    color = "#ef4444"
                else:
                    icon = "ℹ️"
                    color = "#3b82f6"
                
                st.markdown(f"""
                <div style="border-left: 3px solid {color}; padding: 0.5rem 1rem; margin: 0.5rem 0; background: #f8fafc; border-radius: 0 8px 8px 0;">
                    <strong>{icon} {trace['step']}</strong> <span style="color: #6b7280; font-size: 0.9em;">({trace['timestamp']})</span><br>
                    <span style="color: #374151;">{trace['message']}</span>
                </div>
                """, unsafe_allow_html=True)
    
    # Display CrewAI Agent traces if available
    if 'agent_traces' in st.session_state and st.session_state.agent_traces:
        with st.expander("🤖 CrewAI Agent Execution Traces", expanded=False):
            st.markdown("**Multi-Agent Analysis Log:**")
            
            # Group traces by agent for better visualization
            agents = {}
            for trace in st.session_state.agent_traces:
                agent_name = trace['agent']
                if agent_name not in agents:
                    agents[agent_name] = []
                agents[agent_name].append(trace)
            
            # Display traces grouped by agent
            for agent_name, agent_traces in agents.items():
                with st.container():
                    st.markdown(f"**💼 {agent_name}**")
                    
                    for trace in agent_traces:
                        if trace['status'] == 'success':
                            icon = "✅"
                            color = "#10b981"
                        elif trace['status'] == 'error':
                            icon = "❌"
                            color = "#ef4444"
                        else:
                            icon = "🔄"
                            color = "#3b82f6"
                        
                        st.markdown(f"""
                        <div style="border-left: 3px solid {color}; padding: 0.5rem 1rem; margin: 0.5rem 0 0.5rem 1rem; background: #f8fafc; border-radius: 0 8px 8px 0;">
                            <strong>{icon} {trace['action']}</strong> <span style="color: #6b7280; font-size: 0.9em;">({trace['timestamp']})</span><br>
                            <span style="color: #374151;">{trace['message']}</span>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    st.markdown("<div style='margin-bottom: 1rem;'></div>", unsafe_allow_html=True)
    
    # Display results if available
    if st.session_state.analysis_complete and st.session_state.financial_data:
        st.markdown("---")
        
        data = st.session_state.financial_data
        
        # Company overview
        display_company_overview(data)
        
        st.markdown("---")
        
        # Financial metrics
        display_financial_metrics(data)
        
        if show_charts:
            st.markdown("---")
            display_price_chart(data)
        
        # AI Analysis Results
        st.markdown("---")
        
        # Modern header with gradient background
        st.markdown("""
        <div style="
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            padding: 1.5rem;
            border-radius: 15px;
            margin-bottom: 1.5rem;
            text-align: center;
            box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
        ">
            <h2 style="color: white; margin: 0; font-size: 1.8rem; font-weight: 600;">
                🤖 AI Investment Analysis
            </h2>
            <p style="color: rgba(255,255,255,0.9); margin: 0.5rem 0 0 0; font-size: 0.95rem;">
                Comprehensive AI-powered stock analysis and recommendations
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.session_state.analysis_result:
            # Parse and display the AI analysis in structured format
            analysis_text = st.session_state.analysis_result
            
            # Parse different sections from the analysis
            sections = {
                "INVESTMENT RECOMMENDATION": "🎯",
                "EXECUTIVE SUMMARY": "📈",
                "KEY STRENGTHS": "💪",
                "KEY RISKS": "⚠️",
                "VALUATION ASSESSMENT": "📉",
                "GROWTH PROSPECTS": "🚀",
                "DIVIDEND & RETURNS": "💰",
                "RISK RATING": "🎯",
                "TIME HORIZON RECOMMENDATION": "⏰"
            }
            
            # Display sections in cards
            for section_name, icon in sections.items():
                # Find section content
                pattern = f"{section_name}:"
                if pattern in analysis_text:
                    start_idx = analysis_text.find(pattern)
                    if start_idx != -1:
                        # Find the end of this section (next section or end of text)
                        end_idx = len(analysis_text)
                        for next_section in sections.keys():
                            if next_section != section_name:
                                next_pattern = f"{next_section}:"
                                next_idx = analysis_text.find(next_pattern, start_idx + 1)
                                if next_idx != -1 and next_idx < end_idx:
                                    end_idx = next_idx
                        
                        # Extract and clean the content
                        content = analysis_text[start_idx:end_idx].replace(pattern, "").strip()
                        if content:
                            # Special styling for recommendation
                            if section_name == "INVESTMENT RECOMMENDATION":
                                # Extract recommendation and confidence
                                rec_text = content.split("\n")[0] if "\n" in content else content
                                
                                if "BUY" in rec_text.upper():
                                    badge_class = "buy-badge"
                                    main_rec = "BUY"
                                elif "SELL" in rec_text.upper():
                                    badge_class = "sell-badge"
                                    main_rec = "SELL"
                                else:
                                    badge_class = "hold-badge"
                                    main_rec = "HOLD"
                                
                                st.markdown(f"""
                                <div class="analysis-card" style="border-left-color: {'#10b981' if main_rec == 'BUY' else '#ef4444' if main_rec == 'SELL' else '#f59e0b'}; background: linear-gradient(135deg, {'#f0fdf4' if main_rec == 'BUY' else '#fef2f2' if main_rec == 'SELL' else '#fffbeb'}, white);">
                                    <div class="analysis-header">
                                        <span class="analysis-icon">{icon}</span>
                                        <h3 class="analysis-title">{section_name.title()}</h3>
                                    </div>
                                    <div style="text-align: center; margin: 1rem 0;">
                                        <span class="recommendation-badge {badge_class}">{rec_text}</span>
                                    </div>
                                </div>
                                """, unsafe_allow_html=True)
                            else:
                                # Regular section card - process content first
                                processed_content = content.replace('•', '•').replace('**', '').replace('\n', '<br>')
                                section_title = section_name.replace('_', ' ').title()
                                
                                st.markdown(f"""
                                <div class="analysis-card">
                                    <div class="analysis-header">
                                        <span class="analysis-icon">{icon}</span>
                                        <h3 class="analysis-title">{section_title}</h3>
                                    </div>
                                    <div class="analysis-content">
                                        {processed_content}
                                    </div>
                                </div>
                                """, unsafe_allow_html=True)
        else:
            st.info("🔍 Run an analysis to see AI-powered investment recommendations and insights.")
            
        # Additional detailed metrics if requested
            if show_detailed_metrics:
                st.markdown("---")
                st.subheader("📈 Detailed Financial Analysis")
                
                # Create tabs for different analysis sections
                tab1, tab2, tab3, tab4 = st.tabs(["💰 Valuation", "📊 Financial Health", "📈 Growth", "⚖️ Risk Assessment"])
                
                with tab1:
                    st.markdown("#### Valuation Metrics")
                    val_col1, val_col2, val_col3 = st.columns(3)
                    
                    with val_col1:
                        st.metric("P/E Ratio", f"{data['pe_ratio']:.2f}" if data['pe_ratio'] else "N/A")
                        st.metric("P/B Ratio", f"{data['pb_ratio']:.2f}" if data['pb_ratio'] else "N/A")
                    
                    with val_col2:
                        st.metric("PEG Ratio", f"{data['peg_ratio']:.2f}" if data['peg_ratio'] else "N/A")
                        st.metric("Price/Sales", f"{data['price_to_sales']:.2f}" if data['price_to_sales'] else "N/A")
                    
                    with val_col3:
                        st.metric("EV/Revenue", f"{data['ev_to_revenue']:.2f}" if data['ev_to_revenue'] else "N/A")
                        st.metric("EV/EBITDA", f"{data['ev_to_ebitda']:.2f}" if data['ev_to_ebitda'] else "N/A")
                    
                    # Valuation assessment
                    if data['pe_ratio'] and data['pe_ratio'] > 0:
                        if data['pe_ratio'] < 15:
                            st.success("🟢 Potentially undervalued based on P/E ratio")
                        elif data['pe_ratio'] > 30:
                            st.warning("🟡 High valuation - growth expectations embedded")
                        else:
                            st.info("🔵 Moderate valuation levels")
                
                with tab2:
                    st.markdown("#### Financial Health Indicators")
                    health_col1, health_col2, health_col3 = st.columns(3)
                    
                    with health_col1:
                        st.metric("Current Ratio", f"{data['current_ratio']:.2f}" if data['current_ratio'] else "N/A")
                        st.metric("Quick Ratio", f"{data['quick_ratio']:.2f}" if data['quick_ratio'] else "N/A")
                    
                    with health_col2:
                        st.metric("Debt/Equity", f"{data['debt_to_equity']:.2f}" if data['debt_to_equity'] else "N/A")
                        st.metric("Cash/Share", f"${data['cash_per_share']:.2f}" if data['cash_per_share'] else "N/A")
                    
                    with health_col3:
                        st.metric("ROE", f"{data['roe']*100:.1f}%" if data['roe'] else "N/A")
                        st.metric("ROA", f"{data['roa']*100:.1f}%" if data['roa'] else "N/A")
                    
                    # Financial strength display
                    strength = data['financial_strength']
                    st.write(f"**Overall Financial Strength: {strength['rating']}**")
                    if strength['factors']:
                        st.write("Key factors:")
                        for factor in strength['factors']:
                            st.write(f"• {factor}")
                
                with tab3:
                    st.markdown("#### Growth Analysis")
                    growth_col1, growth_col2, growth_col3 = st.columns(3)
                    
                    with growth_col1:
                        st.metric("Revenue Growth", f"{data['revenue_growth']*100:.1f}%" if data['revenue_growth'] else "N/A")
                        st.metric("Earnings Growth", f"{data['earnings_growth']*100:.1f}%" if data['earnings_growth'] else "N/A")
                    
                    with growth_col2:
                        st.metric("Profit Margin", f"{data['profit_margin']*100:.1f}%" if data['profit_margin'] else "N/A")
                        st.metric("Operating Margin", f"{data['operating_margin']*100:.1f}%" if data['operating_margin'] else "N/A")
                    
                    with growth_col3:
                        st.metric("Gross Margin", f"{data['gross_margin']*100:.1f}%" if data['gross_margin'] else "N/A")
                        st.metric("EPS", f"${data['earnings_per_share']:.2f}" if data['earnings_per_share'] else "N/A")
                    
                    # Growth score display
                    growth = data['growth_score']
                    st.write(f"**Growth Potential: {growth['rating']}**")
                    if growth['factors']:
                        st.write("Growth drivers:")
                        for factor in growth['factors']:
                            st.write(f"• {factor}")
                
                with tab4:
                    st.markdown("#### Risk Assessment")
                    risk_col1, risk_col2, risk_col3 = st.columns(3)
                    
                    with risk_col1:
                        st.metric("Beta", f"{data['beta']:.2f}" if data['beta'] else "N/A")
                        st.metric("Volatility", f"{data['volatility']:.1f}%")
                    
                    with risk_col2:
                        st.metric("52W High", f"${data['52_week_high']:.2f}")
                        st.metric("52W Low", f"${data['52_week_low']:.2f}")
                    
                    with risk_col3:
                        if data['52_week_high'] and data['52_week_low'] and data['current_price']:
                            range_position = (data['current_price'] - data['52_week_low']) / (data['52_week_high'] - data['52_week_low']) * 100
                            st.metric("52W Range Position", f"{range_position:.1f}%")
                        
                        if data['dividend_yield']:
                            st.metric("Dividend Yield", f"{data['dividend_yield']*100:.2f}%")
                    
                    # Risk assessment
                    if data['beta']:
                        if data['beta'] > 1.5:
                            st.warning("🟡 High beta - more volatile than market")
                        elif data['beta'] < 0.5:
                            st.info("🔵 Low beta - less volatile than market")
                        else:
                            st.success("🟢 Moderate beta - similar to market volatility")
        
        # Analyst information
        if data.get('analyst_target_price') and data['analyst_target_price'] > 0:
            st.markdown("---")
            st.subheader("👥 Analyst Consensus")
            
            analyst_col1, analyst_col2, analyst_col3 = st.columns(3)
            
            with analyst_col1:
                st.metric("Target Price", f"${data['analyst_target_price']:.2f}")
                if data['current_price']:
                    upside = (data['analyst_target_price'] - data['current_price']) / data['current_price'] * 100
                    st.metric("Implied Upside", f"{upside:.1f}%")
            
            with analyst_col2:
                if data['analyst_recommendation']:
                    rating_text = {1: "Strong Buy", 2: "Buy", 3: "Hold", 4: "Sell", 5: "Strong Sell"}
                    rating = rating_text.get(round(data['analyst_recommendation']), "N/A")
                    st.metric("Avg Rating", rating)
            
            with analyst_col3:
                if data['number_of_analysts']:
                    st.metric("Number of Analysts", data['number_of_analysts'])
    
    # Footer and disclaimers
    st.markdown("---")
    
    # Disclaimer
    st.markdown("""
    <div class="disclaimer">
        <h4>⚠️ Important Disclaimer</h4>
        <p><strong>This analysis is for informational purposes only and should not be considered as financial advice.</strong></p>
        <ul>
            <li>Always conduct your own research before making investment decisions</li>
            <li>Consult with qualified financial advisors for personalized advice</li>
            <li>Past performance does not guarantee future results</li>
            <li>All investments carry risk of loss</li>
            <li>Market conditions can change rapidly</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #6b7280; font-size: 0.9em; padding: 2rem 0;">
        <p><strong>AI-Powered Stock Analyzer</strong></p>
        <p>Built with ❤️ using Streamlit, OpenAI GPT-4, and Yahoo Finance</p>
        <p><em>Professional stock analysis at your fingertips</em></p>
        <p>Data provided by Yahoo Finance • Analysis powered by OpenAI</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()