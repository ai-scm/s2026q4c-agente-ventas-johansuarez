import json

import pytest

from langchain_core.messages import ToolMessage

from src.tools.results import get_latest_sql_rows


def build_payload(rows):
    return {
        "success": True,
        "data": {
            "statements": [
                {
                    "rows": rows,
                    "count": len(rows),
                    "truncated": False,
                }
            ]
        },
    }


def build_message(payload, status="success"):
    return ToolMessage(
        name="execute_sql",
        tool_call_id="test-sql-call",
        content=json.dumps(payload),
        artifact={"structured_content": payload},
        status=status,
    )


@pytest.mark.parametrize(
    "representation",
    ["artifact", "text", "content_blocks"],
)
def test_extract_sql_results(representation):
    rows = [
        {"sede": "Bogotá", "ingresos": 30000000},
        {"sede": "Medellín", "ingresos": 25000000},
    ]

    payload = build_payload(rows)

    if representation == "artifact":
        message = build_message(payload)

    else:
        content = json.dumps(payload)

        if representation == "content_blocks":
            content = [
                {"type": "text", "text": content}
            ]

        message = ToolMessage(
            name="execute_sql",
            tool_call_id="test-sql-call",
            content=content,
        )

    assert get_latest_sql_rows([message]) == rows


def test_get_latest_sql_result():
    first_rows = [{"sede": "Bogotá", "ingresos": 100}]
    latest_rows = [{"sede": "Cali", "ingresos": 200}]

    messages = [
        build_message(build_payload(first_rows)),
        build_message(build_payload(latest_rows)),
    ]

    assert get_latest_sql_rows(messages) == latest_rows


@pytest.mark.parametrize(
    "scenario",
    [
        "tool_error",
        "unsuccessful",
        "truncated",
        "empty",
        "multiple_statements",
    ],
)
def test_invalid_sql_results(scenario):
    payload = build_payload([{"total": 100}])
    status = "success"

    statement = payload["data"]["statements"][0]

    if scenario == "tool_error":
        status = "error"

    elif scenario == "unsuccessful":
        payload["success"] = False

    elif scenario == "truncated":
        statement["truncated"] = True

    elif scenario == "empty":
        statement["rows"] = []

    elif scenario == "multiple_statements":
        payload["data"]["statements"].append(statement.copy())

    message = build_message(payload, status)

    with pytest.raises(ValueError):
        get_latest_sql_rows([message])


def test_no_sql_results():
    with pytest.raises(
        ValueError,
        match="No SQL query has been executed",
    ):
        get_latest_sql_rows([])