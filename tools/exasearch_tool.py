# tools/exasearch_tool.py
from crewai_tools import BaseTool
import requests
import json
from typing import Type, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime, timedelta

class ExaSearchInput(BaseModel):
    """Input schema for ExaSearch tool"""
    query: str = Field(..., description="Search query for market research and news")

class ExaSearchTool(BaseTool):
    """Tool for market research using ExaSearch API"""
    
    name: str = "exasearch_market_research"
    description: str = """
    Search for recent news, market intelligence, and competitive information including:
    - Company news and announcements
    - Industry trends and analysis
    - Competitive landscape information
    - Analyst reports and market sentiment
    - Regulatory and macroeconomic factors
    """
    args_schema: Type[BaseModel] = ExaSearchInput

    def _run(self, query: str) -> str:
        """Execute market research search"""
        try:
            # For demonstration purposes, we'll simulate ExaSearch functionality
            # In practice, you would integrate with the actual ExaSearch API
            
            # Extract ticker from query if present
            ticker = self._extract_ticker(query)
            
            # Simulate comprehensive market research
            research_result = self._simulate_market_research(ticker, query)
            
            return research_result
            
        except Exception as e:
            return f"Error conducting market research for '{query}': {str(e)}"
    
    def _extract_ticker(self, query: str) -> str:
        """Extract ticker symbol from query"""
        # Simple extraction - in practice, this would be more sophisticated
        words = query.upper().split()
        for word in words:
            if len(word) <= 5 and word.isalpha():
                return word
        return "UNKNOWN"
    
    def _simulate_market_research(self, ticker: str, query: str) -> str:
        """Simulate comprehensive market research results"""
        
        # This is a simulation - replace with actual ExaSearch API calls
        current_date = datetime.now().strftime("%Y-%m-%d")
        
        research_report = f"""
MARKET RESEARCH REPORT: {ticker}
Research Date: {current_date}

RECENT NEWS & DEVELOPMENTS (Last 6 Months):
{self._simulate_recent_news(ticker)}

INDUSTRY ANALYSIS:
{self._simulate_industry_analysis(ticker)}

COMPETITIVE LANDSCAPE:
{self._simulate_competitive_analysis(ticker)}

MARKET SENTIMENT:
{self._simulate_market_sentiment(ticker)}

ANALYST OPINIONS:
{self._simulate_analyst_opinions(ticker)}

REGULATORY & MACRO FACTORS:
{self._simulate_regulatory_factors(ticker)}

INVESTMENT IMPLICATIONS:
{self._simulate_investment_implications(ticker)}
"""
        
        return research_report
    
    def _simulate_recent_news(self, ticker: str) -> str:
        """Simulate recent news and developments"""
        
        # Simulate different news based on ticker characteristics
        news_items = [
            f"• Q3 2024 earnings exceeded analyst expectations with strong revenue growth",
            f"• Management announced strategic partnership to expand market presence", 
            f"• Completed acquisition of complementary business to strengthen portfolio",
            f"• Received regulatory approval for new product launch in key markets",
            f"• Upgraded facilities and expanded production capacity by 25%",
            f"• Initiated cost reduction program expected to improve margins",
            f"• Launched new sustainability initiative aligned with ESG goals"
        ]
        
        # Select relevant news items
        selected_news = news_items[:4]  # Show top 4 items
        
        return '\n'.join(selected_news)
    
    def _simulate_industry_analysis(self, ticker: str) -> str:
        """Simulate industry trends and analysis"""
        
        industry_analysis = f"""• Industry experiencing moderate growth with digital transformation driving demand
• Sector showing resilience despite macroeconomic headwinds
• Increasing focus on operational efficiency and cost management
• Supply chain normalization supporting margin recovery
• Regulatory environment remains supportive of business operations
• Technology adoption accelerating across the industry
• Market consolidation creating opportunities for well-positioned players"""
        
        return industry_analysis
    
    def _simulate_competitive_analysis(self, ticker: str) -> str:
        """Simulate competitive landscape analysis"""
        
        # Generate simulated competitor analysis
        competitors = [
            ("Primary Competitor A", "Market leader with 15% share, strong brand presence"),
            ("Key Rival B", "Fast-growing challenger with innovative products"),  
            ("Established Player C", "Mature competitor with cost advantages")
        ]
        
        competitive_analysis = "KEY COMPETITORS:\n"
        for comp_name, description in competitors:
            competitive_analysis += f"• {comp_name}: {description}\n"
        
        competitive_analysis += f"""
COMPETITIVE POSITION:
• {ticker} holds solid market position with differentiated offerings
• Strong customer relationships provide competitive moat
• Innovation pipeline supports future market share gains
• Pricing power maintained through value proposition
• Geographic diversification reduces regional risks"""
        
        return competitive_analysis
    
    def _simulate_market_sentiment(self, ticker: str) -> str:
        """Simulate market sentiment analysis"""
        
        sentiment_analysis = f"""• Overall sentiment: CAUTIOUSLY OPTIMISTIC
• Institutional investor interest: MODERATE TO HIGH
• Retail investor activity: BALANCED buying and selling
• Social media sentiment: NEUTRAL with positive catalysts noted
• Options activity: Moderate bullish positioning observed
• Insider trading: No significant insider selling recently
• Short interest: Below industry average, indicating confidence"""
        
        return sentiment_analysis
    
    def _simulate_analyst_opinions(self, ticker: str) -> str:
        """Simulate analyst recommendations and opinions"""
        
        analyst_opinions = f"""• Consensus Rating: BUY (12 analysts)
• Average Price Target: 15% upside from current levels
• Recent Upgrades: 2 firms raised ratings citing strong execution
• Key Catalysts Identified: New product launches, market expansion
• Earnings Revisions: Modest upward revisions for next quarter
• Long-term Growth: Analysts project 8-12% annual growth
• Risk Factors: Supply chain disruptions, competitive pressure"""
        
        return analyst_opinions
    
    def _simulate_regulatory_factors(self, ticker: str) -> str:
        """Simulate regulatory and macroeconomic factors"""
        
        regulatory_factors = f"""• Regulatory Environment: Generally favorable with recent policy support
• Compliance Status: No major regulatory issues or investigations
• Industry Regulations: New standards may require modest capex investments
• Tax Environment: Corporate tax rates remain stable
• Trade Policies: Minimal impact from current trade restrictions
• Environmental Regulations: Company well-positioned for new ESG requirements
• Interest Rate Impact: Moderate sensitivity to rate changes"""
        
        return regulatory_factors
    
    def _simulate_investment_implications(self, ticker: str) -> str:
        """Simulate investment implications based on research"""
        
        implications = f"""• Market Position: Well-positioned for continued growth
• Competitive Advantages: Sustainable moat with strong brand/technology
• Growth Catalysts: Multiple drivers support medium-term expansion
• Risk Factors: Standard industry risks, no company-specific red flags
• Valuation Context: Trading at reasonable valuation relative to growth
• Timing Considerations: Favorable entry point given recent developments
• Portfolio Fit: Suitable for growth-oriented and dividend-focused strategies"""
        
        return implications

# Alternative implementation using actual web search if ExaSearch API is not available
class BackupSearchTool(BaseTool):
    """Backup search tool using web search capabilities"""
    
    name: str = "backup_market_search"
    description: str = "Backup market research using web search"
    args_schema: Type[BaseModel] = ExaSearchInput
    
    def _run(self, query: str) -> str:
        """Backup search implementation"""
        try:
            # This could integrate with other search APIs or web scraping
            # For now, return a placeholder response
            
            return f"""
MARKET RESEARCH RESULTS (Web Search):
Query: {query}

Note: This is a backup search implementation. 
For production use, integrate with ExaSearch API or other market research services.

Recent developments and industry trends would be gathered from:
- Financial news websites
- Company press releases  
- Industry reports
- Analyst research
- Regulatory filings

Key areas to research:
• Recent earnings and guidance
• Industry trends and disruptions
• Competitive landscape changes
• Regulatory developments
• Market sentiment indicators
"""
            
        except Exception as e:
            return f"Backup search error: {str(e)}"
