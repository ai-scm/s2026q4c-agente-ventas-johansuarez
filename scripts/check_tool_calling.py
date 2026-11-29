from langchain_core.tools import tool
from langchain_core.messages import ToolMessage

from src.agent.model import create_model

@tool
def calculate_revenue(quantity: int, price: int) -> int:
    """Calcula los ingresos de una venta en pesos colombianos
    a partir de la cantidad vendida y el precio unitario.
    """
    return quantity * price

def main():
    model = create_model()

    model_with_tools = model.bind_tools(
        [calculate_revenue]
    )

    messages = [
        (
            "system",
            "Eres un asistente de ventas. Utiliza las herramientas "
            "disponibles para realizar cálculos de ingresos.",
        ),
        (
            "human",
            "Vendimos 5 monitores a 850000 pesos cada uno. "
            "¿Cuáles fueron los ingresos?",
        ),
    ]

    response = model_with_tools.invoke(messages)

    print("Requested tool calls:")
    print(response.tool_calls)

    if not response.tool_calls:
        raise RuntimeError(
            "The model did not request any tools."
        )

    messages.append(response)

    for tool_call in response.tool_calls:
        if tool_call["name"] != calculate_revenue.name:
            raise ValueError("Unknown tool requested.")

        result = calculate_revenue.invoke(
            tool_call["args"]
        )

        print("\nTool result:")
        print(result)

        messages.append(
            ToolMessage(
                content=str(result),
                tool_call_id=tool_call["id"],
            )
        )

    final_response = model_with_tools.invoke(messages)

    print("\nFinal model response:")
    print(final_response.content)

if __name__ == "__main__":
    main()