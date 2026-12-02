from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openai_api_key: str = ""
    jwt_secret: str = "change-me"
    chroma_dir: str = "./chroma_db"
    top_k: int = 4
    chunk_size: int = 800
    chunk_overlap: int = 100


settings = Settings()
