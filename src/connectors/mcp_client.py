import os

from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

def create_mcp_client():
    server_url = os.getenv("MCP_SERVER_URL")

    if not server_url:
        raise ValueError("MCP_SERVER_URL is not configured.")

    return MultiServerMCPClient(
        {
            "sales_database": {
                "transport": "streamable_http",
                "url": server_url,
            }
        }
    )

async def get_mcp_tools():
    client = create_mcp_client()

    return await client.get_tools()