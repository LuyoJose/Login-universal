# ms_auth/app/core/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, AliasChoices, model_validator
from urllib.parse import urlparse


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",  # evita "extra_forbidden" mientras limpias variables
    )

    # DB
    DATABASE_URL: str

    # Redis: acepta REDIS_URL (redis://host:port/db) o HOST/PORT
    REDIS_URL: str | None = Field(default=None, validation_alias=AliasChoices("REDIS_URL", "redis_url"))
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str | None = None  # <- lo usas en main.py, así que decláralo

    # App
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Derivado
    REDIS_URI: str | None = None

    @model_validator(mode="after")
    def _normalize_redis(self):
        if self.REDIS_URL:
            parsed = urlparse(self.REDIS_URL)
            if parsed.hostname:
                self.REDIS_HOST = parsed.hostname
            if parsed.port:
                self.REDIS_PORT = parsed.port
            # No parseamos password desde URL por seguridad; si lo necesitas:
            # if parsed.password: self.REDIS_PASSWORD = parsed.password
            self.REDIS_URI = self.REDIS_URL
        else:
            # Construimos una URL simple si no tienes REDIS_URL
            # (ajusta db index si no quieres /0)
            self.REDIS_URI = f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/0"
        return self


settings = Settings()
