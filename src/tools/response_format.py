import re

from langchain_core.messages import ToolMessage


def has_rendered_table(messages) -> bool:
    """Comprueba si se ha generado una tabla en el turno actual."""

    return any(
        isinstance(message, ToolMessage)
        and message.name == "show_table"
        and message.status != "error"
        and isinstance(message.artifact, dict)
        and message.artifact.get("type") == "table"
        and bool(message.artifact.get("rows"))
        for message in messages
    )


def get_table_cells(line: str) -> list[str]:
    """Obtiene las celdas de una posible fila Markdown."""

    line = line.strip()

    if "|" not in line:
        return []

    return [
        cell.strip()
        for cell in line.strip("|").split("|")
    ]


def remove_markdown_tables(response: str) -> str:
    """Elimina tablas Markdown conservando el texto explicativo."""

    lines = response.splitlines()
    filtered_lines = []
    index = 0

    while index < len(lines):
        if index + 1 < len(lines):
            header = get_table_cells(lines[index])
            separator = get_table_cells(lines[index + 1])

            is_table = (
                len(header) >= 2
                and len(header) == len(separator)
                and all(
                    re.fullmatch(r":?-{3,}:?", cell)
                    for cell in separator
                )
            )

            if is_table:
                index += 2

                while (
                    index < len(lines)
                    and len(get_table_cells(lines[index])) == len(header)
                ):
                    index += 1

                continue

        filtered_lines.append(lines[index])
        index += 1

    return "\n".join(filtered_lines).strip()


def format_agent_response(response: str, messages) -> str:
    """Evita tablas Markdown cuando ya existe un artefacto tabular."""

    if has_rendered_table(messages):
        return remove_markdown_tables(response)

    return response