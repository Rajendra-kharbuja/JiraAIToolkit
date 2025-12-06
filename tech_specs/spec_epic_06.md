# Technical Specification for Epic 06

## 1. Overview
This specification outlines the necessary refactoring to switch the application's authentication mechanism from Jira Cloud (email/API token) to Jira Server (username/password Basic Authentication). This change primarily impacts the application's configuration and the initialization of the Jira API client. The core logic for fetching schema and executing JQL queries will remain unchanged, as the `requests` library abstracts the authentication details.

## 2. Module Changes

### 2.1. `src/config.py`
- **`AppConfig` Dataclass:** The dataclass must be modified to remove `jira_user_email` and `jira_api_token` and replace them with `jira_username` and `jira_password`.
- **`load_config` Function:** This function must be updated to load `JIRA_USERNAME` and `JIRA_PASSWORD` from the `.env` file. It must raise a `ValueError` if either of these new variables is missing. The logic for loading the old variables must be removed.

### 2.2. `src/jira_client.py`
- **`JiraClient.__init__` Method:** The `auth` attribute initialization must be changed. It will no longer use the email and API token. Instead, it must create an `HTTPBasicAuth` object using the new `jira_username` and `jira_password` from the config object.
    - **REMOVE:** `self.auth = HTTPBasicAuth(config.jira_user_email, config.jira_api_token)`
    - **ADD:** `self.auth = HTTPBasicAuth(config.jira_username, config.jira_password)`

### 2.3. `tests/test_config.py`
- The tests must be updated to reflect the changes in `src/config.py`.
- Tests checking for missing variables should now target `JIRA_USERNAME` and `JIRA_PASSWORD`.
- The happy path test (`test_tc_e01_cfg_01_successful_load`) must be updated to set and assert the new username/password environment variables.

### 2.4. `tests/test_jira_client.py`
- **`mock_config` Fixture:** This fixture must be updated to provide an `AppConfig` object with `jira_username` and `jira_password`.
- **API Call Tests:** All tests that mock `requests.request` (e.g., `test_tc_e01_jql_01_execute_jql_happy_path`) must be updated. They should include an assertion to verify that the `auth` keyword argument passed to `requests.request` is an `HTTPBasicAuth` object containing the correct username and password from the mock config.

## 3. Function Signature Modifications

### 3.1. `src.config.AppConfig`
The `AppConfig` dataclass signature will be modified as follows:

```python
# In src/config.py

@dataclass
class AppConfig:
    """
    A single dataclass to hold all application configuration.
    """
    # Jira Config
    jira_base_url: str
    jira_username: str  # CHANGED
    jira_password: str  # CHANGED
    jira_project_key: str

    # AI Config
    ai_provider: str
    ai_model: str
    ai_api_key: str | None = None
```
No other function signatures in the application's core logic need to be modified.

## 4. Configuration Changes

### 4.1. `.env` File Format
The `.env` file must be updated to use the following format for Jira configuration. The `JIRA_USER_EMAIL` and `JIRA_API_TOKEN` variables are now deprecated and should be removed.

```dotenv
# .env

# Jira Server Configuration
JIRA_BASE_URL="https://your-jira-server.com"
JIRA_USERNAME="your_jira_username"
JIRA_PASSWORD="your_jira_password"
JIRA_PROJECT_KEY="PROJ"

# AI Configuration
AI_PROVIDER="openai"
AI_MODEL="gpt-4-turbo"
AI_API_KEY="sk-..."
```
