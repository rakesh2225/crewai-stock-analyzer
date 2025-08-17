# main.py
import os
import sys
from datetime import datetime
from dotenv import load_dotenv
from crew import StockAnalysisCrew
from utils.formatters import format_ticker, validate_ticker

# Load environment variables
load_dotenv()

def display_header():
    """Display application header and information"""
    print("=" * 60)
    print("🚀 CREWAI MULTI-AGENT STOCK ANALYSIS SYSTEM")
    print("=" * 60)
    print("📈 Professional-grade stock analysis powered by AI agents")
    print("🤖 Featuring 5 specialized agents for comprehensive analysis")
    print("💡 Get BUY/HOLD/SELL recommendations with detailed insights")
    print("-" * 60)
    print(f"📅 Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("-" * 60)

def get_user_input():
    """Get and validate stock ticker from user"""
    while True:
        ticker = input("\n📊 Enter stock ticker symbol (e.g., AAPL, TSLA, MSFT): ").strip().upper()
        
        if not ticker:
            print("❌ Please enter a valid ticker symbol.")
            continue
            
        if not validate_ticker(ticker):
            print("❌ Invalid ticker format. Please use standard ticker symbols (1-5 characters).")
            continue
            
        return ticker

def display_analysis_start(ticker):
    """Display analysis start information"""
    print(f"\n🔍 STARTING COMPREHENSIVE ANALYSIS FOR: {ticker}")
    print("=" * 50)
    print("👥 Activating AI Agent Team:")
    print("   🏦 Financial Data Analyst")
    print("   📰 Market Research Analyst") 
    print("   ⚠️  Risk Assessment Specialist")
    print("   📈 Growth Potential Evaluator")
    print("   🎯 Investment Strategy Synthesizer")
    print("=" * 50)
    print("\n⏳ This may take 2-3 minutes for complete analysis...")
    print("📊 Real-time progress will be shown below:\n")

def main():
    """Main application entry point"""
    try:
        # Check for OpenAI API key
        if not os.getenv('OPENAI_API_KEY'):
            print("❌ ERROR: OPENAI_API_KEY not found in environment variables.")
            print("💡 Please create a .env file with your OpenAI API key:")
            print("   OPENAI_API_KEY=your_api_key_here")
            sys.exit(1)
        
        # Display application header
        display_header()
        
        # Get user input
        ticker = get_user_input()
        
        # Display analysis start
        display_analysis_start(ticker)
        
        # Initialize and run crew
        crew = StockAnalysisCrew()
        
        # Run analysis with progress tracking
        print("🚀 Initializing agent crew...")
        result = crew.run(inputs={'stock_ticker': ticker})
        
        # Display results
        print("\n" + "=" * 60)
        print("✅ ANALYSIS COMPLETE!")
        print("=" * 60)
        print(result)
        print("=" * 60)
        print("⚠️  DISCLAIMER: This analysis is for informational purposes only.")
        print("   Always consult with a financial advisor before making investment decisions.")
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Analysis interrupted by user.")
        sys.exit(0)
        
    except Exception as e:
        print(f"\n❌ An error occurred during analysis: {str(e)}")
        print("💡 Please check your internet connection and API keys.")
        sys.exit(1)

if __name__ == "__main__":
    main()
