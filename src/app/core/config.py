from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_PRIVATE_KEY_PATH: str
    JWT_PUBLIC_KEY_PATH: str

    JWT_ALGORITHM: str = "RS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    JWT_ISSUER: str = "task-manager-auth"
    JWT_AUDIENCE: str = "task-manager-api"

    GOOGLE_CLIENT_ID: str
    GOOGLE_CLIENT_SECRET: str
    SESSION_SECRET: str


    model_config = SettingsConfigDict(         #To configure how Pydantic reads and handles settings.
        env_file=".env",                        #settingconfigdict is a helper 
        extra="ignore"
    )


settings = Settings()
