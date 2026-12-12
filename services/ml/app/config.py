"""Application configuration loaded via pydantic-settings."""

import os
from pathlib import Path
from typing import Literal
from urllib.parse import urlparse

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration class for the ML backend.

    Accepts cloud-injected MySQL variables as fallbacks so you only
    need to set API_KEY manually; all DB credentials can be shared
    from container environment variables.
    """

    # Environment
    APP_ENV: Literal["development", "production", "testing"] = "development"
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    API_KEY: str = Field(
        default="CHANGE_ME_AUTO_GENERATED_ON_DEPLOY",
        description="Shared secret API key required on all protected endpoints",
    )

    # Database — primary names (DB_*), with cloud-injected MYSQL* as fallbacks resolved below
    DB_HOST: str = "mysql"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "CHANGE_ME_AUTO_GENERATED_ON_DEPLOY"
    DB_NAME: str = "db_chege_jira"
    REDIS_URL: str = "redis://redis:6379/0"

    # LLM Settings
    MODELS_DIR: Path = Path("/app/models")
    DEFAULT_MODEL: str = "phi3-mini"
    N_GPU_LAYERS: int = 0
    N_THREADS: int = 4
    N_CTX: int = 4096

    # S3 / MinIO Object Storage
    S3_ENDPOINT: str = "http://minio:9000"
    S3_ACCESS_KEY: str = "minio_admin"
    S3_SECRET_KEY: str = "CHANGE_ME_AUTO_GENERATED_ON_DEPLOY"
    S3_REGION: str = "us-east-1"
    S3_BUCKET_ATTACHMENTS: str = "agile-attachments"

    # Model Mapping (key -> filename)
    MODEL_FILES: dict[str, str] = {
        "mistral-7b": "mistral-7b-instruct-v0.2.Q4_K_M.gguf",
        "llama3-8b": "Meta-Llama-3-8B-Instruct.Q4_K_M.gguf",
        "phi3-mini": "Phi-3-mini-4k-instruct.Q4_K_M.gguf",
        "deepseek-7b": "deepseek-coder-7b-instruct.Q4_K_M.gguf",
    }

    # CORS
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost",
        "http://localhost:80",
        "http://127.0.0.1",
        "http://127.0.0.1:80",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://chege-jira-webapp",
        "http://chege-jira-webapp:80",
        "http://localhost:9001",
        "http://127.0.0.1:9001",
    ]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @model_validator(mode="after")
    def _resolve_db_from_cloud_env(self) -> "Settings":
        """
        Apply cloud MySQL alias env vars as fallbacks when the primary DB_*
        vars are still at their defaults. Supports both individual vars and the
        MYSQL_URL / DATABASE_URL connection string formats.

        Priority:
          1. DB_HOST / DB_USER / DB_PASSWORD / DB_NAME (explicit, highest)
          2. MYSQL_URL or DATABASE_URL (full DSN string)
          3. MYSQLHOST / MYSQLUSER / MYSQLPASSWORD / MYSQLDATABASE (Cloud SQL / PaaS auto)
        """
        env = os.environ

        # --- DSN parsing (MYSQL_URL or DATABASE_URL) ---
        dsn_raw = env.get("MYSQL_URL") or env.get("DATABASE_URL") or ""
        if dsn_raw:
            try:
                parsed = urlparse(dsn_raw)
                if self.DB_HOST == "mysql":
                    self.DB_HOST = parsed.hostname or self.DB_HOST
                if self.DB_PORT == 3306 and parsed.port:
                    self.DB_PORT = parsed.port
                if self.DB_USER == "root":
                    self.DB_USER = parsed.username or self.DB_USER
                if self.DB_PASSWORD in ("root_password", "CHANGE_ME_AUTO_GENERATED_ON_DEPLOY"):
                    self.DB_PASSWORD = parsed.password or self.DB_PASSWORD
                if self.DB_NAME == "db_chege_jira":
                    self.DB_NAME = (parsed.path or "/").lstrip("/") or self.DB_NAME
            except Exception:
                pass

        # --- Cloud SQL / Standard short-form aliases (MYSQLHOST / MYSQLUSER / etc.) ---
        if self.DB_HOST == "mysql" and env.get("MYSQLHOST"):
            self.DB_HOST = env["MYSQLHOST"]
        if self.DB_USER == "root" and env.get("MYSQLUSER"):
            self.DB_USER = env["MYSQLUSER"]
        if self.DB_PASSWORD in ("root_password", "CHANGE_ME_AUTO_GENERATED_ON_DEPLOY") and env.get("MYSQLPASSWORD"):
            self.DB_PASSWORD = env["MYSQLPASSWORD"]
        if self.DB_NAME == "db_chege_jira":
            self.DB_NAME = env.get("MYSQLDATABASE") or env.get("MYSQL_DATABASE") or self.DB_NAME
        if self.DB_PORT == 3306 and env.get("MYSQLPORT"):
            try:
                self.DB_PORT = int(env["MYSQLPORT"])
            except ValueError:
                pass

        # --- ML_API_KEY alias support for local dev and microservice parity ---
        if self.API_KEY in ("chege_jira_ml_super_secret_key_2026", "CHANGE_ME_AUTO_GENERATED_ON_DEPLOY") and env.get("ML_API_KEY"):
            self.API_KEY = env["ML_API_KEY"]

        return self

    @property
    def async_database_url(self) -> str:
        """Generate SQLAlchemy async MySQL connection URL."""
        return (
            f"mysql+aiomysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"
        )


settings = Settings()
