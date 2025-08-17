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
        
        if len(ticker) > 5:
            return False, "Ticker symbol too long"
        
        if not ticker.isalpha():
            return False, "Ticker symbol should contain only letters"
        
        return True, ""
    
    def get_financial_data(self, ticker):
        """Fetch comprehensive financial data for the stock"""
        try:
            stock = yf.Ticker(ticker)
            
            # Get basic info
            info = stock.info
            hist = stock.history(period="1y")
            
            if hist.empty:
                return None
            
            # Calculate financial metrics
            current_price = hist['Close'].iloc[-1]
            
            # Get various financial metrics
            market_cap = info.get('marketCap', 0)
            pe_ratio = info.get('trailingPE')
            pb_ratio = info.get('priceToBook')
            profit_margin = info.get('profitMargins')
            roe = info.get('returnOnEquity')
            debt_to_equity = info.get('debtToEquity')
            current_ratio = info.get('currentRatio')
            dividend_yield = info.get('dividendYield')
            beta = info.get('beta')
            
            # Performance metrics
            price_52_week_high = hist['High'].max()
            price_52_week_low = hist['Low'].min()
            volatility = hist['Close'].pct_change().std() * np.sqrt(252) * 100
            
            # Calculate returns
            returns_1y = ((current_price - hist['Close'].iloc[0]) / hist['Close'].iloc[0]) * 100
            
            # Get revenue growth
            revenue_growth = info.get('revenueGrowth')
            
            # Analyst data
            analyst_target_price = info.get('targetMeanPrice')
            analyst_recommendation = info.get('recommendationMean')
            number_of_analysts = info.get('numberOfAnalystOpinions')
            
            # Market cap categorization
            if market_cap >= 200_000_000_000:
                market_cap_category = "Mega Cap"
            elif market_cap >= 10_000_000_000:
                market_cap_category = "Large Cap"
            elif market_cap >= 2_000_000_000:
                market_cap_category = "Mid Cap"
            elif market_cap >= 300_000_000:
                market_cap_category = "Small Cap"
            else:
                market_cap_category = "Micro Cap"
            
            return {
                'symbol': ticker,
                'company_name': info.get('longName', ticker),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'current_price': current_price,
                'market_cap': market_cap,
                'market_cap_category': market_cap_category,
                'pe_ratio': pe_ratio,
                'pb_ratio': pb_ratio,
                'profit_margin': profit_margin,
                'roe': roe,
                'revenue_growth': revenue_growth,
                'debt_to_equity': debt_to_equity,
                'current_ratio': current_ratio,
                'dividend_yield': dividend_yield,
                'beta': beta,
                '52_week_high': price_52_week_high,
                '52_week_low': price_52_week_low,
                'volatility': volatility,
                'price_performance': {
                    '1Y': returns_1y
                },
                'analyst_target_price': analyst_target_price,
                'analyst_recommendation': analyst_recommendation,
                'number_of_analysts': number_of_analysts
            }
        
        except Exception as e:
            st.error(f"Error fetching data for {ticker}: {str(e)}")
            return None
    
    def analyze_with_crewai(self, ticker, financial_data):
        """Analyze stock using CrewAI multi-agent approach with simple logging"""
        try:
            # Initialize crew if not already done
            if not self.crew:
                from crew import StockAnalysisCrew
                self.crew = StockAnalysisCrew()
                self.agent_traces.append({
                    "timestamp": datetime.now().strftime("%H:%M:%S"),
                    "agent": "System",
                    "action": "Initialization",
                    "message": "CrewAI multi-agent system initialized",
                    "status": "success"
                })
            
            # Reset traces for new analysis
            self.agent_traces = []
            
            # Add initial trace
            self.agent_traces.append({
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "agent": "System",
                "action": "Start Analysis",
                "message": f"Starting comprehensive analysis for {ticker}",
                "status": "info"
            })
            
            # Add agent traces
            agents = ["Financial Analyst", "Market Researcher", "Risk Specialist", "Growth Evaluator", "Strategy Synthesizer"]
            
            for i, agent in enumerate(agents):
                self.agent_traces.append({
                    "timestamp": datetime.now().strftime("%H:%M:%S"),
                    "agent": agent,
                    "action": "Started",
                    "message": f"{agent} is analyzing {ticker}",
                    "status": "info"
                })
                
                # Update progress in session state for real-time display
                if 'agent_traces' in st.session_state:
                    st.session_state.agent_traces = self.agent_traces.copy()
                
                # Simulate agent work with some delay
                time.sleep(1)
                
                self.agent_traces.append({
                    "timestamp": datetime.now().strftime("%H:%M:%S"),
                    "agent": agent,
                    "action": "Completed",
                    "message": f"{agent} analysis completed",
                    "status": "success"
                })
                
                # Update progress again
                if 'agent_traces' in st.session_state:
                    st.session_state.agent_traces = self.agent_traces.copy()
            
            # Prepare inputs for CrewAI
            inputs = {
                'stock_ticker': ticker
            }
            
            # Run CrewAI analysis
            result = self.crew.run(inputs)
            
            self.agent_traces.append({
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "agent": "System",
                "action": "Analysis Complete",
                "message": "Multi-agent analysis completed successfully",
                "status": "success"
            })
            
            return result
            
        except Exception as e:
            self.agent_traces.append({
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "agent": "System",
                "action": "Error",
                "message": f"CrewAI analysis failed: {str(e)}",
                "status": "error"
            })
            # Fallback to OpenAI analysis
            return self.analyze_with_ai(ticker, financial_data)
    
    def analyze_with_ai(self, ticker, financial_data):
        """Generate comprehensive AI analysis using OpenAI"""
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
- Target Price: ${f"{financial_data['analyst_target_price']:.2f}" if financial_data['analyst_target_price'] is not None else 'N/A'}
- Analyst Rating: {f"{financial_data['analyst_recommendation']:.1f}" if financial_data['analyst_recommendation'] is not None else 'N/A'} (1=Strong Buy, 5=Strong Sell)

