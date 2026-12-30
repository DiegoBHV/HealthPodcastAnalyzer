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
    overlap_segments: int = 2,
    overlap_max_chars: int = 2000
) -> list:
    """
    Divide las intervenciones en fragmentos.

    - No divide intervenciones y conserva el orden.
    - Solapa hasta overlap_segments intervenciones, siempre que
      no sumen más de overlap_max_chars.
    - Cada fragmento aporta al menos una intervención nueva.

    Una intervención individual que supere max_chars se conserva completa.
    """

    if max_chars <= 0:
        raise ValueError("max_chars debe ser mayor que cero.")

    if overlap_segments < 0 or overlap_max_chars < 0:
        raise ValueError("El solapamiento no puede ser negativo.")

    formatted = [format_segment(segment) for segment in segments]
    total = len(segments)
    chunks = []
    start = 0

    while start < total:

        end = start + 1
        length = len(formatted[start])

        while end < total and length + 2 + len(formatted[end]) <= max_chars:
            length += 2 + len(formatted[end])
            end += 1

        text = "\n\n".join(formatted[start:end])

        chunks.append({
            "chunk_id": len(chunks) + 1,
            "segments": segments[start:end],
            "text": text,
            "char_count": len(text)
        })

        if end >= total:
            break

        # Retroceder desde el final para crear el solapamiento.
        next_start = end
        overlap_length = 0

        while end - next_start < overlap_segments and next_start - 1 > start:
            added = len(formatted[next_start - 1]) + 2

            if (
                overlap_length + added > overlap_max_chars
                or overlap_length + added + len(formatted[end]) > max_chars
            ):
                break

            overlap_length += added
            next_start -= 1

        start = next_start

    return chunks
