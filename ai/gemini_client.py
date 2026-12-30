from pydantic import BaseModel

from config import GEMINI_MODEL, get_client


def _create(prompt: str, system_instruction: str | None, **extra) -> str:
    if system_instruction:
        extra["system_instruction"] = system_instruction

    client = get_client()

    interaction = client.interactions.create(
        model=GEMINI_MODEL,
        input=prompt,
        store=False,  # No guardar la conversación en el servidor.
        **extra,
    )

    if not interaction.output_text:
        raise RuntimeError(
            f"Gemini no devolvió texto. Estado: {interaction.status}"
        )

    return interaction.output_text


def generate_text(prompt: str, system_instruction: str | None = None) -> str:
    return _create(prompt, system_instruction)


def generate_json(
    prompt: str,
    schema: type[BaseModel],
    system_instruction: str | None = None,
) -> BaseModel:
    """Pide una respuesta en JSON y la valida con el modelo Pydantic."""

    output = _create(
        prompt,
        system_instruction,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": schema.model_json_schema(),
        },
    )

    return schema.model_validate_json(output)