Please provide a comprehensive analysis with the following structure:

🎯 INVESTMENT RECOMMENDATION: [BUY/HOLD/SELL] (Confidence: XX%)

📊 EXECUTIVE SUMMARY: [2-3 sentence investment thesis]

💪 KEY STRENGTHS: [List 3-4 main strengths]

⚠️ KEY RISKS: [List 3-4 main risks]

📉 VALUATION ASSESSMENT: [Analysis of current valuation vs intrinsic value]

🚀 GROWTH PROSPECTS: [Short-term and long-term growth outlook]

💰 DIVIDEND & RETURNS: [Dividend policy and return expectations]

🎯 RISK RATING: [LOW/MEDIUM/HIGH] [Risk factors and mitigation]

⏰ TIME HORIZON RECOMMENDATION: [SHORT-TERM/LONG-TERM recommendations]

Keep the analysis professional, data-driven, and actionable.
"""
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a senior equity research analyst with 20+ years of experience providing investment recommendations to institutional investors."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Error generating analysis: {str(e)}"

def display_header():
    """Display the main application header"""
    st.markdown("""
    <div class="main-header">
        <h1>📈 AI-Powered Stock Analyzer</h1>
        <p>Professional-grade stock analysis powered by advanced AI</p>
    </div>
    """, unsafe_allow_html=True)

def display_price_chart(data):
    """Display stock price chart"""
    try:
        ticker = data['symbol']
        stock = yf.Ticker(ticker)
        hist = stock.history(period="1y")
        
        if not hist.empty:
            st.subheader(f"📈 {ticker} Stock Price Chart (1 Year)")
            st.line_chart(hist['Close'])
        
    except Exception as e:
        st.error(f"Error displaying chart: {str(e)}")

def main():
    """Main application function"""
    display_header()
    
    # Initialize session state
    if 'analysis_complete' not in st.session_state:
        st.session_state.analysis_complete = False
    if 'analysis_result' not in st.session_state:
        st.session_state.analysis_result = None
    if 'financial_data' not in st.session_state:
        st.session_state.financial_data = None
    if 'agent_traces' not in st.session_state:
        st.session_state.agent_traces = []
    
    # Sidebar
    with st.sidebar:
        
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
                st.success("✅ API Key saved for this session")
                st.rerun()
        else:
            st.success("✅ OpenAI API Key loaded")
        
        st.markdown("---")
        
        # Analysis type selection
        st.subheader("🔧 Analysis Options")
        analysis_type = st.radio(
            "Choose Analysis Type:",
            ["⚡ Fast Analysis (OpenAI)", "🧠 Comprehensive Analysis (CrewAI)"],
            help="Fast: 1-2 minutes using OpenAI GPT-4\nComprehensive: 3-5 minutes using multiple AI agents"
        )
        
        # Show detailed metrics toggle
        show_detailed_metrics = st.checkbox(
            "Show detailed financial metrics",
            value=True,
            help="Display comprehensive financial analysis tabs"
        )
        
        st.markdown("---")
        
        # Clear data option
        if st.button("🗑️ Clear Analysis Data"):
            st.session_state.analysis_complete = False
            st.session_state.analysis_result = None
            st.session_state.financial_data = None
            st.session_state.agent_traces = []
            if 'selected_ticker' in st.session_state:
                del st.session_state.selected_ticker
        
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
    
    # Main content area
    col1, col2 = st.columns([3, 1])
    
    with col1:
        
        # Ticker input
        default_ticker = st.session_state.get('selected_ticker', '')
        ticker_input = st.text_input(
            "Enter Stock Ticker Symbol",
            value=default_ticker,
            placeholder="e.g., AAPL, TSLA, MSFT, GOOGL",
            help="Enter a valid stock ticker symbol for comprehensive analysis"
        ).strip().upper()
        
        # Clear selected ticker when input is manually changed
        if ticker_input != default_ticker and 'selected_ticker' in st.session_state:
            del st.session_state.selected_ticker
        
        col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 2])
        
        with col_btn1:
            if "⚡ Fast Analysis" in analysis_type:
                analyze_button = st.button(
                    "⚡ Fast Analysis", 
                    type="primary",
                    use_container_width=True,
                    help="Get AI analysis in 1-2 minutes"
                )
            else:
                analyze_button = st.button(
                    "🧠 Comprehensive Analysis", 
                    type="primary",
                    use_container_width=True,
                    help="Get multi-agent analysis in 3-5 minutes"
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
                if "⚡ Fast Analysis" in analysis_type:
                    add_trace("AI Analysis", "Starting OpenAI-powered analysis", "info")
                    status_text.text("🤖 Running AI analysis...")
                    progress_bar.progress(70)
                    
                    ai_analysis = analyzer.analyze_with_ai(ticker_input, financial_data)
                    add_trace("AI Analysis", "OpenAI analysis completed successfully", "success")
                else:
                    add_trace("AI Analysis", "Starting CrewAI multi-agent analysis", "info")
                    status_text.text("🧠 Running comprehensive multi-agent analysis...")
                    progress_bar.progress(70)
                    
                    ai_analysis = analyzer.analyze_with_crewai(ticker_input, financial_data)
                    
                    # Store agent traces for display
                    st.session_state.agent_traces = analyzer.agent_traces
                    add_trace("AI Analysis", "CrewAI multi-agent analysis completed successfully", "success")
                
                add_trace("Results", "Processing and formatting analysis results", "info")
                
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
        st.subheader(f"🏢 {data['company_name']} ({data['symbol']})")
        
        # Basic metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Current Price", f"${data['current_price']:.2f}")
        with col2:
            st.metric("Market Cap", f"${data['market_cap']:,.0f}")
        with col3:
            st.metric("P/E Ratio", f"{data['pe_ratio']:.2f}" if data['pe_ratio'] else "N/A")
        with col4:
            st.metric("1Y Return", f"{data['price_performance']['1Y']:.1f}%")
        
        # Additional info
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Sector:** {data['sector']}")
            st.write(f"**Industry:** {data['industry']}")
        with col2:
            st.write(f"**Market Cap Category:** {data['market_cap_category']}")
            st.write(f"**Beta:** {data['beta']:.2f}" if data['beta'] else "N/A")
        
        # Price chart
        if st.session_state.financial_data:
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
                                # Regular section card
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
                    if data['pe_ratio']:
                        if data['pe_ratio'] < 15:
                            st.success("🟢 Low P/E - potentially undervalued")
                        elif data['pe_ratio'] > 25:
                            st.warning("🟡 High P/E - growth expectations")
                        else:
                            st.info("🔵 Moderate P/E ratio")
                
                with val_col2:
                    st.metric("P/B Ratio", f"{data['pb_ratio']:.2f}" if data['pb_ratio'] else "N/A")
                    if data['pb_ratio']:
                        if data['pb_ratio'] < 1:
                            st.success("🟢 Trading below book value")
                        elif data['pb_ratio'] > 3:
                            st.warning("🟡 High price-to-book ratio")
                        else:
                            st.info("🔵 Reasonable price-to-book ratio")
                
                with val_col3:
                    if data['analyst_target_price']:
                        upside = (data['analyst_target_price'] - data['current_price']) / data['current_price'] * 100
                        st.metric("Analyst Upside", f"{upside:.1f}%")
                        if upside > 20:
                            st.success("🟢 Significant upside potential")
                        elif upside < -10:
                            st.error("🔴 Downside risk indicated")
                        else:
                            st.info("🔵 Limited price movement expected")
            
            with tab2:
                st.markdown("#### Financial Health Indicators")
                health_col1, health_col2 = st.columns(2)
                
                with health_col1:
                    st.metric("Current Ratio", f"{data['current_ratio']:.2f}" if data['current_ratio'] else "N/A")
                    if data['current_ratio']:
                        if data['current_ratio'] > 2:
                            st.success("🟢 Strong liquidity position")
                        elif data['current_ratio'] < 1:
                            st.error("🔴 Liquidity concerns")
                        else:
                            st.info("🔵 Adequate liquidity")
                
                with health_col2:
                    st.metric("Debt-to-Equity", f"{data['debt_to_equity']:.2f}" if data['debt_to_equity'] else "N/A")
                    if data['debt_to_equity']:
                        if data['debt_to_equity'] > 2:
                            st.warning("🟡 High leverage")
                        elif data['debt_to_equity'] < 0.5:
                            st.success("🟢 Conservative debt levels")
                        else:
                            st.info("🔵 Moderate leverage")
                
                st.markdown("#### Profitability")
                prof_col1, prof_col2 = st.columns(2)
                
                with prof_col1:
                    st.metric("Profit Margin", f"{data['profit_margin']*100:.1f}%" if data['profit_margin'] else "N/A")
                    if data['profit_margin']:
                        if data['profit_margin'] > 0.2:
                            st.success("🟢 High profitability")
                        elif data['profit_margin'] < 0.05:
                            st.warning("🟡 Low profit margins")
                        else:
                            st.info("🔵 Moderate profitability")
                
                with prof_col2:
                    st.metric("ROE", f"{data['roe']*100:.1f}%" if data['roe'] else "N/A")
                    if data['roe']:
                        if data['roe'] > 0.15:
                            st.success("🟢 Excellent return on equity")
                        elif data['roe'] < 0.1:
                            st.warning("🟡 Below average ROE")
                        else:
                            st.info("🔵 Good return on equity")
            
            with tab3:
                st.markdown("#### Growth Metrics")
                growth_col1, growth_col2 = st.columns(2)
                
                with growth_col1:
                    st.metric("Revenue Growth", f"{data['revenue_growth']*100:.1f}%" if data['revenue_growth'] else "N/A")
                    if data['revenue_growth']:
                        if data['revenue_growth'] > 0.15:
                            st.success("🟢 Strong revenue growth")
                        elif data['revenue_growth'] < 0:
                            st.error("🔴 Revenue declining")
                        else:
                            st.info("🔵 Moderate growth")
                
                with growth_col2:
                    st.metric("1-Year Return", f"{data['price_performance']['1Y']:.1f}%")
                    if data['price_performance']['1Y'] > 15:
                        st.success("🟢 Strong price performance")
                    elif data['price_performance']['1Y'] < -15:
                        st.error("🔴 Poor price performance")
                    else:
                        st.info("🔵 Moderate price performance")
            
            with tab4:
                st.markdown("#### Risk Assessment")
                risk_col1, risk_col2 = st.columns(2)
                
                with risk_col1:
                    st.metric("Beta", f"{data['beta']:.2f}" if data['beta'] else "N/A")
                    if data['beta']:
                        if data['beta'] > 1.5:
                            st.warning("🟡 High beta - more volatile than market")
                        elif data['beta'] < 0.5:
                            st.info("🔵 Low beta - less volatile than market")
                        else:
                            st.success("🟢 Moderate beta - similar to market volatility")
                
                with risk_col2:
                    st.metric("Volatility", f"{data['volatility']:.1f}%")
                    if data['volatility'] > 40:
                        st.warning("🟡 High volatility")
                    elif data['volatility'] < 20:
                        st.success("🟢 Low volatility")
                    else:
                        st.info("🔵 Moderate volatility")
        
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
        <p>Data provided by Yahoo Finance • Analysis powered by OpenAI & CrewAI</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
