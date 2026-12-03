from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Authentication
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Database
    DATABASE_URL: str
    PGUSER: str
    PGPASSWORD: str
    PGHOST: str
    PGPORT: int
    PGDATABASE: str

    # AI service
    GEMINI_API_KEY: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )

settings = Settings()