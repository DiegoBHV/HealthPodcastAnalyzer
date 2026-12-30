from pydantic import BaseModel

from ai.gemini_client import generate_json
from config import GEMINI_MODEL


class Claim(BaseModel):
    speaker: str
    timestamp: str
    claim: str
    requires_verification: bool


def main():
    text = (
        "[00:44] **SPEAKER_01:** La vitamina D es fundamental "
        "en la prevención de enfermedades."
    )

    print(f"Modelo: {GEMINI_MODEL}")

    result = generate_json(
        f"Extrae la afirmación principal de esta intervención:\n\n{text}",
        Claim,
    )

    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
