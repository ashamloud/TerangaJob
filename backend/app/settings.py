from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg2://teranga:teranga@localhost:5432/teranga"
    api_key: str | None = None
    model_dir: str = "./backend/models"

    class Config:
        env_file = ".env"


settings = Settings()
