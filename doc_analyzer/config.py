import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Groq API Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# Default Model Selection
DEFAULT_MODEL = "llama-3.3-70b-versatile"

# List of supported Groq models for document analysis
SUPPORTED_MODELS = {
    "llama-3.3-70b-versatile": "Llama 3.3 70B (Versatile, high quality)",
    "llama-3.1-8b-instant": "Llama 3.1 8B (Fast, lightweight)",
    "mixtral-8x7b-32768": "Mixtral 8x7B (Great for code & tables)",
    "gemma2-9b-it": "Gemma 2 9B (Google, efficient instruction-following)"
}

def get_api_key() -> str:
    """Retrieve the API key from environment, checking for loaded .env configuration."""
    return os.getenv("GROQ_API_KEY", "")

def set_api_key(api_key: str):
    """Dynamically set the API key in the environment session."""
    os.environ["GROQ_API_KEY"] = api_key
