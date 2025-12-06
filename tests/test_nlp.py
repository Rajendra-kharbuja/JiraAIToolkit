import pytest
import json
from src.config import AppConfig
from src.nlp import get_ai_translation


@pytest.fixture
def mock_config():
    """Provides a mock AppConfig object for NLP tests."""
    return AppConfig(
        jira_url="https-jira.com",
        jira_auth_method="cloud",
        ai_provider="openai",
        ai_model="gpt-4-test",
        jira_user_email="test@example.com",
        jira_api_token="fake_token",
        ai_api_key="fake_ai_key",
        ai_timeout=30,
    )


@pytest.fixture
def mock_schema():
    """Provides a mock Jira schema."""
    return {
        "fields": {
            "Status": {
                "type": "status",
                "allowed_values": ["To Do", "In Progress", "Done"],
            },
            "Priority": {
                "type": "priority",
                "allowed_values": ["High", "Medium", "Low"],
            },
        }
    }


def test_tc_e02_nlp_01_successful_jql_translation(mocker, mock_config, mock_schema):
    """
    Tests TC-E02-NLP-01: Happy Path - Successful direct translation to JQL.
    """
    # Arrange
    conversation = [{"role": "user", "content": "show me open bugs"}]
    mock_response_data = {
        "type": "JQL",
        "data": "status = 'Open' AND issuetype = 'Bug'",
    }

    # Create a mock for the choice object
    mock_choice = mocker.Mock()
    mock_choice.message.content = json.dumps(mock_response_data)

    # Create a mock for the overall completion response
    mock_llm_response = mocker.Mock()
    mock_llm_response.choices = [mock_choice]

    mocker.patch("litellm.completion", return_value=mock_llm_response)
    mocker.patch(
        "builtins.open",
        mocker.mock_open(read_data="You are a JQL expert. Schema: {{JIRA_SCHEMA}}"),
    )

    # Act
    result = get_ai_translation(conversation, mock_schema, mock_config)

    # Assert
    assert result == mock_response_data


def test_tc_e02_nlp_02_clarification_request(mocker, mock_config, mock_schema):
    """
    Tests TC-E02-NLP-02: Happy Path - AI requests clarification.
    """
    # Arrange
    conversation = [{"role": "user", "content": "show me recent tickets"}]
    mock_response_data = {
        "type": "CLARIFICATION",
        "data": "What do you mean by 'recent'?",
    }

    mock_choice = mocker.Mock()
    mock_choice.message.content = json.dumps(mock_response_data)
    mock_llm_response = mocker.Mock()
    mock_llm_response.choices = [mock_choice]

    mocker.patch("litellm.completion", return_value=mock_llm_response)
    mocker.patch(
        "builtins.open",
        mocker.mock_open(read_data="You are a JQL expert. Schema: {{JIRA_SCHEMA}}"),
    )

    # Act
    result = get_ai_translation(conversation, mock_schema, mock_config)

    # Assert
    assert result == mock_response_data


def test_tc_e02_nlp_03_malformed_json_response(mocker, mock_config, mock_schema):
    """
    Tests TC-E02-NLP-03: Edge Case - Malformed JSON response from AI.
    """
    # Arrange
    conversation = [{"role": "user", "content": "show me open bugs"}]
    malformed_json = "This is not JSON"

    mock_choice = mocker.Mock()
    mock_choice.message.content = malformed_json
    mock_llm_response = mocker.Mock()
    mock_llm_response.choices = [mock_choice]

    mocker.patch("litellm.completion", return_value=mock_llm_response)
    mocker.patch(
        "builtins.open",
        mocker.mock_open(read_data="You are a JQL expert. Schema: {{JIRA_SCHEMA}}"),
    )

    # Act
    result = get_ai_translation(conversation, mock_schema, mock_config)

    # Assert
    assert result["type"] == "ERROR"
    assert "malformed JSON" in result["data"]


def test_nlp_api_call_failure(mocker, mock_config, mock_schema):
    """
    Tests that a failure during the litellm API call is handled gracefully.
    """
    # Arrange
    conversation = [{"role": "user", "content": "show me open bugs"}]
    mocker.patch("litellm.completion", side_effect=Exception("API connection timeout"))
    mocker.patch(
        "builtins.open",
        mocker.mock_open(read_data="You are a JQL expert. Schema: {{JIRA_SCHEMA}}"),
    )

    # Act
    result = get_ai_translation(conversation, mock_schema, mock_config)

    # Assert
    assert result["type"] == "ERROR"
    assert "An unexpected error occurred" in result["data"]
    assert "API connection timeout" in result["data"]
