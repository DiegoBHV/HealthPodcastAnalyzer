
import yaml


def parse_metadata(content: str) -> dict:
    """
    Extrae los metadatos YAML situados al inicio
    de un archivo Markdown.
    """

    if not content.startswith("---"):
        return {}

    parts = content.split("---", 2)

    if len(parts) < 3:
        return {}

    yaml_content = parts[1].strip()

    try:
        metadata = yaml.safe_load(yaml_content)

        if not isinstance(metadata, dict):
            return {}

        return metadata

    except yaml.YAMLError as error:
        raise ValueError(
            f"Error al interpretar los metadatos YAML: {error}"
        )
