from pydantic_settings import BaseSettings
from pathlib import Path

# 数据库文件放在 backend/ 目录下
DB_PATH = Path(__file__).parent.parent.parent / "jobcheck.db"


class Settings(BaseSettings):
    DATABASE_URL: str = f"sqlite+aiosqlite:///{DB_PATH}"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
