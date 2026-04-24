from pathlib import Path

from dotenv import load_dotenv
import os


BASE_DIR = Path(__file__).resolve().parents[2]
ENV_PATH = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_PATH)


class Settings:
    PROJECT_NAME: str = "AutoBank Reconciliation Bot"
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://autobank_user:autobank_password@localhost:5432/autobank_db",
    )


settings = Settings()
