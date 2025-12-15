import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

class Config:
    # API Keys
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    HF_TOKEN = os.getenv("HF_TOKEN")
    
    # Model configurations
    GEMINI_MODEL = "gemini-2.5-flash"
    FIBO_MODEL = "briaai/FIBO"
    
    # LangChain settings
    LANGCHAIN_TRACING_V2 = os.getenv("LANGCHAIN_TRACING_V2", "false")
    LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY", "")
    
    # Agent settings
    MAX_REFINEMENT_ITERATIONS = 3
    QUALITY_THRESHOLD = 0.85
    
    # Output settings
    OUTPUT_DIR = Path("outputs")
    PARAMS_DIR = Path("outputs/params")
    IMAGES_DIR = Path("outputs/images")
    
    @classmethod
    def validate(cls):
        """Validate that all required config is present"""
        if not cls.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY not found in .env")
        if not cls.HF_TOKEN:
            raise ValueError("HF_TOKEN not found in .env")
        
        # Create output directories
        cls.OUTPUT_DIR.mkdir(exist_ok=True)
        cls.PARAMS_DIR.mkdir(exist_ok=True)
        cls.IMAGES_DIR.mkdir(exist_ok=True)
        
        return True
