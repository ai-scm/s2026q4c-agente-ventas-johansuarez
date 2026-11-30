import asyncio

from langchain_core.messages import AIMessage, ToolMessage
from langgraph.errors import GraphRecursionError
from src.tools.tables import render_table
from src.agent.agent import (
    create_sales_agent,
    run_question,
    get_current_turn_messages,
)
from uuid import uuid4
from src.tools.response_format import format_agent_response


def show_tool_calls(messages):
    for message in messages:
        if isinstance(message, AIMessage):
            for tool_call in message.tool_calls:
                print(f"\n[Tool] {tool_call['name']}")
                print(f"[Arguments] {tool_call['args']}")


def extract_response(message):
    if isinstance(message.content, str):
        return message.content

    return "\n".join(
        block["text"]
        for block in message.content
        if isinstance(block, dict)
        and block.get("type") == "text"
    )

def show_artifacts(messages):
    for message in messages:
        if not isinstance(message, ToolMessage):
            continue

        artifact = message.artifact

        if not isinstance(artifact, dict):
            continue

        artifact_type = artifact.get("type")

        if artifact_type == "table":
            print()

            render_table(
                rows=artifact["rows"],
                title=artifact["title"],
            )

        elif artifact_type == "file":
            print("\nArchivo generado correctamente:")
            print(f"  Nombre: {artifact['filename']}")
            print(f"  Formato: {artifact['format'].upper()}")
            print(f"  Registros: {artifact['row_count']}")
            print(f"  Ubicación: {artifact['path']}")

        elif artifact_type == "chart":
            print("\nGráfico generado correctamente:")
            print(f"  Título: {artifact['title']}")
            print(f"  Tipo: {artifact['chart_type']}")
            print(f"  Nombre: {artifact['filename']}")
            print(f"  Registros: {artifact['row_count']}")
            print(f"  Ubicación: {artifact['path']}")

def show_diagnostics(messages):
    total_input = 0
    total_output = 0

    print("\n--- Diagnóstico del agente ---")

    for message in messages:
        if isinstance(message, AIMessage):
            metadata = message.response_metadata
            usage = message.usage_metadata or {}

            total_input += usage.get("input_tokens", 0)
            total_output += usage.get("output_tokens", 0)

            print("\n[LLM]")
            print(f"Stop reason: {metadata.get('stopReason')}")
            print(f"Tokens: {usage}")
            print(f"Metrics: {metadata.get('metrics')}")
            print(f"Tool calls: {len(message.tool_calls)}")

        elif isinstance(message, ToolMessage):
            print(f"\n[Tool Result] {message.name}")
            print(f"Status: {message.status}")
            print(f"Content: {str(message.content)[:1000]}")

    print("\n[Total usage]")
    print(f"Input tokens: {total_input}")
    print(f"Output tokens: {total_output}")
    print(f"Total tokens: {total_input + total_output}")

    print("-----------------------------")

async def main():
    print("=" * 50)
    print("         AGENTE DE ANÁLISIS DE VENTAS")
    print("=" * 50)

    try:
        agent = await create_sales_agent()

    except Exception as error:
        print(f"\nError al inicializar el agente: {error}")
        return

    thread_id = str(uuid4())

    print("\nAgente inicializado correctamente.")
    print("Memoria conversacional activada.")
    print("Escribe '/nuevo' para iniciar otra conversación.")
    print("Escribe 'salir' para finalizar la aplicación.")

    while True:
        try:
            question = input("\nUsuario: ").strip()

            if question.lower() == "salir":
                print("\nHasta pronto.")
                break

            if question.lower() == "/nuevo":
                thread_id = str(uuid4())

                print("\nNueva conversación iniciada.")
                continue

            if not question:
                continue

            result = await run_question(
                agent,
                question,
                thread_id,
            )

            current_messages = get_current_turn_messages(
                result["messages"]
            )

            show_tool_calls(current_messages)
            show_artifacts(current_messages)

            final_message = result["messages"][-1]

            response = extract_response(final_message)

            response = format_agent_response(
                response,
                current_messages,
            )

            if response:
                print(f"\nAgente: {response}")

        except GraphRecursionError:
            print("\nEl agente alcanzó el límite de ejecución.")

        except (KeyboardInterrupt, EOFError):
            print("\nAplicación finalizada.")
            break

        except Exception as error:
            print(f"\nError al procesar la pregunta: {error}")


if __name__ == "__main__":
    asyncio.run(main())