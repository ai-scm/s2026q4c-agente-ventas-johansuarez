import asyncio

from langchain_core.messages import AIMessage
from langgraph.errors import GraphRecursionError

from src.agent.agent import create_sales_agent, run_question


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


async def main():
    print("=" * 50)
    print("         AGENTE DE ANÁLISIS DE VENTAS")
    print("=" * 50)

    try:
        agent = await create_sales_agent()
    except Exception as error:
        print(f"\nError al inicializar el agente: {error}")
        return

    print("\nAgente inicializado correctamente.")
    print("Escribe 'salir' para finalizar la aplicación.")

    while True:
        try:
            question = input("\nUsuario: ").strip()

            if question.lower() == "salir":
                print("\nHasta pronto.")
                break

            if not question:
                continue

            result = await run_question(agent, question)

            show_tool_calls(result["messages"])

            final_message = result["messages"][-1]
            response = extract_response(final_message)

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