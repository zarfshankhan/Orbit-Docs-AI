
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


# Find the project's root directory
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):

    app_name: str = "Orbit Docs AI API"
    api_v1_prefix: str = "/v1"

    database_url: str = "sqlite:///./orbit_docs.db"

    jwt_secret: str = "CHANGE_THIS_TO_A_LONG_RANDOM_SECRET"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 30

    api_keys: str = "local-dev-api-key:admin"

    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"

    ai_timeout_seconds: float = 15
    ai_max_retries: int = 2

    upload_dir: str = "./storage/uploads"
    max_upload_mb: int = 5

    rate_limit_per_minute: int = 30
    report_dir: str = "./storage/reports"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    def parsed_api_keys(self) -> dict[str, str]:

        result = {}

        for item in self.api_keys.split(","):

            item = item.strip()

            if not item:
                continue

            if ":" in item:
                key, role = item.split(":", 1)
                key = key.strip()
                role = role.strip().lower()
            else:
                key = item
                role = "reader"

            if key and role in {"reader", "editor", "admin"}:
                result[key] = role

        return result


@lru_cache
def get_settings() -> Settings:
    return Settings()
