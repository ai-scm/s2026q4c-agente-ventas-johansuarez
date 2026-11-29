from math import isfinite
from typing import Literal

from langchain.tools import tool, ToolRuntime

from src.tools.paths import create_output_path
from src.tools.results import get_latest_sql_rows


ChartType = Literal["bar", "barh", "line", "pie"]


def create_chart(
    rows,
    chart_type: ChartType,
    x_column: str,
    y_column: str,
    title: str,
    filename: str,
):
    if not rows:
        raise ValueError("No data available for visualization.")

    if chart_type not in {"bar", "barh", "line", "pie"}:
        raise ValueError("Unsupported chart type.")

    if any(
        x_column not in row or y_column not in row
        for row in rows
    ):
        raise ValueError(
            "The requested columns do not exist."
        )

    if any(row[x_column] is None for row in rows):
        raise ValueError("Category labels cannot be empty.")

    labels = [str(row[x_column]) for row in rows]
    values = [row[y_column] for row in rows]

    if any(
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not isfinite(value)
        for value in values
    ):
        raise ValueError(
            "The selected Y column must contain numeric values."
        )

    if len(set(labels)) != len(labels):
        raise ValueError(
            "Category labels must be unique. "
            "Aggregate the data using SQL first."
        )

    if chart_type == "pie":
        if any(value < 0 for value in values):
            raise ValueError(
                "Pie charts cannot contain negative values."
            )

        if sum(values) <= 0:
            raise ValueError(
                "Pie charts require a positive total."
            )

    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.ticker import StrMethodFormatter

    figure = Figure(figsize=(10, 6))
    FigureCanvasAgg(figure)

    ax = figure.subplots()

    try:
        if chart_type == "bar":
            ax.bar(labels, values, color="steelblue")
            ax.set_xlabel(x_column)
            ax.set_ylabel(y_column)
            ax.tick_params(axis="x", labelrotation=30)
            ax.yaxis.set_major_formatter(
                StrMethodFormatter("{x:,.0f}")
            )
            ax.grid(axis="y", alpha=0.25)

        elif chart_type == "barh":
            ax.barh(labels, values, color="steelblue")
            ax.set_xlabel(y_column)
            ax.set_ylabel(x_column)
            ax.invert_yaxis()
            ax.xaxis.set_major_formatter(
                StrMethodFormatter("{x:,.0f}")
            )
            ax.grid(axis="x", alpha=0.25)

        elif chart_type == "line":
            ax.plot(
                labels,
                values,
                marker="o",
                color="steelblue",
                linewidth=2,
            )
            ax.set_xlabel(x_column)
            ax.set_ylabel(y_column)
            ax.tick_params(axis="x", labelrotation=30)
            ax.yaxis.set_major_formatter(
                StrMethodFormatter("{x:,.0f}")
            )
            ax.grid(alpha=0.25)

        elif chart_type == "pie":
            ax.pie(
                values,
                labels=labels,
                autopct="%1.1f%%",
                startangle=90,
            )
            ax.set_aspect("equal")

        ax.set_title(title, fontsize=14, pad=15)

        figure.tight_layout()

        file_path = create_output_path(
            filename=filename,
            extension=".png",
            folder="charts",
        )

        figure.savefig(
            file_path,
            dpi=150,
            bbox_inches="tight",
        )

        return file_path

    finally:
        figure.clear()


@tool(response_format="content_and_artifact")
def generate_chart(
    chart_type: ChartType,
    x_column: str,
    y_column: str,
    title: str,
    filename: str,
    runtime: ToolRuntime,
):
    """Genera un gráfico PNG utilizando los resultados
    originales de la última consulta SQL.

    Ejecuta primero la consulta SQL correspondiente si no
    existen resultados previos que coincidan con la solicitud.

    Args:
        chart_type: Tipo de gráfico: bar, barh, line o pie.
        x_column: Nombre exacto de la columna de categorías.
        y_column: Nombre exacto de la columna numérica.
        title: Título descriptivo del gráfico.
        filename: Nombre del archivo de salida.
    """
    try:
        rows = get_latest_sql_rows(
            runtime.state["messages"]
        )

        file_path = create_chart(
            rows=rows,
            chart_type=chart_type,
            x_column=x_column,
            y_column=y_column,
            title=title,
            filename=filename,
        )

    except (ValueError, OSError) as error:
        return (
            f"No se pudo generar el gráfico: {error}",
            None,
        )

    artifact = {
        "type": "chart",
        "chart_type": chart_type,
        "title": title,
        "filename": file_path.name,
        "path": str(file_path),
        "row_count": len(rows),
    }

    return (
        f"Gráfico {file_path.name} generado correctamente.",
        artifact,
    )