# Technical Specification: Epic 1 - Core Connectivity & JQL Power-User Gateway

This document provides the detailed technical specifications for the `Jira_Coder` and `Jira_UX_Writer` to implement the first epic of the `Jira_AI_Toolkit`.

## 1. Module Definitions

The following files are required for this epic. All files are located within the `src/` directory.

-   **`main.py`**: Orchestrates the application flow for the "JQL First" entry point.
-   **`config.py`**: Manages loading and validation of Jira connection credentials from the `.env` file.
-   **`ui.py`**: Handles all user interaction, including displaying menus, getting user input, and presenting results.
-   **`jira_client.py`**: Contains the logic for connecting to Jira and executing JQL queries via the REST API.

## 2. Function & Class Signatures

### `config.py`

```python
from dataclasses import dataclass
import os

@dataclass
class JiraConfig:
    """Data class to hold Jira configuration."""
    base_url: str
    user_email: str
    api_token: str

def load_config() -> JiraConfig:
    """
    Loads Jira configuration from environment variables.

    This function reads the .env file, validates that the required
    Jira variables are set, and returns them in a structured format.

    Returns:
        JiraConfig: A dataclass object containing the Jira configuration.

    Raises:
        ValueError: If any of the required environment variables
                    (JIRA_BASE_URL, JIRA_USER_EMAIL, JIRA_API_TOKEN)
                    are not set.
    """
    pass
```

### `jira_client.py`

```python
import requests
from .config import JiraConfig

class JiraClient:
    """A client for interacting with the Jira REST API."""

    def __init__(self, config: JiraConfig):
        """
        Initializes the JiraClient.

        Args:
            config (JiraConfig): The Jira configuration object containing
                                 URL, email, and API token.
        """
        pass

    def execute_jql(self, jql_string: str) -> list[dict]:
        """
        Executes a JQL query against the Jira instance.

        Args:
            jql_string (str): The JQL query to execute.

        Returns:
            list[dict]: A list of simplified Jira issue dictionaries.
                        Returns an empty list if the query fails or
                        yields no results.
        """
        pass
```

### `ui.py`

```python
def display_main_menu():
    """
    Displays the main menu of entry points to the user.
    """
    pass

def get_jql_query() -> str:
    """
    Prompts the user to enter their JQL query.

    Returns:
        str: The JQL query string entered by the user.
    """
    pass

def display_results(results: list[dict]):
    """
    Displays the query results in a user-friendly format.

    Args:
        results (list[dict]): A list of simplified issue dictionaries.
    """
    pass

def display_error(message: str):
    """
    Displays an error message to the user.

    Args:
        message (str): The error message to display.
    """
    pass
```

### `main.py`

```python
def main():
    """
    The main function to run the Jira AI Toolkit application.
    """
    pass
```

## 3. Configuration Management (`config.py`)

-   The configuration will be stored in a `.env` file in the project root.
-   The `python-dotenv` library shall be used to load these variables. This will be added to `requirements.txt`.
-   The following environment variables are mandatory:
    -   `JIRA_BASE_URL`: The full base URL of the Jira instance (e.g., `https://your-domain.atlassian.net`).
    -   `JIRA_USER_EMAIL`: The email address of the user for authentication.
    -   `JIRA_API_TOKEN`: The API token generated from the user's Atlassian account.
-   The `load_config()` function in `config.py` must check for the presence of all three variables. If any are missing, it must raise a `ValueError` with a clear error message indicating which variable is missing.

## 4. Application Flow for "JQL First" Entry Point

1.  The user executes `python src/main.py`.
2.  `main.py`'s `main()` function is called.
3.  `main()` calls `config.load_config()` to get the Jira credentials. If it fails, it calls `ui.display_error()` and exits.
4.  `main()` calls `ui.display_main_menu()`. For Epic 1, this menu will present the "JQL First" option.
5.  The user selects the "JQL First" option.
6.  `main()` calls `ui.get_jql_query()` to get the JQL string from the user.
7.  `main()` instantiates `JiraClient` with the loaded configuration.
8.  `main()` calls the `jira_client.execute_jql()` method, passing the user's JQL string.
9.  The `JiraClient` sends the request to the Jira `/rest/api/2/search` endpoint.
10. The client processes the JSON response, simplifying it into the defined data structure.
11. The list of results is returned to `main()`.
12. `main()` calls `ui.display_results()` to print the results to the console.
13. The application exits.

## 5. Data Structure for Results

The `execute_jql` method and all subsequent internal data handling will use a `list` of `dict`s. Each `dict` represents one Jira issue and must be simplified to contain only the following key-value pairs:

-   **`key`**: The issue key (e.g., "PROJ-123").
-   **`summary`**: The issue summary (title).
-   **`status`**: The name of the issue's current status (e.g., "In Progress").
-   **`assignee`**: The display name of the assignee (e.g., "Jane Doe"), or "Unassigned" if null.
