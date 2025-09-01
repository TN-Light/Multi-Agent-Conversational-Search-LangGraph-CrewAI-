"""Application settings and configuration."""

from pydantic_settings import BaseSettings
from typing import List, Optional

class Settings(BaseSettings):
    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    DEBUG: bool = False
    
    # OpenAI Configuration
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4-turbo"
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-large"
    
    # Alternative LLM APIs (optional)
    ANTHROPIC_API_KEY: Optional[str] = None
    COHERE_API_KEY: Optional[str] = None
    
    # Database Configuration
    NEO4J_URI: str = "bolt://localhost:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str
    NEO4J_DATABASE: str = "neo4j"
    
    REDIS_URL: str = "redis://localhost:6379"
    REDIS_PASSWORD: Optional[str] = None
    
    # Vector Store Configuration
    CHROMA_HOST: str = "localhost"
    CHROMA_PORT: int = 8000
    CHROMA_COLLECTION_NAME: str = "conversational_search"
    
    # Search Configuration
    VECTOR_SEARCH_WEIGHT: float = 0.4
    KEYWORD_SEARCH_WEIGHT: float = 0.3
    GRAPH_SEARCH_WEIGHT: float = 0.3
    MAX_RETRIEVAL_DOCUMENTS: int = 20
    
    # Logging
    LOG_LEVEL: str = "INFO"
    ENABLE_QUERY_LOGGING: bool = True
    ENABLE_PERFORMANCE_METRICS: bool = True
    
    # Security
    ALLOWED_API_KEYS: List[str] = []
    
    # Monitoring Configuration (optional)
    GRAFANA_USER: Optional[str] = None
    GRAFANA_PASSWORD: Optional[str] = None
    
    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
