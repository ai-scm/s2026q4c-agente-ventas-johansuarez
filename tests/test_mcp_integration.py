import asyncio
import json
import os

import pytest

from src.connectors.mcp_client import (
    create_mcp_client,
    get_mcp_tools,
)


pytestmark = pytest.mark.skipif(
    os.getenv("RUN_MCP_INTEGRATION") != "1",
    reason="MCP integration tests are disabled.",
)


def extract_payload(result):
    if result.structuredContent is not None:
        return result.structuredContent

    for block in result.content:
        if block.type == "text":
            return json.loads(block.text)

    raise ValueError("No JSON content found.")


def test_mcp_tools_discovery():
    tools = asyncio.run(get_mcp_tools())

    tool_names = {tool.name for tool in tools}

    assert "execute_sql" in tool_names
    assert "search_objects" in tool_names


def test_mcp_execute_sql():
    async def run():
        client = create_mcp_client()

        async with client.session("sales_database") as session:
            result = await session.call_tool(
                "execute_sql",
                {
                    "sql": "SELECT COUNT(*) AS total FROM ventas"
                },
            )

            assert not result.isError

            payload = extract_payload(result)

            assert payload["success"] is True

            rows = payload["data"]["statements"][0]["rows"]

            assert rows[0]["total"] == 1000

    asyncio.run(run())


def test_mcp_readonly():
    async def run():
        client = create_mcp_client()

        async with client.session("sales_database") as session:
            result = await session.call_tool(
                "execute_sql",
                {
                    "sql": """
                        UPDATE ventas
                        SET cantidad = cantidad
                        WHERE 1 = 0
                    """
                },
            )

            if not result.isError:
                payload = extract_payload(result)
                assert payload["success"] is False

    asyncio.run(run())