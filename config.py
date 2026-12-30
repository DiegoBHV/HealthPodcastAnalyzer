import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

# Carga el .env de la raíz del proyecto (utf-8-sig tolera el BOM del Bloc de notas).
load_dotenv(Path(__file__).resolve().parent / ".env", encoding="utf-8-sig")

# Se puede cambiar el modelo desde el .env sin tocar el código.
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")


def get_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "No se encontró GEMINI_API_KEY. Revisa que el archivo se llame "
            "exactamente .env (no .env.txt) y esté junto a config.py."
        )

    return genai.Client(api_key=api_key)
