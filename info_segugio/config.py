import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Completamento via OpenAI
    LLM_MODEL = "gpt-4o-mini"
    LLM_MODEL_LOW = "gpt-4o-mini"
    AI_API_URL = "https://api.openai.com/v1"
    AI_API_KEY = os.getenv("OPENAI_API_KEY")

    # Tavily Web Search API Key
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
