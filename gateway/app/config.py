import os
from pydantic_settings import BaseSettings
from pydantic import computed_field, Field

class Settings(BaseSettings):
    # Database configuration - explicit env mapping to prevent scrambling
    postgres_host: str = Field(env='POSTGRES_HOST')
    postgres_port: int = Field(default=5432, env='POSTGRES_PORT')
    postgres_db: str = Field(default="dmart", env='POSTGRES_DB')
    postgres_user: str = Field(default="elon", env='POSTGRES_USER')
    postgres_password: str = Field(env='POSTGRES_PASSWORD')
    
    # Redis configuration
    redis_url: str = Field(env='REDIS_URL')
    
    # Optional configuration
    redis_cache_ttl: int = Field(default=300, env='REDIS_CACHE_TTL')
    environment: str = Field(default="development", env='ENVIRONMENT')
    
    @computed_field
    @property
    def database_url(self) -> str:
        return f"postgresql://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
    
    class Config:
        case_sensitive = True  # Exact case matching

# Debug: Print environment variables
print("Environment variables:")
for key in ['POSTGRES_HOST', 'POSTGRES_PASSWORD', 'REDIS_URL']:
    print(f"{key}: {os.environ.get(key, 'NOT_FOUND')}")

settings = Settings()