import os
from dataclasses import dataclass

@dataclass
class Config:
    # Google Cloud / Vertex AI
    PROJECT_ID: str = "yout-project-id"
    LOCATION: str = "global"
    
    # Models
    # Fallback to 1.5 Flash as 2.5 is likely not available/typo in requirements
    VISION_MODEL: str = "gemini-2.5-flash"
    IMAGE_MODEL: str = "gemini-3-pro-image-preview"
    TRANSLATION_MODEL: str ="gemini-2.5-flash"

    # Storage
    UPLOAD_DIR: str = "./uploads"
    OUTPUT_DIR: str = "./outputs"
    MAX_FILE_SIZE_MB: int = 10
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8080
    TIMEOUT_SECONDS: int = 300

config = Config()
