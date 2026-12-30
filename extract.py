import sys

from ai.extractor import extract_podcast


def main():
    if len(sys.argv) < 2:
        print('Uso: python extract.py "inputs/archivo.md" [máx. fragmentos]')
        return

    limit = int(sys.argv[2]) if len(sys.argv) > 2 else None
    print(f"Resultado: {extract_podcast(sys.argv[1], limit)}")


if __name__ == "__main__":
    main()
