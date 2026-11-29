import asyncio

from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage,
)

from langgraph.graph import (
    StateGraph,
    MessagesState,
    START,
    END,
)

from langgraph.checkpoint.memory import InMemorySaver

from src.agent.agent import (
    run_question,
    get_current_turn_messages,
)


def build_test_agent():
    def respond(state):
        return {
            "messages": [
                AIMessage(content="Test response")
            ]
        }

    builder = StateGraph(MessagesState)

    builder.add_node("respond", respond)
    builder.add_edge(START, "respond")
    builder.add_edge("respond", END)

    return builder.compile(
        checkpointer=InMemorySaver()
    )


def test_conversation_memory():
    async def run():
        agent = build_test_agent()

        await run_question(
            agent,
            "Ventas de Bogotá",
            "conversation-1",
        )

        result = await run_question(
            agent,
            "Genera un gráfico",
            "conversation-1",
        )

        messages = result["messages"]

        human_messages = [
            message.content
            for message in messages
            if isinstance(message, HumanMessage)
        ]

        assert human_messages == [
            "Ventas de Bogotá",
            "Genera un gráfico",
        ]

    asyncio.run(run())


def test_conversation_isolation():
    async def run():
        agent = build_test_agent()

        await run_question(
            agent,
            "Ventas de Bogotá",
            "conversation-1",
        )

        result = await run_question(
            agent,
            "Ventas de Cali",
            "conversation-2",
        )

        human_messages = [
            message.content
            for message in result["messages"]
            if isinstance(message, HumanMessage)
        ]

        assert human_messages == [
            "Ventas de Cali",
        ]

    asyncio.run(run())


def test_current_turn_messages():
    previous_question = HumanMessage(
        content="Ventas por sede"
    )

    previous_result = ToolMessage(
        content="Previous SQL result",
        name="execute_sql",
        tool_call_id="previous-call",
    )

    previous_response = AIMessage(
        content="Previous response"
    )

    current_question = HumanMessage(
        content="Genera un gráfico"
    )

    current_response = AIMessage(
        content="Current response"
    )

    messages = [
        previous_question,
        previous_result,
        previous_response,
        current_question,
        current_response,
    ]

    assert get_current_turn_messages(messages) == [
        current_question,
        current_response,
    ]


def test_empty_current_turn():
    assert get_current_turn_messages([]) == []