# crew.py
from crewai import Crew, Process
from agents.financial_analyst import FinancialAnalyst
from agents.market_researcher import MarketResearcher
from agents.risk_specialist import RiskSpecialist
from agents.growth_evaluator import GrowthEvaluator
from agents.strategy_synthesizer import StrategySynthesizer
from tasks.analysis_tasks import AnalysisTasks

class StockAnalysisCrew:
    """Main crew orchestrator for stock analysis"""
    
    def __init__(self):
        """Initialize all agents and tasks"""
        self.agents = self._create_agents()
        self.tasks = self._create_tasks()
        self.crew = self._create_crew()
    
    def _create_agents(self):
        """Create and return all specialized agents"""
        return {
            'financial_analyst': FinancialAnalyst().create_agent(),
            'market_researcher': MarketResearcher().create_agent(),
            'risk_specialist': RiskSpecialist().create_agent(),
            'growth_evaluator': GrowthEvaluator().create_agent(),
            'strategy_synthesizer': StrategySynthesizer().create_agent()
        }
    
    def _create_tasks(self):
        """Create and return all analysis tasks"""
        task_creator = AnalysisTasks()
        return {
            'data_collection': task_creator.data_collection_task(self.agents['financial_analyst']),
            'market_research': task_creator.market_research_task(self.agents['market_researcher']),
            'risk_assessment': task_creator.risk_assessment_task(self.agents['risk_specialist']),
            'growth_analysis': task_creator.growth_analysis_task(self.agents['growth_evaluator']),
            'final_recommendation': task_creator.final_recommendation_task(self.agents['strategy_synthesizer'])
        }
    
    def _create_crew(self):
        """Create and configure the crew"""
        return Crew(
            agents=list(self.agents.values()),
            tasks=list(self.tasks.values()),
            verbose=True,  # Show detailed progress
            process=Process.sequential,
            memory=True,  # Enable memory for better collaboration
            embedder={
                "provider": "openai",
                "config": {
                    "model": "text-embedding-ada-002"
                }
            }
        )
    
    def run(self, inputs):
        """Execute the analysis crew"""
        return self.crew.kickoff(inputs=inputs)
