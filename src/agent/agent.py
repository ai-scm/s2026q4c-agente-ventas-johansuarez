from time import perf_counter

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver

from src.agent.model import create_model
from src.agent.prompts import SALES_AGENT_SYSTEM_PROMPT
from src.connectors.mcp_client import get_mcp_tools
from src.tools.tables import show_table
from src.tools.exports import export_csv, export_excel
from src.tools.charts import generate_chart


async def create_sales_agent():
    start = perf_counter()

    model = create_model()

    print(
        f"[Startup] Bedrock model: "
        f"{perf_counter() - start:.2f}s"
    )

    start = perf_counter()

    mcp_tools = await get_mcp_tools()

    print(
        f"[Startup] MCP discovery: "
        f"{perf_counter() - start:.2f}s"
    )

    if not mcp_tools:
        raise RuntimeError("No MCP tools available.")

    local_tools = [
        show_table,
        export_csv,
        export_excel,
        generate_chart,
    ]

    tools = [
        *mcp_tools,
        *local_tools,
    ]

    checkpointer = InMemorySaver()

    start = perf_counter()

    agent = create_agent(
        model=model,
        tools=tools,
        system_prompt=SALES_AGENT_SYSTEM_PROMPT,
        checkpointer=checkpointer,
    )

    print(
        f"[Startup] Agent creation: "
        f"{perf_counter() - start:.2f}s"
    )

    return agent


async def run_question(agent, question: str, thread_id: str):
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
            "configurable": {
                "thread_id": thread_id,
            },
            "recursion_limit": 20,
        },
    )

    return result


def get_current_turn_messages(messages):
    for index in range(len(messages) - 1, -1, -1):
        if isinstance(messages[index], HumanMessage):
            return messages[index:]

    return []