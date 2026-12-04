from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "nassauTickets API"
    DATABASE_URL: str = "mysql+pymysql://root:root@localhost:3306/nassautickets"
    USE_SQLITE_FALLBACK: bool = False
    SQLITE_URL: str = "sqlite:///./nassautickets_dev.db"

    SECRET_KEY: str = "nassautickets-secret-key-change-me"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 720

    EXPEDIENTE_INICIO_HORA: int = 7
    EXPEDIENTE_FIM_HORA: int = 17
    IGNORAR_HORARIO_EXPEDIENTE: bool = False

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()