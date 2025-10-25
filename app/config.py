"""Configuration management using pydantic-settings"""
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # MCP Server
    mcp_server_host: str = Field(default="0.0.0.0")
    mcp_server_port: int = Field(default=8001)

    # PostgreSQL
    postgres_host: str = Field(default="localhost")
    postgres_port: int = Field(default=5432)
    postgres_db: str = Field(default="mcp_data")
    postgres_user: str = Field(default="mcp_user")
    postgres_password: str = Field(default="changeme")

    # Redis
    redis_host: str = Field(default="localhost")
    redis_port: int = Field(default=6379)

    # Application
    service_name: str = Field(default="simple-mcp-server")
    environment: str = Field(default="development")
    log_level: str = Field(default="INFO")

    @property
    def postgres_url(self) -> str:
        """Build PostgreSQL connection URL"""
        return f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"

    @property
    def redis_url(self) -> str:
        """Build Redis connection URL"""
        return f"redis://{self.redis_host}:{self.redis_port}"


settings = Settings()