from langchain.agents import create_agent

from src.agent.model import create_model
from src.agent.prompts import SALES_AGENT_SYSTEM_PROMPT
from src.connectors.mcp_client import get_mcp_tools
from src.tools.tables import show_table

async def create_sales_agent():
    model = create_model()
    mcp_tools = await get_mcp_tools()

    if not mcp_tools:
        raise RuntimeError("No MCP tools available.")

    local_tools = [
        show_table,
    ]

    tools = [
        *mcp_tools,
        *local_tools,
    ]

    agent = create_agent(
        model=model,
        tools=tools,
        system_prompt=SALES_AGENT_SYSTEM_PROMPT,
    )

    return agent

async def run_question(agent, question: str):
    if not question.strip():
        raise ValueError("Question cannot be empty.")

    result = await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": question,
                }
            ]
        },
        config={
            "recursion_limit": 20,
        },
    )

    return result