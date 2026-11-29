from src.agent.model import create_model

def main():
    model = create_model()

    messages = [
        (
            "system",
            "Eres un asistente especializado en análisis de ventas. "
            "Responde de manera breve y en español.",
        ),
        (
            "human",
            "Explica la diferencia entre unidades vendidas "
            "e ingresos por ventas.",
        ),
    ]

    response = model.invoke(messages)

    print("Amazon Bedrock connection successful.")

    print("\nModel response:")
    print(response.content)

    print("\nToken usage:")
    print(response.usage_metadata)

if __name__ == "__main__":
    main()