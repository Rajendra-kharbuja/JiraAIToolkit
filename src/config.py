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
    # Jira Config
    jira_base_url: str
    jira_user_email: str
    jira_api_token: str
    jira_project_key: str # Mandatory for schema context

    # AI Config
    ai_provider: str
    ai_model: str
    ai_api_key: str | None = None

def load_config() -> AppConfig:
    """
    Loads all required configuration from environment variables.
    """
    load_dotenv()

    # --- Load and Validate Jira Configuration ---
    jira_base_url = os.getenv("JIRA_BASE_URL")
    jira_user_email = os.getenv("JIRA_USER_EMAIL")
    jira_api_token = os.getenv("JIRA_API_TOKEN")
    jira_project_key = os.getenv("JIRA_PROJECT_KEY") # Added

    if not jira_base_url:
        raise ValueError("Config Error: JIRA_BASE_URL is not set.")
    if not jira_user_email:
        raise ValueError("Config Error: JIRA_USER_EMAIL is not set.")
    if not jira_api_token:
        raise ValueError("Config Error: JIRA_API_TOKEN is not set.")
    if not jira_project_key:
        raise ValueError("Config Error: JIRA_PROJECT_KEY is not set.") # Added validation

    # --- Load and Validate AI Configuration ---
    ai_provider = os.getenv("AI_PROVIDER")
    ai_model = os.getenv("AI_MODEL")
    ai_api_key = os.getenv("AI_API_KEY")

    if not ai_provider:
        raise ValueError("Config Error: AI_PROVIDER is not set.")
    if not ai_model:
        raise ValueError("Config Error: AI_MODEL is not set.")
    if ai_provider.lower() == "openai" and not ai_api_key:
        raise ValueError("Config Error: AI_API_KEY is required for OpenAI.")

    return AppConfig(
        jira_base_url=jira_base_url,
        jira_user_email=jira_user_email,
        jira_api_token=jira_api_token,
        jira_project_key=jira_project_key, # Added
        ai_provider=ai_provider,
        ai_model=ai_model,
        ai_api_key=ai_api_key,
    )
