"""Extrae conocimiento de cada fragmento y lo guarda en JSON."""

import hashlib
import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

from ai.gemini_client import generate_json
from config import GEMINI_MODEL
from processing.chunker import create_chunks, format_segment
from processing.markdown_reader import read_transcript

ROOT = Path(__file__).resolve().parent.parent


class Recommendation(BaseModel):
    action: str
    goal: str | None
    how_to_apply: str | None
    precautions: str | None
    needs_medical_supervision: bool


class Substance(BaseModel):
    name: str
    dose_mentioned: str | None
    adverse_effects: str | None
    contraindications: str | None
    interactions: str | None


class Item(BaseModel):
    category: Literal[
        "fisiologia", "nutricion", "ejercicio", "suplementacion",
        "enfermedades_prevencion", "sueno_estres", "otro",
    ]
    topic: str
    speaker: str
    speaker_attribution: Literal["likely", "uncertain"]
    timestamp: str
    claim: str
    explanation: str | None
    data: list[str]
    recommendation: Recommendation | None
    substance: Substance | None
    requires_verification: bool
    transcription_note: str | None


class ChunkExtraction(BaseModel):
    items: list[Item]


def build_prompt(metadata: dict, chunk: dict, previous: dict | None) -> str:
    seen = {id(s) for s in previous["segments"]} if previous else set()

    lines = []
    for segment in chunk["segments"]:
        prefix = "CONTEXTO " if id(segment) in seen else ""
        lines.append(prefix + format_segment(segment))

    info = json.dumps(
        {k: metadata.get(k) for k in ("title", "guests", "speakers", "topics")},
        ensure_ascii=False,
        default=str,
    )

    return f"Datos del podcast: {info}\n\nFragmento:\n\n" + "\n\n".join(lines)


def extract_podcast(file_path: str, max_new_chunks: int | None = None) -> Path:
    """
    Procesa un podcast. Los fragmentos ya analizados no se vuelven a pedir.
    max_new_chunks limita las solicitudes nuevas (útil para probar).
    """

    transcript = read_transcript(file_path)
    metadata = transcript["metadata"]
    chunks = create_chunks(transcript["segments"])

    if not chunks:
        raise ValueError("No se detectaron intervenciones en el archivo.")

    instructions = (
        ROOT / "instructions" / "extraction_instructions.md"
    ).read_text(encoding="utf-8")

    podcast_id = str(metadata.get("id") or Path(file_path).stem)
    output_dir = ROOT / "outputs" / podcast_id
    chunk_dir = output_dir / "chunks"
    chunk_dir.mkdir(parents=True, exist_ok=True)

    speaker_names = metadata.get("speakers") or {}
    items = []
    done = 0
    new_requests = 0

    for index, chunk in enumerate(chunks):
        prompt = build_prompt(
            metadata, chunk, chunks[index - 1] if index else None
        )
        # Si cambian las instrucciones, el modelo o el texto, se repite.
        key = hashlib.sha256(
            (GEMINI_MODEL + instructions + prompt).encode("utf-8")
        ).hexdigest()

        cache = chunk_dir / f"chunk_{chunk['chunk_id']:03d}.json"
        saved = (
            json.loads(cache.read_text(encoding="utf-8"))
            if cache.exists() else None
        )

        if not saved or saved["key"] != key:
            if max_new_chunks is not None and new_requests >= max_new_chunks:
                continue

            print(f"Analizando fragmento {index + 1}/{len(chunks)}...")
            result = generate_json(prompt, ChunkExtraction, instructions)
            new_requests += 1

            valid_times = {s.timestamp_start for s in chunk["segments"]}
            extracted = []

            for item in result.items:
                data = item.model_dump()
                data["speaker_name"] = speaker_names.get(item.speaker)
                data["chunk_id"] = chunk["chunk_id"]
                # Detecta timestamps que el modelo haya alterado o inventado.
                data["timestamp_valid"] = item.timestamp in valid_times
                extracted.append(data)

            saved = {"key": key, "items": extracted}
            cache.write_text(
                json.dumps(saved, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

        items.extend(saved["items"])
        done += 1

    output = output_dir / "extraction.json"
    output.write_text(
        json.dumps(
            {
                "metadata": metadata,
                "chunks_total": len(chunks),
                "chunks_done": done,
                "items": items,
            },
            ensure_ascii=False,
            indent=2,
            default=str,
        ),
        encoding="utf-8",
    )

    print(f"Fragmentos listos: {done}/{len(chunks)}. Elementos: {len(items)}")
    return output
