from pydantic_settings import BaseSettings, SettingsConfigDict

# Keep application settings in one place and load their values from environment variables.
class Settings(BaseSettings):
    # Database connection URL and JWT secret are supplied through the .env file.
    DATABASE_URL:str
    SECRET_KEY:str

    # HS256 is the algorithm used to sign and verify authentication tokens.
    ALGORITHM:str="HS256"

    # Access tokens expire after 30 minutes by default.
    ACCESS_TOKEN_EXPIRE_MINUTES: int =30

    # Load environment variables from the .env file using UTF-8 encoding.
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )

# Create one settings object that can be imported throughout the application.
settings=Settings()
