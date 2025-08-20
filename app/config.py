from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    ENV: str = Field(default="dev")
    DATABASE_URL: str = Field(default="sqlite:///./studentdb.sqlite3")
    SECRET_KEY: str = Field(default="change-me")
    CSRF_SECRET: str = Field(default="change-me-too")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=60*24)

    GOOGLE_SHEETS_KEYFILE_PATH: str | None = None
    GOOGLE_SHEETS_SPREADSHEET_ID: str | None = None
    GOOGLE_SHEETS_WORKSHEET_NAME: str | None = None

    class Config:
        env_file = ".env"

@lru_cache
def get_settings() -> Settings:
    return Settings()
