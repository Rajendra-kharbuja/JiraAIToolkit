"""
Unit tests for the config.py module.
"""

import pytest
from src.config import load_config, AppConfig


def test_load_config_cloud_auth_success(mocker):
    """
    Tests that load_config correctly populates AppConfig for cloud auth
    when all required environment variables are set.
    """
    mocker.patch(
        "os.getenv",
        side_effect=lambda key, default=None: {
            "JIRA_URL": "https://test.atlassian.net",
            "JIRA_USER_EMAIL": "test@example.com",
            "JIRA_API_TOKEN": "test_token",
            "JIRA_AUTH_METHOD": "cloud",
            "AI_PROVIDER": "openai",
            "AI_MODEL": "gpt-4",
            "AI_API_KEY": "test_api_key",
        }.get(key, default),
    )

    config = load_config()

    assert isinstance(config, AppConfig)
    assert config.jira_auth_method == "cloud"
    assert config.jira_user_email == "test@example.com"
    assert config.jira_api_token == "test_token"


def test_load_config_server_auth_success(mocker):
    """
    Tests that load_config correctly populates AppConfig for server auth.
    """
    mocker.patch(
        "os.getenv",
        side_effect=lambda key, default=None: {
            "JIRA_URL": "https://jira.example.com",
            "JIRA_AUTH_METHOD": "server",
            "JIRA_PAT": "test_pat",
            "AI_PROVIDER": "openai",
            "AI_MODEL": "gpt-4",
            "AI_API_KEY": "test_api_key",  # Added to satisfy validation
        }.get(key, default),
    )

    config = load_config()

    assert isinstance(config, AppConfig)
    assert config.jira_auth_method == "server"
    assert config.jira_pat == "test_pat"


def test_load_config_invalid_auth_method_raises_error(mocker):
    """
    Tests that load_config raises ValueError for an invalid auth method.
    """
    mocker.patch(
        "os.getenv",
        side_effect=lambda key, default=None: {
            "JIRA_URL": "https://test.atlassian.net",
            "JIRA_AUTH_METHOD": "invalid_method",
            "AI_PROVIDER": "openai",
            "AI_MODEL": "gpt-4",
            "AI_API_KEY": "test_api_key",
        }.get(key, default),
    )

    with pytest.raises(
        ValueError, match="JIRA_AUTH_METHOD must be 'cloud' or 'server'"
    ):
        load_config()


def test_load_config_missing_cloud_credentials_raises_error(mocker):
    """
    Tests that load_config raises ValueError for missing cloud credentials.
    """
    mocker.patch(
        "os.getenv",
        side_effect=lambda key, default=None: {
            "JIRA_URL": "https://test.atlassian.net",
            "JIRA_AUTH_METHOD": "cloud",
            "JIRA_USER_EMAIL": "test@example.com",
            "AI_PROVIDER": "openai",
            "AI_MODEL": "gpt-4",
            "AI_API_KEY": "test_api_key",
            # JIRA_API_TOKEN is missing
        }.get(key, default),
    )

    with pytest.raises(
        ValueError,
        match="For 'cloud' auth, JIRA_USER_EMAIL and JIRA_API_TOKEN are required.",
    ):
        load_config()


def test_load_config_missing_server_credentials_raises_error(mocker):
    """
    Tests that load_config raises ValueError for missing server credentials.
    """
    mocker.patch(
        "os.getenv",
        side_effect=lambda key, default=None: {
            "JIRA_URL": "https://test.atlassian.net",
            "JIRA_AUTH_METHOD": "server",
            "AI_PROVIDER": "openai",
            "AI_MODEL": "gpt-4",
            "AI_API_KEY": "test_api_key",
            # JIRA_PAT is missing
        }.get(key, default),
    )

    with pytest.raises(ValueError, match="For 'server' auth, JIRA_PAT is required."):
        load_config()


def test_load_config_ai_timeout(mocker):
    """
    Tests that AI_TIMEOUT is loaded correctly and defaults properly.
    """
    # Test case 1: AI_TIMEOUT is set to a valid integer
    mocker.patch(
        "os.getenv",
        side_effect=lambda key, default=None: {
            "JIRA_URL": "https://test.atlassian.net",
            "JIRA_AUTH_METHOD": "cloud",
            "JIRA_USER_EMAIL": "test@example.com",
            "JIRA_API_TOKEN": "test_token",
            "AI_PROVIDER": "ollama",
            "AI_MODEL": "llama2",
            "OLLAMA_BASE_URL": "http://localhost:11434",
            "AI_TIMEOUT": "60",
        }.get(key, default),
    )
    config = load_config()
    assert config.ai_timeout == 60

    # Test case 2: AI_TIMEOUT is not set, should default to 30
    mocker.patch(
        "os.getenv",
        side_effect=lambda key, default=None: {
            "JIRA_URL": "https://test.atlassian.net",
            "JIRA_AUTH_METHOD": "cloud",
            "JIRA_USER_EMAIL": "test@example.com",
            "JIRA_API_TOKEN": "test_token",
            "AI_PROVIDER": "ollama",
            "AI_MODEL": "llama2",
            "OLLAMA_BASE_URL": "http://localhost:11434",
        }.get(key, default),
    )
    config = load_config()
    assert config.ai_timeout == 30

    # Test case 3: AI_TIMEOUT is set to an invalid value (negative)
    mocker.patch(
        "os.getenv",
        side_effect=lambda key, default=None: {
            "JIRA_URL": "https://test.atlassian.net",
            "JIRA_AUTH_METHOD": "cloud",
            "JIRA_USER_EMAIL": "test@example.com",
            "JIRA_API_TOKEN": "test_token",
            "AI_PROVIDER": "ollama",
            "AI_MODEL": "llama2",
            "OLLAMA_BASE_URL": "http://localhost:11434",
            "AI_TIMEOUT": "-10",
        }.get(key, default),
    )
    with pytest.raises(ValueError, match="AI_TIMEOUT must be a positive integer."):
        load_config()

    # Test case 4: AI_TIMEOUT is set to a non-integer value
    mocker.patch(
        "os.getenv",
        side_effect=lambda key, default=None: {
            "JIRA_URL": "https://test.atlassian.net",
            "JIRA_AUTH_METHOD": "cloud",
            "JIRA_USER_EMAIL": "test@example.com",
            "JIRA_API_TOKEN": "test_token",
            "AI_PROVIDER": "ollama",
            "AI_MODEL": "llama2",
            "OLLAMA_BASE_URL": "http://localhost:11434",
            "AI_TIMEOUT": "abc",
        }.get(key, default),
    )
    with pytest.raises(ValueError, match="Invalid AI_TIMEOUT value."):
        load_config()
