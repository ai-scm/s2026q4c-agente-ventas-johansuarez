import asyncio

from src.connectors.mcp_client import get_mcp_tools

async def main():
    tools = await get_mcp_tools()

    print("Available MCP tools:")

    for tool in tools:
        print(f"- {tool.name}")

    tools_by_name = {
        tool.name: tool for tool in tools
    }

    search_objects = tools_by_name["search_objects"]
    execute_sql = tools_by_name["execute_sql"]

    print("\nDatabase structure:")

    schema = await search_objects.ainvoke(
        {
            "object_type": "table",
            "pattern": "ventas",
            "detail_level": "full",
        }
    )

    print(schema)

    print("\nTotal sales records:")

    result = await execute_sql.ainvoke(
        {
            "sql": "SELECT COUNT(*) AS total FROM ventas"
        }
    )

    print(result)

if __name__ == "__main__":
    asyncio.run(main())