from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str
    jwt_secret: str
    jwt_alg: str = "HS256"
    access_token_expires_min: int = 60

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)

settings = Settings()