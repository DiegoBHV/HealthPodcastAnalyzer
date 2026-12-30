
def format_segment(segment) -> str:
    """Convierte una intervención en texto Markdown."""

    if segment.timestamp_end:
        timestamp = (
            f"[{segment.timestamp_start} - "
            f"{segment.timestamp_end}]"
        )
    else:
        timestamp = f"[{segment.timestamp_start}]"

    return (
        f"{timestamp} **{segment.speaker_id}:** "
        f"{segment.text}"
    )



def format_segment(segment) -> str:
    """Convierte una intervención en texto Markdown."""

    if segment.timestamp_end:
        timestamp = (
            f"[{segment.timestamp_start} - "
            f"{segment.timestamp_end}]"
        )
    else:
        timestamp = f"[{segment.timestamp_start}]"

    return (
        f"{timestamp} **{segment.speaker_id}:** "
        f"{segment.text}"
    )


def create_chunks(
    segments: list,
    max_chars: int = 12000,
    overlap_segments: int = 2
) -> list:
    """
    Divide las intervenciones en fragmentos.

    - No divide intervenciones.
    - Conserva el orden original.
    - Añade solapamiento contextual.
    - Respeta max_chars siempre que sea posible.

    Una intervención individual que supere el límite
    se conserva completa.
    """

    if max_chars <= 0:
        raise ValueError("max_chars debe ser mayor que cero.")

    if overlap_segments < 0:
        raise ValueError("overlap_segments no puede ser negativo.")

    formatted_segments = [
        format_segment(segment)
        for segment in segments
    ]

    chunks = []
    start = 0
    total = len(segments)

    while start < total:

        end = start
        current_length = 0

        # Construir un fragmento hasta alcanzar el límite.
        while end < total:

            segment_length = len(formatted_segments[end])

            separator_length = 2 if end > start else 0

            additional_length = (
                segment_length + separator_length
            )

            if (
                end > start
                and current_length + additional_length > max_chars
            ):
                break

            current_length += additional_length
            end += 1

        chunk_segments = segments[start:end]

        chunks.append({
            "chunk_id": len(chunks) + 1,
            "segments": chunk_segments,
            "text": "\n\n".join(
                formatted_segments[start:end]
            ),
            "char_count": len(
                "\n\n".join(formatted_segments[start:end])
            )
        })

        if end >= total:
            break

        # Avanzar manteniendo el solapamiento solicitado.
        next_start = max(
            start + 1,
            end - overlap_segments
        )

        start = next_start

    return chunks
