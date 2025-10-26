'''
This file is used to load environment variables (like APP_NAME, OPENAI_API_KEY, etc.) from a .env file into your FastAPI application, using Pydantic’s settings system.
Instead of hardcoding values in multiple files, you define them once here and use them anywhere in the app.
'''

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):

    APP_NAME: str
    APP_VERSION: str
    OPENAI_API_KEY: str

    FILE_ALLOWED_TYPES: list
    FILE_MAX_SIZE: int
    FILE_DEFAULT_CHUNK_SIZE: int

    MONGODB_URL: str
    MONGODB_DATABASE: str

    # This tells Pydantic:
    # Load all these variables from a file named .env

    class Config:
        env_file = ".env"

# Helper funcation to easily get the setting anywhere in my app
def get_settings():
    return Settings()