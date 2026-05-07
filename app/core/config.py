from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # -----------------------------
    # Postgres Config
    # -----------------------------
    postgres_user: str
    postgres_password: str
    postgres_db: str
    postgres_host: str
    postgres_port: int

    # -----------------------------
    # Redis Config
    # -----------------------------
    redis_host: str
    redis_port: int
    redis_password: str
    redis_db: int

    # -----------------------------
    # Auth Config
    # -----------------------------
    secret_key: str = "change-me-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 15

    # -----------------------------
    # Pydantic v2 Config
    # -----------------------------
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="allow"  # prevents unknown env vars like DATABASE_URL
    )

    # -----------------------------
    # Computed Properties
    # -----------------------------
    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.postgres_user}:"
            f"{self.postgres_password}@{self.postgres_host}:"
            f"{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def redis_url(self) -> str:
        return (
            f"redis://:{self.redis_password}@"
            f"{self.redis_host}:{self.redis_port}/{self.redis_db}"
        )


# -----------------------------
# Instantiate Settings
# -----------------------------
try:
    settings = Settings()
    print("✅ Settings loaded successfully")
except Exception as e:
    print("❌ Settings failed:", e)
    raise