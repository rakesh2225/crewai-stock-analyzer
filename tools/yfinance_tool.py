# tools/yfinance_tool.py
from crewai.tools import BaseTool
import yfinance as yf
import pandas as pd
import numpy as np
from typing import Type, Dict, Any
from pydantic import BaseModel, Field

class YFinanceInput(BaseModel):
    """Input schema for YFinance tool"""
    ticker: str = Field(..., description="Stock ticker symbol (e.g., AAPL, TSLA)")

class YFinanceTool(BaseTool):
    """Tool for retrieving comprehensive financial data using yfinance"""
    
    name: str = "yfinance_financial_data"
    description: str = """
    Retrieve comprehensive financial data for any stock ticker including:
    - Current stock price and market data
    - Historical financial statements (5 years)
    - Key financial ratios and metrics
    - Dividend history and analyst estimates
    - Trading volume and price performance
    """
    args_schema: Type[BaseModel] = YFinanceInput

    def _run(self, ticker: str) -> str:
        """Execute the YFinance data retrieval"""
        try:
            # Create ticker object
            stock = yf.Ticker(ticker)
            
            # Get basic info
            info = stock.info
            
            # Get financial statements
            financials = stock.financials
            balance_sheet = stock.balance_sheet
            cash_flow = stock.cashflow
            
            # Get historical data
            hist_data = stock.history(period="5y")
            
            # Get analyst info
            recommendations = stock.recommendations
            
            # Calculate metrics
            analysis_result = self._analyze_financial_data(
                info, financials, balance_sheet, cash_flow, hist_data, recommendations
            )
            
            return analysis_result
            
        except Exception as e:
            return f"Error retrieving financial data for {ticker}: {str(e)}"
    
    def _analyze_financial_data(self, info, financials, balance_sheet, cash_flow, hist_data, recommendations) -> str:
        """Analyze and format financial data"""
        try:
            # Basic company info
            company_name = info.get('longName', 'N/A')
            sector = info.get('sector', 'N/A')
            industry = info.get('industry', 'N/A')
            current_price = info.get('currentPrice', info.get('regularMarketPrice', 0))
            market_cap = info.get('marketCap', 0)
            
            # Valuation metrics
            pe_ratio = info.get('trailingPE', 0)
            pb_ratio = info.get('priceToBook', 0)
            peg_ratio = info.get('pegRatio', 0)
            
            # Profitability metrics
            profit_margin = info.get('profitMargins', 0)
            operating_margin = info.get('operatingMargins', 0)
            roe = info.get('returnOnEquity', 0)
            roa = info.get('returnOnAssets', 0)
            
            # Financial health
            debt_to_equity = info.get('debtToEquity', 0)
            current_ratio = info.get('currentRatio', 0)
            quick_ratio = info.get('quickRatio', 0)
            
            # Growth metrics
            revenue_growth = info.get('revenueGrowth', 0)
            earnings_growth = info.get('earningsGrowth', 0)
            
            # Dividend info
            dividend_yield = info.get('dividendYield', 0)
            payout_ratio = info.get('payoutRatio', 0)
            
            # Price performance
            price_performance = self._calculate_price_performance(hist_data)
            
            # Financial trends
            financial_trends = self._calculate_financial_trends(financials, balance_sheet, cash_flow)
            
            # Format analysis result
            result = f"""
FINANCIAL ANALYSIS REPORT: {company_name} ({info.get('symbol', 'N/A')})

COMPANY OVERVIEW:
• Sector: {sector}
• Industry: {industry}
• Market Cap: ${market_cap:,.0f} ({self._format_market_cap(market_cap)})
• Current Price: ${current_price:.2f}

VALUATION METRICS:
• P/E Ratio: {pe_ratio:.2f}
• Price-to-Book: {pb_ratio:.2f}
• PEG Ratio: {peg_ratio:.2f}

PROFITABILITY ANALYSIS:
• Net Profit Margin: {profit_margin*100:.1f}%
• Operating Margin: {operating_margin*100:.1f}%
• Return on Equity (ROE): {roe*100:.1f}%
• Return on Assets (ROA): {roa*100:.1f}%

FINANCIAL HEALTH:
• Debt-to-Equity: {debt_to_equity:.2f}
• Current Ratio: {current_ratio:.2f}
• Quick Ratio: {quick_ratio:.2f}

GROWTH METRICS:
• Revenue Growth: {revenue_growth*100:.1f}%
• Earnings Growth: {earnings_growth*100:.1f}%

DIVIDEND INFORMATION:
• Dividend Yield: {dividend_yield*100:.2f}%
• Payout Ratio: {payout_ratio*100:.1f}%

PRICE PERFORMANCE:
{price_performance}

FINANCIAL TRENDS (5-Year Analysis):
{financial_trends}

ANALYST RECOMMENDATIONS:
{self._format_recommendations(recommendations)}

FINANCIAL HEALTH ASSESSMENT:
{self._assess_financial_health(current_ratio, debt_to_equity, roe, profit_margin)}

KEY INVESTMENT CONSIDERATIONS:
{self._generate_investment_insights(info, pe_ratio, roe, debt_to_equity, revenue_growth)}
"""
            
            return result
            
        except Exception as e:
            return f"Error analyzing financial data: {str(e)}"
    
    def _calculate_price_performance(self, hist_data) -> str:
        """Calculate price performance metrics"""
        try:
            if hist_data.empty:
                return "• Price performance data unavailable"
            
            # Calculate returns
            current_price = hist_data['Close'].iloc[-1]
            one_month_ago = hist_data['Close'].iloc[-22] if len(hist_data) > 22 else hist_data['Close'].iloc[0]
            three_months_ago = hist_data['Close'].iloc[-66] if len(hist_data) > 66 else hist_data['Close'].iloc[0]
            one_year_ago = hist_data['Close'].iloc[-252] if len(hist_data) > 252 else hist_data['Close'].iloc[0]
            
            one_month_return = (current_price - one_month_ago) / one_month_ago * 100
            three_month_return = (current_price - three_months_ago) / three_months_ago * 100
            one_year_return = (current_price - one_year_ago) / one_year_ago * 100
            
            # Calculate volatility
            daily_returns = hist_data['Close'].pct_change().dropna()
            volatility = daily_returns.std() * np.sqrt(252) * 100
            
            return f"""• 1-Month Return: {one_month_return:.1f}%
• 3-Month Return: {three_month_return:.1f}%
• 1-Year Return: {one_year_return:.1f}%
• Annualized Volatility: {volatility:.1f}%"""
            
        except:
            return "• Price performance calculation unavailable"
    
    def _calculate_financial_trends(self, financials, balance_sheet, cash_flow) -> str:
        """Calculate financial trends over time"""
        try:
            trends = []
            
            # Revenue trend
            if not financials.empty and 'Total Revenue' in financials.index:
                revenue_data = financials.loc['Total Revenue'].dropna()
                if len(revenue_data) >= 2:
                    revenue_growth = (revenue_data.iloc[0] - revenue_data.iloc[-1]) / revenue_data.iloc[-1] * 100
                    trends.append(f"• Revenue Trend: {revenue_growth:.1f}% growth over period")
            
            # Net income trend
            if not financials.empty and 'Net Income' in financials.index:
                income_data = financials.loc['Net Income'].dropna()
                if len(income_data) >= 2:
                    income_growth = (income_data.iloc[0] - income_data.iloc[-1]) / income_data.iloc[-1] * 100
                    trends.append(f"• Net Income Trend: {income_growth:.1f}% growth over period")
            
            # Debt trend
            if not balance_sheet.empty and 'Total Debt' in balance_sheet.index:
                debt_data = balance_sheet.loc['Total Debt'].dropna()
                if len(debt_data) >= 2:
                    debt_change = (debt_data.iloc[0] - debt_data.iloc[-1]) / debt_data.iloc[-1] * 100
                    trends.append(f"• Total Debt Trend: {debt_change:.1f}% change over period")
            
            return '\n'.join(trends) if trends else "• Financial trend analysis unavailable"
            
        except:
            return "• Financial trend calculation unavailable"
    
    def _format_recommendations(self, recommendations) -> str:
        """Format analyst recommendations"""
        try:
            if recommendations is None or recommendations.empty:
                return "• Analyst recommendations unavailable"
            
            latest_recs = recommendations.head(10)
            strong_buy = len(latest_recs[latest_recs['To Grade'] == 'Strong Buy'])
            buy = len(latest_recs[latest_recs['To Grade'] == 'Buy'])
            hold = len(latest_recs[latest_recs['To Grade'] == 'Hold'])
            sell = len(latest_recs[latest_recs['To Grade'] == 'Sell'])
            
            return f"• Recent Recommendations: {strong_buy} Strong Buy, {buy} Buy, {hold} Hold, {sell} Sell"
            
        except:
            return "• Analyst recommendations analysis unavailable"
    
    def _assess_financial_health(self, current_ratio, debt_to_equity, roe, profit_margin) -> str:
        """Assess overall financial health"""
        health_score = 0
        concerns = []
        strengths = []
        
        # Current ratio assessment
        if current_ratio > 2:
            health_score += 1
            strengths.append("Strong liquidity position")
        elif current_ratio < 1:
            concerns.append("Potential liquidity concerns")
        
        # Debt assessment
        if debt_to_equity < 0.5:
            health_score += 1
            strengths.append("Conservative debt levels")
        elif debt_to_equity > 1.5:
            concerns.append("High debt burden")
        
        # Profitability assessment
        if roe > 0.15:
            health_score += 1
            strengths.append("Strong return on equity")
        elif roe < 0.05:
            concerns.append("Low profitability")
        
        if profit_margin > 0.1:
            health_score += 1
            strengths.append("Healthy profit margins")
        elif profit_margin < 0.02:
            concerns.append("Thin profit margins")
        
        # Overall assessment
        if health_score >= 3:
            overall = "STRONG financial health"
        elif health_score >= 2:
            overall = "MODERATE financial health"
        else:
            overall = "WEAK financial health - requires caution"
        
        result = f"• Overall Assessment: {overall}\n"
        if strengths:
            result += f"• Key Strengths: {', '.join(strengths)}\n"
        if concerns:
            result += f"• Key Concerns: {', '.join(concerns)}"
        
        return result
    
    def _generate_investment_insights(self, info, pe_ratio, roe, debt_to_equity, revenue_growth) -> str:
        """Generate key investment insights"""
        insights = []
        
        # Valuation insight
        if pe_ratio < 15:
            insights.append("Potentially undervalued based on P/E ratio")
        elif pe_ratio > 30:
            insights.append("High valuation - growth expectations embedded")
        
        # Profitability insight
        if roe > 0.2:
            insights.append("Exceptional profitability metrics")
        elif roe < 0.05:
            insights.append("Profitability concerns warrant investigation")
        
        # Growth insight
        if revenue_growth > 0.15:
            insights.append("Strong revenue growth momentum")
        elif revenue_growth < 0:
            insights.append("Revenue declining - turnaround needed")
        
        # Financial structure insight
        if debt_to_equity > 2:
            insights.append("High leverage increases financial risk")
        elif debt_to_equity < 0.3:
            insights.append("Conservative balance sheet provides stability")
        
        return '\n'.join([f"• {insight}" for insight in insights]) if insights else "• Standard financial profile"
    
    def _format_market_cap(self, market_cap) -> str:
        """Format market cap with appropriate suffix"""
        if market_cap >= 1e12:
            return f"{market_cap/1e12:.1f}T"
        elif market_cap >= 1e9:
            return f"{market_cap/1e9:.1f}B"
        elif market_cap >= 1e6:
            return f"{market_cap/1e6:.1f}M"
        else:
            return f"{market_cap:.0f}"
