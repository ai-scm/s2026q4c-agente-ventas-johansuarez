import asyncio
from unittest.mock import AsyncMock, Mock

import pytest

from src.tools.tables import show_table
from src.agent import agent as sales_agent
from src.agent.prompts import SALES_AGENT_SYSTEM_PROMPT
from src.tools.exports import export_csv, export_excel
from src.tools.charts import generate_chart
from unittest.mock import ANY
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.messages import HumanMessage, AIMessage

def test_create_sales_agent(monkeypatch):
    mock_model = Mock()

    mock_tools = [
        Mock(name="execute_sql"),
        Mock(name="search_objects"),
    ]

    mock_get_tools = AsyncMock(return_value=mock_tools)
    mock_create_agent = Mock()

    monkeypatch.setattr(
        sales_agent,
        "create_model",
        Mock(return_value=mock_model),
    )

    monkeypatch.setattr(
        sales_agent,
        "get_mcp_tools",
        mock_get_tools,
    )

    monkeypatch.setattr(
        sales_agent,
        "create_agent",
        mock_create_agent,
    )

    result = asyncio.run(sales_agent.create_sales_agent())

    mock_create_agent.assert_called_once_with(
        model=mock_model,
        tools=[
            *mock_tools,
            show_table,
            export_csv,
            export_excel,
            generate_chart,
        ],
        system_prompt=SALES_AGENT_SYSTEM_PROMPT,
        checkpointer=ANY,
    )

    assert isinstance(
        mock_create_agent.call_args.kwargs["checkpointer"],
        InMemorySaver,
    )

    mock_get_tools.assert_awaited_once()

    assert result is mock_create_agent.return_value


def test_create_agent_without_tools(monkeypatch):
    mock_create_agent = Mock()

    monkeypatch.setattr(
        sales_agent,
        "create_model",
        Mock(),
    )

    monkeypatch.setattr(
        sales_agent,
        "get_mcp_tools",
        AsyncMock(return_value=[]),
    )

    monkeypatch.setattr(
        sales_agent,
        "create_agent",
        mock_create_agent,
    )

    with pytest.raises(
        RuntimeError,
        match="No MCP tools available",
    ):
        asyncio.run(sales_agent.create_sales_agent())

    mock_create_agent.assert_not_called()


def test_run_question():
    question = "¿Cuántas ventas se registraron?"
    thread_id = "test-conversation"

    expected_result = {
        "messages": [
            HumanMessage(content=question),
            AIMessage(
                content="Se registraron 1000 ventas."
            ),
        ]
    }

    mock_agent = Mock()

    mock_agent.ainvoke = AsyncMock(
        return_value=expected_result
    )

    result = asyncio.run(
        sales_agent.run_question(
            mock_agent,
            question,
            thread_id,
        )
    )

    mock_agent.ainvoke.assert_awaited_once_with(
        {
            "messages": [
                {
                    "role": "user",
                    "content": question,
                }
            ]
        },
        config={
            "configurable": {
                "thread_id": thread_id,
            },
            "recursion_limit": 20,
        },
    )

    assert result == expected_result


@pytest.mark.parametrize(
    "question",
    ["", "   ", "\n"],
)
def test_empty_question(question):
    mock_agent = Mock()
    mock_agent.ainvoke = AsyncMock()

    with pytest.raises(
        ValueError,
        match="Question cannot be empty",
    ):
        asyncio.run(
            sales_agent.run_question(
                mock_agent,
                question,
                "test-conversation",
            )
        )

    mock_agent.ainvoke.assert_not_awaited()