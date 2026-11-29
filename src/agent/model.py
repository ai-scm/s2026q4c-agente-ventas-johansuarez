import os

from dotenv import load_dotenv
from langchain_aws import ChatBedrockConverse

def create_model() -> ChatBedrockConverse:
    load_dotenv()

    required_variables = [
        "AWS_BEARER_TOKEN_BEDROCK",
        "AWS_DEFAULT_REGION",
        "BEDROCK_MODEL_ID",
    ]

    missing_variables = [
        variable
        for variable in required_variables
        if not os.getenv(variable)
    ]

    if missing_variables:
        raise ValueError(
            "Missing environment variables: "
            + ", ".join(missing_variables)
        )

    return ChatBedrockConverse(
        model_id=os.environ["BEDROCK_MODEL_ID"],
        region_name=os.environ["AWS_DEFAULT_REGION"],
        temperature=0.0,
        max_tokens=2048,
    )