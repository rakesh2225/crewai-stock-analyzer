# utils/config.py
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration settings for the stock analysis system"""
    
    # API Keys
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    EXASEARCH_API_KEY = os.getenv('EXASEARCH_API_KEY')  # Optional
    
    # CrewAI Settings
    CREW_VERBOSE = True
    CREW_MEMORY = True
    
    # Analysis Settings
    HISTORICAL_YEARS = 5
    ANALYSIS_TIMEOUT = 300  # 5 minutes
    
    # Output Settings
    MAX_OUTPUT_LENGTH = 5000
    INCLUDE_DISCLAIMERS = True
    
    @classmethod
    def validate_config(cls):
        """Validate required configuration"""
        if not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required in environment variables")
        
        return True
