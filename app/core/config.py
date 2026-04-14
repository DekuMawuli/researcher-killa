from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/research_intel"
    app_timezone: str = "Africa/Accra"

    default_digest_email: str = "you@example.com"
    default_delivery_day: str = "sun"
    default_delivery_hour: int = 18
    default_delivery_minute: int = 0

    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "Research Intel <digest@example.com>"

    enable_weekly_scheduler: bool = True
    enable_daily_discovery: bool = True


settings = Settings()
