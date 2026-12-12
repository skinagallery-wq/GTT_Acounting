from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "postgresql+psycopg://ledgerly:change-this-password@localhost:5432/ledgerly"
    jwt_secret: str = "LOCAL_DEVELOPMENT_ONLY_CHANGE_THIS_SECRET_32_CHARS"
    access_token_minutes: int = 30
    cors_origins: str = "http://localhost:3000"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [v.strip() for v in self.cors_origins.split(",") if v.strip()]

settings = Settings()
if settings.app_env != "development" and (len(settings.jwt_secret) < 32 or "CHANGE_THIS" in settings.jwt_secret):
    raise RuntimeError("Set a unique JWT_SECRET of at least 32 characters before deployment")
