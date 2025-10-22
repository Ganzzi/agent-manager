"""Configuration management for Agent Manager."""

import os
from typing import Optional
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class DatabaseConfig(BaseModel):
    """Database configuration settings."""

    host: str = Field(default_factory=lambda: os.getenv("POSTGRES_HOST", "localhost"))
    port: int = Field(default_factory=lambda: int(os.getenv("POSTGRES_PORT", "5432")))
    user: str = Field(default_factory=lambda: os.getenv("POSTGRES_USER", "postgres"))
    password: str = Field(default_factory=lambda: os.getenv("POSTGRES_PASSWORD", ""))
    database: str = Field(default_factory=lambda: os.getenv("POSTGRES_DB", "agent_manager"))
    max_pool_size: int = Field(default_factory=lambda: int(os.getenv("DB_POOL_MAX", "10")))

    def get_dsn(self) -> str:
        """Get PostgreSQL DSN connection string."""
        return (
            f"postgresql://{self.user}:{self.password}" f"@{self.host}:{self.port}/{self.database}"
        )


class Config(BaseModel):
    """Main configuration for Agent Manager."""

    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    log_level: str = Field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))
