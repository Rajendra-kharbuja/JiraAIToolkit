import pytest
from src.config import load_config, AppConfig

def test_tc_e01_cfg_01_successful_load(monkeypatch):
    """
    Tests TC-E01-CFG-01: Happy Path - Load valid configuration.
    """
    # Arrange: Set all required environment variables
    monkeypatch.setenv("JIRA_BASE_URL", "https://test.atlassian.net")
    monkeypatch.setenv("JIRA_USER_EMAIL", "test@example.com")
    monkeypatch.setenv("JIRA_API_TOKEN", "fake_token")
    monkeypatch.setenv("JIRA_PROJECT_KEY", "TEST")
    monkeypatch.setenv("AI_PROVIDER", "openai")
    monkeypatch.setenv("AI_MODEL", "gpt-4")
    monkeypatch.setenv("AI_API_KEY", "fake_ai_key")

    # Act
    config = load_config()

    # Assert
    assert isinstance(config, AppConfig)
    assert config.jira_base_url == "https://test.atlassian.net"
    assert config.jira_user_email == "test@example.com"
    assert config.jira_api_token == "fake_token"
    assert config.jira_project_key == "TEST"
    assert config.ai_provider == "openai"
    assert config.ai_model == "gpt-4"
    assert config.ai_api_key == "fake_ai_key"

def test_tc_e01_cfg_02_missing_required_variable(monkeypatch):
    """
    Tests TC-E01-CFG-02: Edge Case - Missing a required Jira variable.
    """
    # Arrange: Set all but one required environment variable
    monkeypatch.setenv("JIRA_BASE_URL", "https://test.atlassian.net")
    monkeypatch.setenv("JIRA_USER_EMAIL", "test@example.com")
    # JIRA_API_TOKEN is missing
    monkeypatch.setenv("JIRA_PROJECT_KEY", "TEST")
    monkeypatch.setenv("AI_PROVIDER", "openai")
    monkeypatch.setenv("AI_MODEL", "gpt-4")

    # Act & Assert
    with pytest.raises(ValueError) as excinfo:
        load_config()
    assert "JIRA_API_TOKEN is not set" in str(excinfo.value)

def test_tc_e02_cfg_01_missing_project_key_for_nlp(monkeypatch):
    """
    Tests TC-E02-CFG-01: Verification - JIRA_PROJECT_KEY is mandatory.
    """
    # Arrange: Set all but the project key
    monkeypatch.setenv("JIRA_BASE_URL", "https://test.atlassian.net")
    monkeypatch.setenv("JIRA_USER_EMAIL", "test@example.com")
    monkeypatch.setenv("JIRA_API_TOKEN", "fake_token")
    # JIRA_PROJECT_KEY is missing
    monkeypatch.setenv("AI_PROVIDER", "openai")
    monkeypatch.setenv("AI_MODEL", "gpt-4")

    # Act & Assert
    with pytest.raises(ValueError) as excinfo:
        load_config()
    assert "JIRA_PROJECT_KEY is not set" in str(excinfo.value)

def test_missing_ai_provider_raises_error(monkeypatch):
    """
    Tests that a missing AI_PROVIDER raises a ValueError.
    """
    # Arrange
    monkeypatch.setenv("JIRA_BASE_URL", "https://test.atlassian.net")
    monkeypatch.setenv("JIRA_USER_EMAIL", "test@example.com")
    monkeypatch.setenv("JIRA_API_TOKEN", "fake_token")
    monkeypatch.setenv("JIRA_PROJECT_KEY", "TEST")
    # AI_PROVIDER is missing
    monkeypatch.setenv("AI_MODEL", "gpt-4")

    # Act & Assert
    with pytest.raises(ValueError) as excinfo:
        load_config()
    assert "AI_PROVIDER is not set" in str(excinfo.value)

def test_missing_openai_api_key_raises_error(monkeypatch):
    """
    Tests that a missing AI_API_KEY for openai provider raises a ValueError.
    """
    # Arrange
    monkeypatch.setenv("JIRA_BASE_URL", "https://test.atlassian.net")
    monkeypatch.setenv("JIRA_USER_EMAIL", "test@example.com")
    monkeypatch.setenv("JIRA_API_TOKEN", "fake_token")
    monkeypatch.setenv("JIRA_PROJECT_KEY", "TEST")
    monkeypatch.setenv("AI_PROVIDER", "openai")
    monkeypatch.setenv("AI_MODEL", "gpt-4")
    # AI_API_KEY is missing

    # Act & Assert
    with pytest.raises(ValueError) as excinfo:
        load_config()
    assert "AI_API_KEY is required for OpenAI" in str(excinfo.value)
