from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Конфигурация приложения.
    Значения читаются из переменных окружения или файла .env.
    Код не содержит захардкоженных настроек.
    """
    app_name: str = "Layered App"
    app_version: str = "1.0.0"
    debug: bool = False
    database_url: str = "sqlite:///./app.db"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()