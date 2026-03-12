import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    MODEL = os.getenv("ARCHANGEL_MODEL", "gpt-4-turbo-preview")
    PROVIDER = os.getenv("ARCHANGEL_PROVIDER", "openai")  # openai or ollama

config = Config()
