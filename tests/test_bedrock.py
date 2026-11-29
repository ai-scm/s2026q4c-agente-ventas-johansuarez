from unittest.mock import Mock

import pytest

from src.agent import model as bedrock_model


@pytest.fixture
def bedrock_environment(monkeypatch):
    monkeypatch.setattr(
        bedrock_model,
        "load_dotenv",
        Mock(),
    )

    monkeypatch.setenv(
        "AWS_BEARER_TOKEN_BEDROCK",
        "fake-test-token",
    )

    monkeypatch.setenv(
        "AWS_DEFAULT_REGION",
        "us-east-1",
    )

    monkeypatch.setenv(
        "BEDROCK_MODEL_ID",
        "test-model-id",
    )


def test_create_model(monkeypatch, bedrock_environment):
    mock_constructor = Mock()

    monkeypatch.setattr(
        bedrock_model,
        "ChatBedrockConverse",
        mock_constructor,
    )

    result = bedrock_model.create_model()

    mock_constructor.assert_called_once_with(
        model_id="test-model-id",
        region_name="us-east-1",
        temperature=0.0,
        max_tokens=2048,
    )

    assert result is mock_constructor.return_value


@pytest.mark.parametrize(
    "missing_variable",
    [
        "AWS_BEARER_TOKEN_BEDROCK",
        "AWS_DEFAULT_REGION",
        "BEDROCK_MODEL_ID",
    ],
)
def test_missing_environment_variable(
    monkeypatch,
    bedrock_environment,
    missing_variable,
):
    monkeypatch.delenv(missing_variable)

    mock_constructor = Mock()

    monkeypatch.setattr(
        bedrock_model,
        "ChatBedrockConverse",
        mock_constructor,
    )

    with pytest.raises(ValueError, match=missing_variable):
        bedrock_model.create_model()

    mock_constructor.assert_not_called()