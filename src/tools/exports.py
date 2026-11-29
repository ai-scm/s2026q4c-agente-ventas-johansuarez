import pandas as pd

from langchain.tools import tool, ToolRuntime

from src.tools.paths import create_output_path
from src.tools.results import get_latest_sql_rows

def export_rows(rows, filename: str, extension: str):
    if not rows:
        raise ValueError("No rows available for export.")

    file_path = create_output_path(
        filename=filename,
        extension=extension,
        folder="files",
    )

    df = pd.DataFrame(rows, dtype=object)

    if extension == ".csv":
        df.to_csv(
            file_path,
            index=False,
            encoding="utf-8-sig",
        )

    elif extension == ".xlsx":
        df.to_excel(
            file_path,
            index=False,
            engine="openpyxl",
            sheet_name="Ventas",
        )

    else:
        raise ValueError("Unsupported file format.")

    return file_path

def export_sql_results(
    filename: str,
    extension: str,
    runtime: ToolRuntime,
):
    try:
        rows = get_latest_sql_rows(
            runtime.state["messages"]
        )

        file_path = export_rows(
            rows,
            filename,
            extension,
        )

    except (ValueError, OSError) as error:
        return (
            f"No se pudo exportar el archivo: {error}",
            None,
        )

    artifact = {
        "type": "file",
        "format": extension.lstrip("."),
        "filename": file_path.name,
        "path": str(file_path),
        "row_count": len(rows),
    }

    return (
        f"Archivo {file_path.name} generado correctamente "
        f"con {len(rows)} registros.",
        artifact,
    )

@tool(response_format="content_and_artifact")
def export_csv(filename: str, runtime: ToolRuntime):
    """Exporta los resultados originales de la última
    consulta SQL a un archivo CSV.

    Ejecuta primero la consulta SQL correspondiente si no
    existen resultados previos que coincidan con la solicitud.

    Args:
        filename: Nombre descriptivo del archivo.
    """
    return export_sql_results(
        filename,
        ".csv",
        runtime,
    )

@tool(response_format="content_and_artifact")
def export_excel(filename: str, runtime: ToolRuntime):
    """Exporta los resultados originales de la última
    consulta SQL a un archivo Excel XLSX.

    Ejecuta primero la consulta SQL correspondiente si no
    existen resultados previos que coincidan con la solicitud.

    Args:
        filename: Nombre descriptivo del archivo.
    """
    return export_sql_results(
        filename,
        ".xlsx",
        runtime,
    )