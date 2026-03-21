from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = Field(alias="APP_NAME")
    app_env: str = Field(alias="APP_ENV")
    app_host: str = Field(alias="APP_HOST")
    app_port: int = Field(alias="APP_PORT")
    log_level: str = Field(alias="LOG_LEVEL")

    db_host: str = Field(alias="DB_HOST")
    db_port: int = Field(alias="DB_PORT")
    db_name: str = Field(alias="DB_NAME")
    db_user: str = Field(alias="DB_USER")
    db_password: str = Field(alias="DB_PASSWORD")

    openai_api_key: str = Field(alias="OPENAI_API_KEY")
    openai_model: str = Field(alias="OPENAI_MODEL")
    openai_reasoning_effort: str = Field(alias="OPENAI_REASONING_EFFORT")
    openai_insights_cache_ttl_seconds: int = Field(alias="OPENAI_INSIGHTS_CACHE_TTL_SECONDS")
    upload_rate_limit: int = Field(alias="UPLOAD_RATE_LIMIT")
    upload_rate_window_seconds: int = Field(alias="UPLOAD_RATE_WINDOW_SECONDS")
    max_upload_file_size_bytes: int = Field(alias="MAX_UPLOAD_FILE_SIZE_BYTES")
    max_upload_rows: int = Field(alias="MAX_UPLOAD_ROWS")
    cors_allow_origins: str = Field(default="*", alias="CORS_ALLOW_ORIGINS")
    cors_allow_methods: str = Field(default="*", alias="CORS_ALLOW_METHODS")
    cors_allow_headers: str = Field(default="*", alias="CORS_ALLOW_HEADERS")
    cors_allow_credentials: bool = Field(default=False, alias="CORS_ALLOW_CREDENTIALS")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )

    @property
    def cors_origins_list(self) -> list[str]:
        return self._split_csv_setting(self.cors_allow_origins)

    @property
    def cors_methods_list(self) -> list[str]:
        return self._split_csv_setting(self.cors_allow_methods)

    @property
    def cors_headers_list(self) -> list[str]:
        return self._split_csv_setting(self.cors_allow_headers)

    def _split_csv_setting(self, value: str) -> list[str]:
        items = [item.strip() for item in value.split(",") if item.strip()]
        return items or ["*"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
