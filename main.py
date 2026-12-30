
from processing.markdown_reader import read_transcript
from processing.chunker import create_chunks


def main():

    file_path = "inputs/PDC-SYL01 - 9 Hábitos para Mejorar tu Salud y Aumentar tu Felicidad (Doctor Hernández).md"

    print("\n========== LECTOR DE PODCASTS ==========\n")

    # 1. Leer el archivo.
    transcript = read_transcript(file_path)

    metadata = transcript["metadata"]
    segments = transcript["segments"]

    print("METADATOS:")
    for key, value in metadata.items():
        print(f"{key}: {value}")

    print("\nINTERVENCIONES DETECTADAS:")
    print(f"Total: {len(segments)}")

    # 2. Mostrar algunas intervenciones.
    print("\nPRIMERAS 3 INTERVENCIONES:\n")

    for segment in segments[:3]:
        print(
            f"[{segment.timestamp_start}] "
            f"{segment.speaker_id}: {segment.text}"
        )

    # 3. Crear fragmentos.
    chunks = create_chunks(
        segments,
        max_chars=12000,
        overlap_segments=2
    )

    print("\nFRAGMENTACIÓN:")
    print(f"Total de fragmentos: {len(chunks)}")

    for chunk in chunks:
        print(
            f"Chunk {chunk['chunk_id']}: "
            f"{len(chunk['segments'])} intervenciones, "
            f"{chunk['char_count']} caracteres"
        )

    # 4. Guardar los fragmentos para inspeccionarlos.
    with open(
        "outputs/chunks_preview.md",
        "w",
        encoding="utf-8"
    ) as file:

        for chunk in chunks:
            file.write(
                f"\n\n# CHUNK {chunk['chunk_id']}\n\n"
            )
            file.write(chunk["text"])
            file.write("\n")

    print("\nProceso completado.")
    print("Revisa outputs/chunks_preview.md")


if __name__ == "__main__":
    main()
