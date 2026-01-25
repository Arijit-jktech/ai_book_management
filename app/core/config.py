import os

class Settings:
    PROJECT_NAME = "Intelligent Book Management System"

    POSTGRES_USER = os.getenv("POSTGRES_USER")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
    POSTGRES_DB = os.getenv("POSTGRES_DB")

    DATABASE_URL = (
        f"postgresql+asyncpg://{POSTGRES_USER}:{POSTGRES_PASSWORD}"
        f"@postgres:5432/{POSTGRES_DB}"
    )

    # JWT settings
    SECRET_KEY = os.getenv("SECRET_KEY", "super-secret-key-change-this")
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 60*24  # 1 day

    # Groq LLM settings
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

    REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

settings = Settings()
