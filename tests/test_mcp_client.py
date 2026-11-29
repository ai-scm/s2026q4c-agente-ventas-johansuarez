import asyncio
from unittest.mock import AsyncMock, Mock

import pytest

from src.connectors import mcp_client


def test_missing_server_url(monkeypatch):
    monkeypatch.delenv("MCP_SERVER_URL", raising=False)

    with pytest.raises(ValueError, match="MCP_SERVER_URL"):
        mcp_client.create_mcp_client()


def test_create_mcp_client(monkeypatch):
    url = "http://localhost:8080/mcp"

    monkeypatch.setenv("MCP_SERVER_URL", url)

    mock_constructor = Mock()

    monkeypatch.setattr(
        mcp_client,
        "MultiServerMCPClient",
        mock_constructor,
    )

    mcp_client.create_mcp_client()

    mock_constructor.assert_called_once_with(
        {
            "sales_database": {
                "transport": "streamable_http",
                "url": url,
            }
        }
    )


def test_get_mcp_tools(monkeypatch):
    expected_tools = [
        Mock(name="execute_sql"),
        Mock(name="search_objects"),
    ]

    mock_client = Mock()
    mock_client.get_tools = AsyncMock(
        return_value=expected_tools
    )

    monkeypatch.setattr(
        mcp_client,
        "create_mcp_client",
        lambda: mock_client,
    )

    tools = asyncio.run(mcp_client.get_mcp_tools())

    assert tools == expected_tools
    mock_client.get_tools.assert_awaited_once()