from langchain_core.messages import ToolMessage

from src.tools.response_format import (
    format_agent_response,
    remove_markdown_tables,
)


MARKDOWN_RESPONSE = """
| Sede | Ingresos |
| --- | --- |
| Bogotá | 1000000 |
| Cali | 2000000 |

Cali es la sede con mayores ingresos.
""".strip()


def test_remove_markdown_table():
    response = remove_markdown_tables(MARKDOWN_RESPONSE)

    assert response == "Cali es la sede con mayores ingresos."


def test_response_without_rendered_table():
    response = format_agent_response(
        MARKDOWN_RESPONSE,
        [],
    )

    assert response == MARKDOWN_RESPONSE


def test_response_with_rendered_table():
    message = ToolMessage(
        content="Table generated successfully.",
        name="show_table",
        tool_call_id="table-1",
        artifact={
            "type": "table",
            "title": "Ingresos por sede",
            "rows": [
                {"sede": "Bogotá", "ingresos": 1000000},
                {"sede": "Cali", "ingresos": 2000000},
            ],
        },
    )

    response = format_agent_response(
        MARKDOWN_RESPONSE,
        [message],
    )

    assert response == "Cali es la sede con mayores ingresos."


def test_failed_table_preserves_response():
    message = ToolMessage(
        content="Could not generate table.",
        name="show_table",
        tool_call_id="table-2",
        status="error",
    )

    response = format_agent_response(
        MARKDOWN_RESPONSE,
        [message],
    )

    assert response == MARKDOWN_RESPONSE


def test_plain_text_is_preserved():
    response = "Los ingresos totales fueron 3000000 COP."

    assert remove_markdown_tables(response) == response