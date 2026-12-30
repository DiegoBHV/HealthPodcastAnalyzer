
import re
from dataclasses import dataclass
from pathlib import Path

from processing.metadata_parser import parse_metadata


@dataclass
class TranscriptSegment:
    timestamp_start: str
    timestamp_end: str | None
    speaker_id: str
    text: str


def read_transcript(file_path: str) -> dict:
    """
    Lee un archivo Markdown y extrae:
    - Metadatos
    - Intervenciones
    - Identificadores de hablantes
    - Timestamps
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo: {file_path}"
        )

    content = path.read_text(encoding="utf-8")

    metadata = parse_metadata(content)

    # Eliminar la cabecera YAML para procesar la transcripción.
    if content.startswith("---"):
        parts = content.split("---", 2)
        transcript_text = parts[2] if len(parts) == 3 else content
    else:
        transcript_text = content

    pattern = re.compile(
        r"^\[(?P<start>\d{2}:\d{2}(?::\d{2})?)"
        r"(?:\s*-\s*(?P<end>\d{2}:\d{2}(?::\d{2})?))?"
        r"\]\s*\*\*(?P<speaker>[^*]+):\*\*\s*(?P<text>.*)$"
    )

    segments = []
    current_segment = None

    for line in transcript_text.splitlines():

        match = pattern.match(line.strip())

        if match:
            # Guardar la intervención anterior.
            if current_segment:
                segments.append(current_segment)

            current_segment = TranscriptSegment(
                timestamp_start=match.group("start"),
                timestamp_end=match.group("end"),
                speaker_id=match.group("speaker").strip(),
                text=match.group("text").strip()
            )

        elif current_segment and line.strip():
            # Incorporar líneas adicionales a la intervención actual.
            current_segment.text += " " + line.strip()

    if current_segment:
        segments.append(current_segment)

    return {
        "metadata": metadata,
        "segments": segments,
        "original_content": content
    }
