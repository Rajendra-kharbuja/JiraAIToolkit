"""
Manages the loading and validation of application configuration.
"""

import os
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class AppConfig:
    """
    A single dataclass to hold all application configuration.
    """

    # --- Fields without default values ---
    jira_url: str
    jira_auth_method: str
    ai_provider: str
    ai_model: str

    # --- Fields with default values ---
    jira_user_email: str | None = None
    jira_api_token: str | None = None
    jira_username: str | None = None
    jira_password: str | None = None
    jira_pat: str | None = None
    ai_api_key: str | None = None
    ollama_base_url: str | None = None
    ai_timeout: int | None = None


def load_config() -> AppConfig:
    """
    Loads all required configuration from environment variables.
    """
    if not os.getenv("PYTEST_RUNNING"):
        load_dotenv(".env.dev")  # Prioritize .env.dev

    # --- Load and Validate Jira Configuration ---
    jira_url = os.getenv("JIRA_URL")
    jira_auth_method = os.getenv("JIRA_AUTH_METHOD", "cloud")  # Default to cloud

    # Load all possible auth credentials
    jira_user_email = os.getenv("JIRA_USER_EMAIL")
    jira_api_token = os.getenv("JIRA_API_TOKEN")
    jira_username = os.getenv("JIRA_USERNAME")
    jira_password = os.getenv("JIRA_PASSWORD")
    jira_pat = os.getenv("JIRA_PAT")

    if not jira_url:
        raise ValueError("Config Error: JIRA_URL is not set.")

    # Validate credentials based on auth method
    if jira_auth_method not in ["cloud", "server"]:
        raise ValueError("Config Error: JIRA_AUTH_METHOD must be 'cloud' or 'server'.")
    if jira_auth_method == "cloud" and not (jira_user_email and jira_api_token):
        raise ValueError(
            "Config Error: For 'cloud' auth, JIRA_USER_EMAIL and JIRA_API_TOKEN are required."
        )
    if jira_auth_method == "server" and not jira_pat:
        raise ValueError("Config Error: For 'server' auth, JIRA_PAT is required.")

    # --- Load and Validate AI Configuration ---
    ai_provider = os.getenv("AI_PROVIDER")
    ai_model = os.getenv("AI_MODEL")
    ai_api_key = os.getenv("AI_API_KEY")
    ollama_base_url = os.getenv("OLLAMA_BASE_URL")

    if not ai_provider:
        raise ValueError("Config Error: AI_PROVIDER is not set.")
    if not ai_model:
        raise ValueError("Config Error: AI_MODEL is not set.")
    if ai_provider.lower() == "openai" and not ai_api_key:
        raise ValueError("Config Error: AI_API_KEY is required for OpenAI.")
    if ai_provider.lower() == "ollama" and not ollama_base_url:
        raise ValueError("Config Error: OLLAMA_BASE_URL is required for Ollama.")

    # --- Load AI Timeout (Optional) ---
    ai_timeout_str = os.getenv("AI_TIMEOUT", "30")  # Default to 30 seconds
    try:
        ai_timeout = int(ai_timeout_str)
        if ai_timeout <= 0:
            raise ValueError("Config Error: AI_TIMEOUT must be a positive integer.")
    except ValueError as e:
        raise ValueError(f"Config Error: Invalid AI_TIMEOUT value. {e}") from e

    return AppConfig(
        jira_url=jira_url,
        jira_user_email=jira_user_email,
        jira_api_token=jira_api_token,
        jira_auth_method=jira_auth_method,
        jira_username=jira_username,
        jira_password=jira_password,
        jira_pat=jira_pat,
        ai_provider=ai_provider,
        ai_model=ai_model,
        ai_api_key=ai_api_key,
        ollama_base_url=ollama_base_url,
        ai_timeout=ai_timeout,
    )
