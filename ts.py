
import re
from pathlib import Path


# ==========================================
# CONFIGURACIÓN
# ==========================================

CARPETA_ORIGEN = Path("transcripciones")
CARPETA_DESTINO = Path("inputs")


# ==========================================
# FUNCIONES
# ==========================================

def obtener_id(contenido):
    """Extrae el ID de los metadatos YAML."""

    match = re.search(
        r'^id:\s*["\']?([A-Za-z0-9_-]+)["\']?\s*$',
        contenido,
        re.MULTILINE
    )

    if match:
        return match.group(1)

    return None


def timestamp_a_segundos(timestamp):
    """Convierte MM:SS o HH:MM:SS a segundos."""

    partes = list(map(int, timestamp.split(":")))

    if len(partes) == 2:
        minutos, segundos = partes
        return minutos * 60 + segundos

    elif len(partes) == 3:
        horas, minutos, segundos = partes
        return horas * 3600 + minutos * 60 + segundos

    raise ValueError(f"Timestamp inválido: {timestamp}")


def segundos_a_timestamp(segundos, formato):
    """Convierte segundos al formato original."""

    segundos = max(0, segundos)

    if formato == 2:
        minutos, segundos = divmod(segundos, 60)
        return f"{minutos:02d}:{segundos:02d}"

    elif formato == 3:
        horas, resto = divmod(segundos, 3600)
        minutos, segundos = divmod(resto, 60)
        return f"{horas:02d}:{minutos:02d}:{segundos:02d}"


def obtener_duration(contenido):
    """Extrae duration de los metadatos YAML."""

    match = re.search(
        r'^duration:\s*["\']?(\d{2}:\d{2}(?::\d{2})?)["\']?\s*$',
        contenido,
        re.MULTILINE
    )

    if match:
        return match.group(1)

    return None


def procesar_transcripcion(contenido):
    """
    Agrega timestamps finales a cada intervención.
    """

    duration = obtener_duration(contenido)

    # Busca timestamps al inicio de las líneas de transcripción.
    patron = re.compile(
        r'^(\[(\d{2}:\d{2}(?::\d{2})?)\])(?=\s+\*\*SPEAKER_)',
        re.MULTILINE
    )

    coincidencias = list(patron.finditer(contenido))

    if not coincidencias:
        return contenido

    nuevos_timestamps = []

    for i, match in enumerate(coincidencias):

        inicio = match.group(2)
        inicio_segundos = timestamp_a_segundos(inicio)

        formato = len(inicio.split(":"))

        # Si existe un siguiente timestamp:
        if i + 1 < len(coincidencias):

            siguiente = coincidencias[i + 1].group(2)
            siguiente_segundos = timestamp_a_segundos(siguiente)

            final_segundos = siguiente_segundos - 1

        # Último timestamp: utilizar duration.
        elif duration:

            final_segundos = timestamp_a_segundos(duration)

        else:
            # Si no existe duration, dejarlo sin modificar.
            nuevos_timestamps.append(match.group(0))
            continue

        final = segundos_a_timestamp(final_segundos, formato)

        # Construir el nuevo timestamp.
        nuevo = f"[{inicio} - {final}]"

        nuevos_timestamps.append(nuevo)

    # Reemplazar los timestamps de atrás hacia adelante
    # para no alterar las posiciones originales.
    for match, nuevo in reversed(
        list(zip(coincidencias, nuevos_timestamps))
    ):

        contenido = (
            contenido[:match.start()]
            + nuevo
            + contenido[match.end():]
        )

    return contenido


# ==========================================
# PROCESAMIENTO DE ARCHIVOS
# ==========================================

def procesar_carpeta():

    CARPETA_DESTINO.mkdir(parents=True, exist_ok=True)

    archivos = list(CARPETA_ORIGEN.glob("*.md"))

    if not archivos:
        print("No se encontraron archivos .md.")
        return

    procesados = 0

    for archivo in archivos:

        try:
            contenido = archivo.read_text(encoding="utf-8")

            contenido_modificado = procesar_transcripcion(
                contenido
            )

            # Obtener ID de los metadatos
            identificador = obtener_id(contenido)

            if not identificador:
                print(f"[ERROR] No se encontró ID en: {archivo.name}")
                continue

            # Crear nombre utilizando únicamente el ID
            nombre_archivo = f"{identificador}.md"

            ruta_destino = CARPETA_DESTINO / nombre_archivo

            ruta_destino.write_text(
                contenido_modificado,
                encoding="utf-8"
            )

            procesados += 1

            print(f"[OK] {archivo.name}")

        except Exception as e:

            print(f"[ERROR] {archivo.name}: {e}")

    print("\n================================")
    print(f"Archivos procesados: {procesados}")
    print(f"Carpeta destino: {CARPETA_DESTINO}")
    print("================================")


if __name__ == "__main__":
    procesar_carpeta()
