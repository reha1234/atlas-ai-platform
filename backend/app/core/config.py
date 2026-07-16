from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Atlas API"
    app_env: str = "development"
    app_port: int = 8000

    database_url: str

    redis_url: str = "redis://localhost:6379"

    openai_api_key: str = ""

    chroma_host: str = "http://localhost:8001"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()