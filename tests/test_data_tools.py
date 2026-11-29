import csv
import json

from pathlib import Path
from types import SimpleNamespace

import pytest

from langchain_core.messages import ToolMessage
from openpyxl import load_workbook

from src.tools import paths
from src.tools.tables import (
    show_table,
    render_table,
    format_value,
)
from src.tools.exports import export_csv, export_excel
from src.tools.charts import generate_chart, create_chart


@pytest.fixture
def sample_rows():
    return [
        {"sede": "Bogotá", "ingresos": 30000000},
        {"sede": "Medellín", "ingresos": 25000000},
        {"sede": "Cali", "ingresos": 20000000},
    ]


@pytest.fixture
def runtime(sample_rows):
    payload = {
        "success": True,
        "data": {
            "statements": [
                {
                    "rows": sample_rows,
                    "count": len(sample_rows),
                    "truncated": False,
                }
            ]
        },
    }

    message = ToolMessage(
        name="execute_sql",
        tool_call_id="test-sql-call",
        content=json.dumps(payload),
        artifact={"structured_content": payload},
    )

    return SimpleNamespace(
        state={"messages": [message]}
    )


@pytest.fixture(autouse=True)
def temporary_outputs(tmp_path, monkeypatch):
    monkeypatch.setattr(
        paths,
        "OUTPUT_DIR",
        tmp_path,
    )


# Output paths

def test_safe_output_path(tmp_path):
    first_path = paths.create_output_path(
        "../../Informe Bogotá.csv",
        ".csv",
        "files",
    )

    second_path = paths.create_output_path(
        "../../Informe Bogotá.csv",
        ".csv",
        "files",
    )

    assert first_path.parent == tmp_path / "files"
    assert first_path.suffix == ".csv"
    assert first_path.name.startswith("informe_bogota_")
    assert first_path != second_path


def test_invalid_output_format():
    with pytest.raises(ValueError):
        paths.create_output_path(
            "report",
            ".png",
            "files",
        )


# Tables

def test_show_table(runtime, sample_rows, capsys):
    content, artifact = show_table.func(
        title="Ingresos por sede",
        runtime=runtime,
    )

    assert artifact["type"] == "table"
    assert artifact["title"] == "Ingresos por sede"
    assert artifact["rows"] == sample_rows

    render_table(
        artifact["rows"],
        artifact["title"],
    )

    captured = capsys.readouterr()

    assert "Bogotá" in captured.out
    assert "30.000.000" in captured.out


def test_numeric_format():
    assert format_value(30000000) == "30.000.000"
    assert format_value(1250.50) == "1.250,50"
    assert format_value(None) == ""


# Exports

@pytest.mark.parametrize(
    "export_tool,extension",
    [
        (export_csv, ".csv"),
        (export_excel, ".xlsx"),
    ],
)
def test_export_files(
    runtime,
    sample_rows,
    tmp_path,
    export_tool,
    extension,
):
    content, artifact = export_tool.func(
        filename="ingresos_por_sede",
        runtime=runtime,
    )

    assert artifact["type"] == "file"
    assert artifact["row_count"] == len(sample_rows)

    file_path = Path(artifact["path"])

    assert file_path.exists()
    assert file_path.suffix == extension
    assert file_path.parent == tmp_path / "files"

    if extension == ".csv":
        with file_path.open(
            encoding="utf-8-sig",
            newline="",
        ) as file:
            rows = list(csv.DictReader(file))

        expected_rows = [
            {
                key: str(value)
                for key, value in row.items()
            }
            for row in sample_rows
        ]

        assert rows == expected_rows

    else:
        workbook = load_workbook(
            file_path,
            read_only=True,
        )

        try:
            sheet = workbook["Ventas"]

            rows = list(
                sheet.iter_rows(values_only=True)
            )

            assert rows[0] == ("sede", "ingresos")

            assert rows[1:] == [
                (row["sede"], row["ingresos"])
                for row in sample_rows
            ]

        finally:
            workbook.close()


# Charts

@pytest.mark.parametrize(
    "chart_type",
    ["bar", "barh", "line", "pie"],
)
def test_generate_chart(runtime, tmp_path, chart_type):
    content, artifact = generate_chart.func(
        chart_type=chart_type,
        x_column="sede",
        y_column="ingresos",
        title="Ingresos por sede",
        filename="ingresos",
        runtime=runtime,
    )

    assert artifact["type"] == "chart"
    assert artifact["chart_type"] == chart_type
    assert artifact["row_count"] == 3

    file_path = Path(artifact["path"])

    assert file_path.exists()
    assert file_path.suffix == ".png"
    assert file_path.parent == tmp_path / "charts"

    assert file_path.read_bytes()[:8] == (
        b"\x89PNG\r\n\x1a\n"
    )

    from matplotlib.image import imread

    image = imread(file_path)

    assert image.size > 0


@pytest.mark.parametrize(
    "rows,chart_type",
    [
        ([], "bar"),
        ([{"sede": "Bogotá"}], "bar"),
        (
            [{"sede": "Bogotá", "ingresos": "invalid"}],
            "bar",
        ),
        (
            [{"sede": "Bogotá", "ingresos": -100}],
            "pie",
        ),
    ],
)
def test_invalid_chart_data(rows, chart_type):
    with pytest.raises(ValueError):
        create_chart(
            rows=rows,
            chart_type=chart_type,
            x_column="sede",
            y_column="ingresos",
            title="Test chart",
            filename="test",
        )