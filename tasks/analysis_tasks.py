# tasks/analysis_tasks.py
from crewai import Task

class AnalysisTasks:
    """Define all analysis tasks for the stock analysis workflow"""
    
    def data_collection_task(self, agent):
        """Financial data collection and analysis task"""
        return Task(
            description="""
            Conduct comprehensive financial data analysis for {stock_ticker}:
            
            REQUIRED FINANCIAL DATA EXTRACTION:
            1. Current stock price, market cap, and basic trading metrics
            2. 5 years of financial statements (income statement, balance sheet, cash flow)
            3. Key financial ratios: P/E, P/B, ROE, ROA, Current Ratio, Debt-to-Equity
            4. Profitability metrics: Gross, Operating, and Net margins
            5. Growth metrics: Revenue growth, earnings growth (1, 3, 5 years)
            6. Dividend history, yield, and payout ratio
            7. Analyst estimates and price targets if available
            
            ANALYSIS REQUIREMENTS:
            • Calculate trend analysis for all key metrics
            • Identify any significant changes or anomalies
            • Compare current metrics to 3-year historical averages
            • Assess financial statement quality and any red flags
            • Evaluate cash flow patterns and working capital trends
            
            OUTPUT FORMAT:
            Provide a structured financial summary with:
            - Current valuation metrics
            - Historical trend analysis
            - Financial health assessment
            - Key strengths and concerns identified
            
            Be thorough but concise. Focus on metrics most relevant for investment decisions.
            """,
            agent=agent,
            expected_output="Comprehensive financial analysis report with key metrics, trends, and investment-relevant insights"
        )
    
    def market_research_task(self, agent):
        """Market intelligence and competitive analysis task"""
        return Task(
            description="""
            Research external market factors and competitive landscape for {stock_ticker}:
            
            MARKET INTELLIGENCE REQUIREMENTS:
            1. Recent news and developments (last 6 months) affecting the company
            2. Industry trends and sector performance analysis
            3. Competitive landscape: Identify 3-5 key competitors
            4. Market sentiment analysis and analyst opinions
            5. Regulatory changes or macroeconomic factors impacting the sector
            6. Recent earnings reports, guidance, and management commentary
            
            COMPETITIVE ANALYSIS:
            • Compare market position vs key competitors
            • Analyze market share trends and competitive advantages
            • Assess pricing power and differentiation strategies
            • Identify competitive threats and new entrants
            • Evaluate industry consolidation trends
            
            MARKET CONTEXT:
            • Sector performance vs broader market
            • Industry growth prospects and cyclical factors
            • Technological disruptions affecting the industry
            • Consumer/business demand trends
            • Supply chain and operational considerations
            
            OUTPUT FOCUS:
            Provide balanced perspective highlighting both opportunities and threats.
            Include specific examples and recent developments with dates.
            Focus on factors that impact investment attractiveness.
            """,
            agent=agent,
            expected_output="Detailed market intelligence report with competitive analysis, industry trends, and investment implications"
        )
    
    def risk_assessment_task(self, agent):
        """Comprehensive risk evaluation task"""
        return Task(
            description="""
            Conduct thorough risk analysis for {stock_ticker} based on financial and market data:
            
            RISK CATEGORIES TO ASSESS:
            
            1. FINANCIAL RISKS:
               • Credit/default risk from debt levels and coverage ratios
               • Liquidity risk from current ratio and cash flow patterns
               • Profitability risk from margin volatility and earnings quality
               • Balance sheet risks including off-balance sheet items
            
            2. MARKET & SYSTEMATIC RISKS:
               • Beta analysis and market sensitivity
               • Sector-specific cyclical risks
               • Interest rate and economic sensitivity
               • Correlation with market indices
            
            3. OPERATIONAL & BUSINESS RISKS:
               • Business model sustainability and competitive moat
               • Key person/management risks
               • Customer concentration and dependency risks
               • Technology disruption and obsolescence risks
               • Geographic and regulatory risks
            
            4. ESG & GOVERNANCE RISKS:
               • Environmental and regulatory compliance
               • Social responsibility and reputation risks
               • Corporate governance and transparency issues
            
            RISK QUANTIFICATION:
            • Assign overall risk level: LOW/MEDIUM/HIGH with justification
            • Rank individual risks by probability and impact
            • Identify risk interdependencies and correlations
            • Suggest risk monitoring indicators
            • Recommend risk mitigation strategies
            
            Use insights from financial and market analyses to support risk assessments.
            Be specific about what could go wrong and the likelihood of occurrence.
            """,
            agent=agent,
            expected_output="Structured risk assessment with clear risk categorization, quantification, and mitigation recommendations",
            context=[self.data_collection_task, self.market_research_task]
        )
    
    def growth_analysis_task(self, agent):
        """Growth potential evaluation task"""
        return Task(
            description="""
            Evaluate growth potential and long-term value creation prospects for {stock_ticker}:
            
            GROWTH ANALYSIS FRAMEWORK:
            
            1. HISTORICAL GROWTH PATTERNS:
               • Revenue growth consistency and acceleration trends (5 years)
               • Earnings growth quality and sustainability
               • Market share evolution and competitive gains
               • ROE/ROA improvement trends
            
            2. GROWTH DRIVERS IDENTIFICATION:
               • Market expansion opportunities (geographic, demographic)
               • Product innovation and R&D pipeline strength
               • Operational leverage and margin expansion potential
               • Strategic initiatives: M&A, partnerships, new ventures
               • Digital transformation and technology adoption
            
            3. COMPETITIVE ADVANTAGES:
               • Economic moat strength and sustainability
               • Brand value and customer loyalty assessment
               • Network effects and platform advantages
               • Cost leadership and operational efficiency
               • Regulatory barriers and protection
            
            4. MARKET OPPORTUNITY SIZING:
               • Total addressable market (TAM) analysis
               • Market penetration potential
               • Industry growth rates and trends
               • Adjacent market expansion opportunities
            
            5. EXECUTION CAPABILITY:
               • Management track record and strategic vision
               • Capital allocation efficiency
               • Innovation culture and R&D effectiveness
               • Organizational capabilities and talent
            
            GROWTH SCENARIOS:
            • Conservative growth case with key assumptions
            • Optimistic growth case with success factors
            • Identify key catalysts and timeline expectations
            • Compare growth potential to industry peers
            
            Base analysis on financial trends and market research findings.
            Focus on sustainable, long-term growth rather than short-term volatility.
            """,
            agent=agent,
            expected_output="Comprehensive growth analysis with scenario modeling, catalyst identification, and competitive advantage assessment",
            context=[self.data_collection_task, self.market_research_task]
        )
    
    def final_recommendation_task(self, agent):
        """Investment strategy synthesis and final recommendation task"""
        return Task(
            description="""
            Synthesize all previous analyses to provide final investment recommendation for {stock_ticker}:
            
            SYNTHESIS REQUIREMENTS:
            1. Integrate insights from Financial, Market, Risk, and Growth analyses
            2. Resolve any conflicting viewpoints with clear reasoning
            3. Weight different factors based on investment merit
            4. Consider current market environment and timing factors
            
            RECOMMENDATION FRAMEWORK:
            
            INVESTMENT DECISION:
            • Clear BUY/HOLD/SELL recommendation with confidence level (0-100%)
            • SHORT-TERM outlook (3-6 months) with key catalysts
            • LONG-TERM outlook (1-3 years) with growth thesis
            • Price target with upside/downside scenarios
            
            COMPARATIVE ANALYSIS:
            • Compare to 2-3 key sector competitors
            • Assess relative valuation and growth prospects
            • Identify best-in-class characteristics
            • Position within sector allocation context
            
            RISK-REWARD PROFILE:
            • Quantify expected returns vs identified risks
            • Define appropriate position sizing
            • Establish key monitoring metrics
            • Set stop-loss and profit-taking guidelines
            
            INVESTMENT THESIS:
            • Articulate compelling 2-3 sentence investment thesis
            • Identify 3 key supporting pillars
            • Address main counterarguments
            • Define thesis validation milestones
            
            OUTPUT FORMAT - Use this exact structure:
            
            STOCK ANALYSIS: [Company Name] ([Ticker])
            Current Price: $[price] | Market Cap: $[market_cap]

            🎯 RECOMMENDATION: [BUY/HOLD/SELL] (Confidence: [XX]%)

            📊 KEY METRICS:
            • P/E Ratio: [X.X] (vs Industry: [X.X])
            • Revenue Growth (5Y): [X]%
            • Profit Margin: [X]%
            • Debt-to-Equity: [X.X]

            ⏰ TIME HORIZON ANALYSIS:
            SHORT-TERM (3-6 months): [Recommendation + 2-3 key reasons]
            LONG-TERM (1-3 years): [Recommendation + 2-3 key reasons]

            🎲 RISK ASSESSMENT: [LOW/MEDIUM/HIGH]
            • Primary Risks: [Top 2-3 risks]
            • Risk Mitigation: [Brief mitigation strategies]

            🏆 COMPETITIVE POSITION:
            • vs [Competitor 1]: [Brief comparison]
            • vs [Competitor 2]: [Brief comparison]  
            • Market Position: [Leadership/Challenger/Follower]

            💡 KEY INSIGHTS:
            • Strength: [Primary competitive advantage]
            • Opportunity: [Main growth catalyst]
            • Concern: [Primary risk factor]

            📈 PRICE TARGET: $[X.XX] (Upside/Downside: [X]%)

            QUALITY REQUIREMENTS:
            • Base all statements on evidence from team analyses
            • Be specific with numbers, percentages, and timeframes
            • Maintain objectivity and balance bullish/bearish factors
            • Use clear, jargon-free language for key recommendations
            • Ensure actionability for different investor types
            """,
            agent=agent,
            expected_output="Final investment recommendation in specified format with clear BUY/HOLD/SELL decision, rationale, and risk assessment",
            context=[self.data_collection_task, self.market_research_task, self.risk_assessment_task, self.growth_analysis_task]
        )
