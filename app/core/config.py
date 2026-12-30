from functools import lru_cache

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    APP_NAME: str = "JobScout Machine"
    APP_ENV: str = "development"
    SECRET_KEY: str
    DEBUG: bool = False

    # Banco: use DATABASE_URL (ex.: a do Neon) ou as variáveis DB_*
    DATABASE_URL: str = ""
    DB_HOST: str = "postgres"
    DB_PORT: int = 5432
    DB_NAME: str = "jobscout"
    DB_USER: str = "jobscout"
    DB_PASSWORD: str = ""

    # Auth
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    FERNET_KEY: str

    # Cabeçalho do proxy com o IP do visitante (vazio = IP da conexão)
    CLIENT_IP_HEADER: str = ""

    @model_validator(mode="after")
    def build_database_url(self) -> "Settings":
        url = self.DATABASE_URL.strip()
        if not url:
            if not self.DB_PASSWORD:
                raise ValueError("defina DATABASE_URL ou DB_PASSWORD")
            url = (
                f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}"
                f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            )
        # O projeto usa psycopg2; o padrão do SQLAlchemy seria outro driver
        for prefix in ("postgresql://", "postgres://"):
            if url.startswith(prefix):
                url = "postgresql+psycopg2://" + url.removeprefix(prefix)
        self.DATABASE_URL = url
        return self

    @field_validator("FERNET_KEY")
    @classmethod
    def fernet_key_must_be_valid(cls, v: str) -> str:
        if not v or len(v) < 32:
            raise ValueError(
                "FERNET_KEY deve ser definida. Gere com: python -c "
                '"from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"'
            )
        return v

    # Cadastro por convite (vazio = cadastro fechado)
    INVITE_CODE: str = ""

    # Upload
    UPLOAD_DIR: str = "/app/uploads"
    MAX_UPLOAD_SIZE_MB: int = 10

    # Email
    MAIL_ENABLED: bool = False
    MAIL_USERNAME: str = ""
    MAIL_PASSWORD: str = ""
    MAIL_FROM: str = "noreply@jobscout.local"
    MAIL_PORT: int = 587
    MAIL_SERVER: str = "smtp.gmail.com"
    MAIL_STARTTLS: bool = True


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
