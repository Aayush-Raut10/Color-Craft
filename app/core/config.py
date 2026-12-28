
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    PROJECT_NAME: str = "ColorCraft AI"

    # Local Ollama configuration
    OLLAMA_URL: str = os.getenv("OLLAMA_URL")
    OLLAMA_MODEL: str = os.getenv( "OLLAMA_MODEL")

    # Local ComfyUI configuration
    COMFYUI_URL: str = os.getenv("COMFYUI_URL")


settings = Settings()
