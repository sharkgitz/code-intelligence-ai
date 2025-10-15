import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', 5242880))  # 5MB default
    UPLOAD_FOLDER = 'uploads'
    DATABASE_URL = os.getenv('DATABASE_URL', 'reviews.db')
    
    # Allowed file extensions
    ALLOWED_EXTENSIONS = {'.py', '.js', '.jsx', '.ts', '.tsx', '.java', 
                          '.cpp', '.c', '.h', '.go', '.rb', '.php', 
                          '.swift', '.kt', '.rs', '.scala'}
    
    # Gemini settings
    GEMINI_MODEL = 'gemini-pro'
    GEMINI_MAX_TOKENS = 4000
    GEMINI_TEMPERATURE = 0.3  # Lower for more consistent analysis
    
    # Rate limiting
    RATE_LIMIT_PER_MINUTE = 60  # Gemini free tier limit

if not Config.GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables!")