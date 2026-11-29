from langchain.tools import tool, ToolRuntime
from rich.console import Console
from rich.table import Table
from rich.text import Text

from src.tools.results import get_latest_sql_rows

@tool(response_format="content_and_artifact")
def show_table(title: str, runtime: ToolRuntime):
    """Presenta en una tabla los resultados originales de la
    última consulta SQL exitosa.

    Ejecuta primero la consulta SQL correspondiente si no
    existen resultados previos que coincidan con la solicitud.

    Args:
        title: Título descriptivo de la tabla.
    """
    try:
        rows = get_latest_sql_rows(
            runtime.state["messages"]
        )

    except ValueError as error:
        return f"No se pudo generar la tabla: {error}", None

    artifact = {
        "type": "table",
        "title": title,
        "rows": rows,
    }

    return (
        f"Tabla preparada correctamente con {len(rows)} registros.",
        artifact,
    )

def format_value(value):
    if value is None:
        return ""

    if isinstance(value, bool):
        return str(value)

    if isinstance(value, int):
        return f"{value:,}".replace(",", ".")

    if isinstance(value, float):
        return f"{value:,.2f}".translate(
            str.maketrans(",.", ".,")
        )

    return str(value)

def render_table(rows, title):
    console = Console()

    table = Table(
        title=Text(title),
        show_header=True,
        header_style="bold cyan",
    )

    columns = list(rows[0].keys())

    for column in columns:
        table.add_column(Text(str(column)))

    for row in rows:
        table.add_row(
            *[
                Text(format_value(row.get(column)))
                for column in columns
            ]
        )

    console.print(table)