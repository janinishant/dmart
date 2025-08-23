import os
from urllib.parse import quote_plus
from pydantic_settings import BaseSettings
from pydantic import computed_field, Field, field_validator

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
        encoded_password = quote_plus(self.postgres_password)
        return f"postgresql://{self.postgres_user}:{encoded_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"

    @field_validator('redis_url')
    @classmethod
    def validate_redis_url(cls, value: str) -> str:
        if not value.startswith(('redis://', 'rediss://')):
            return f"redis://{value}"
        return value
    
    class Config:
        case_sensitive = True 

settings = Settings()
