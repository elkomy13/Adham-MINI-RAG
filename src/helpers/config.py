'''
This file is used to load environment variables (like APP_NAME, OPENAI_API_KEY, etc.) from a .env file into your FastAPI application, using Pydantic’s settings system.
Instead of hardcoding values in multiple files, you define them once here and use them anywhere in the app.
'''

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):

    APP_NAME: str
    APP_VERSION: str

    FILE_ALLOWED_TYPES: list
    FILE_MAX_SIZE: int
    FILE_DEFAULT_CHUNK_SIZE: int

    POSTGRES_USERNAME: str
    POSTGRES_PASSWORD: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int
    POSTGRES_MAIN_DATABASE: str

    MONGODB_URL: str
    MONGODB_DATABASE: str


    OPENAI_API_KEY: str = None
    OPENAI_API_URL: str = None
    COHERE_API_KEY: str = None
    
    GENERATION_BACKEND: str 
    EMBEDDING_BACKEND: str 


    GENERATION_MODEL_ID_LITERAL:List[str] = None
    GENERATION_MODEL_ID: str = None
    GENERATION_MODEL_URL:str =None
    EMBEDDING_MODEL_URL: str = None
    EMBEDDING_MODEL_ID: str = None
    EMBEDDING_MODEL_SIZE: int = None

    INPUT_DEFAULT_MAX_CHARACTERS: int = None
    GENERATION_DEFAULT_MAX_TOKENS: int = None
    GENERATION_DEFAULT_TEMPERATURE: float = None

    VECTOR_DB_BACKEND_LITERAL: list[str] = None
    VECTOR_DB_BACKEND: str
    VECTOR_DB_PATH: str 
    VECTOR_DB_DISTANCE_METHOD: str 
    VECTOR_DB_PGVEC_INDEX_THRESHOLd : int = 100


    NEO4J_URI: str
    NEO4J_USERNAME: str
    NEO4J_PASSWORD: str
    NEO4J_DATABASE: str
    AURA_INSTANCEID: str
    AURA_INSTANCENAME: str


    DEFAULT_LANG:str = "ar"
    PRIMARY_LANG:str = "ar"

    # This tells Pydantic:
    # Load all these variables from a file named .env

    class Config:
        env_file = ".env"

# Helper funcation to easily get the setting anywhere in my app
def get_settings():
    return Settings()