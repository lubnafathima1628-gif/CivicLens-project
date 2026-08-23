import os
from pydantic import BaseModel

class Settings(BaseModel):
    PROJECT_NAME: str = "CivicLens"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "AI-Powered Civic Problem Intelligence & Incident Mapping Platform"
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./civiclens.db")
    
    # Duplicate Detection
    DUPLICATE_RADIUS_METERS: float = 50.0  # 50m radius match
    
    # AI Engine Thresholds
    MIN_VALIDITY_SCORE_THRESHOLD: float = 60.0
    
    # City Center Coordinates (Default Sample City: Metro City Central)
    DEFAULT_LATITUDE: float = 37.7749
    DEFAULT_LONGITUDE: float = -122.4194
    CITY_NAME: str = "Metropolis"
    
    # File Storage
    UPLOAD_DIR: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "uploads")
    SAMPLE_DIR: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "sample_images")

settings = Settings()
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
