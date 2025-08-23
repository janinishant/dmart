import os
from urllib.parse import quote_plus
from pydantic_settings import BaseSettings
from pydantic import computed_field, Field

class Settings(BaseSettings):
    # Database configuration - use alias for environment variable names
    postgres_host: str = Field(alias='POSTGRES_HOST')
    postgres_port: int = Field(default=5432, alias='POSTGRES_PORT')
    postgres_db: str = Field(default="dmart", alias='POSTGRES_DB')
    postgres_user: str = Field(default="elon", alias='POSTGRES_USER')
    postgres_password: str = Field(alias='POSTGRES_PASSWORD')
    
    # Redis configuration
    redis_url: str = Field(alias='REDIS_URL')
    
    # Optional configuration
    redis_cache_ttl: int = Field(default=300, alias='REDIS_CACHE_TTL')
    environment: str = Field(default="development", alias='ENVIRONMENT')
    
    @computed_field
    @property
    def database_url(self) -> str:
        # URL encode the password to handle special characters like #
        encoded_password = quote_plus(self.postgres_password)
        return f"postgresql://{self.postgres_user}:{encoded_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
    
    class Config:
        case_sensitive = True  # Exact case matching

# Debug: Print environment variables
print("Environment variables:")
for key in ['POSTGRES_HOST', 'POSTGRES_PASSWORD', 'REDIS_URL']:
    print(f"{key}: {os.environ.get(key, 'NOT_FOUND')}")

settings = Settings()

# Debug: Print parsed settings
print("Parsed settings:")
print(f"Host: {settings.postgres_host}")
print(f"User: {settings.postgres_user}")
print(f"Password: {settings.postgres_password}")
print(f"Database URL: {settings.database_url}")