import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Ollama settings for AI decision making
    OLLAMA_HOST = os.getenv('OLLAMA_HOST', 'http://localhost:11434')
    OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama3')
    
    # Amazon scraping settings
    AMAZON_BASE_URL = "https://www.amazon.com"
    USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    
    # Search preferences
    MAX_RESULTS_PER_SEARCH = 20
    MIN_REVIEW_COUNT = 0
    MIN_RATING = 3.5
    
    # Price thresholds
    PRICE_COMPARISON_THRESHOLD = 0.1  # 10% price difference
    
    # Selenium settings
    HEADLESS_BROWSER = True
    IMPLICIT_WAIT = 10