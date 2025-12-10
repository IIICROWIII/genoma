from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "Genoma Rare Disease Explorer"
    DEBUG: bool = True

    # MongoDB settings:
    MONGO_HOST: str = "localhost"
    MONGO_PORT: int = 27017
    MONGO_DB: str = "genoma_db"

    class Config:
        env_file = ".env"

settings = Settings()
