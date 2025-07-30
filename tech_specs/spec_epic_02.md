# Technical Specification for Epic 02

This document provides the detailed technical specifications for implementing **Epic 2: The Natural Language Interface**.

## 1. Module Architecture

### Modified Modules

-   **`main.py`**: Will be updated to handle the new "Natural Language First" application flow, including managing the conversational loop and state.
-   **`ui.py`**: Will be expanded with new functions to handle conversational input, display clarifying questions from the AI, and show the translated JQL to the user.
-   **`jira_client.py`**: Will be enhanced to fetch project-specific schema information (custom fields, statuses, etc.) from Jira, which is essential context for the AI translator.
-   **`config.py`**: Will be updated to include a new required variable, `JIRA_PROJECT_KEY`, to define the primary project context.

### New Modules

-   **`translation_service.py`**: This new module is the core of the epic. It will be responsible for orchestrating the translation from natural language to JQL. It will manage the runtime AI persona, construct the detailed prompt, make the call to the cloud AI service, and parse the response.

## 2. Function & Class Signatures

### `config.py`

```python
# (Existing code...)

@dataclass
class JiraConfig:
    """Data class to hold Jira configuration."""
    base_url: str
    user_email: str
    api_token: str
    project_key: str # New field

def load_config() -> JiraConfig:
    # (Logic to be updated to load JIRA_PROJECT_KEY)
    pass
```

### `jira_client.py`

```python
# (Existing class...)
class JiraClient:
    # (Existing methods...)

    def get_project_schema(self, project_key: str) -> dict:
        """
        Retrieves the issue creation metadata for a project, which serves
        as a schema of available fields, types, and values.

        Args:
            project_key (str): The key of the Jira project (e.g., "PROJ").

        Returns:
            dict: A dictionary representing the simplified project schema,
                  containing field names, types, and allowed values.
                  Returns an empty dict on failure.
        """
        pass
```

### `ui.py`

```python
# (Existing functions...)

def get_natural_language_query(prompt: str = "What would you like to know?") -> str:
    """
    Prompts the user to enter a natural language query.

    Args:
        prompt (str): The prompt to display to the user.

    Returns:
        str: The query string entered by the user.
    """
    pass

def display_translated_jql(jql_string: str):
    """
    Displays the AI-translated JQL to the user for transparency.

    Args:
        jql_string (str): The JQL string to display.
    """
    pass

def confirm_jql_execution() -> bool:
    """
    Asks the user to confirm if they want to execute the translated JQL.

    Returns:
        bool: True if the user confirms, False otherwise.
    """
    pass
```

### `translation_service.py` (New File)

```python
def translate_to_jql(conversation_history: list[dict], new_query: str, schema: dict) -> dict:
    """
    Constructs a prompt and calls a cloud AI to translate a natural
    language query into a JQL string.

    Args:
        conversation_history (list[dict]): A list of previous turns in the
                                            conversation.
        new_query (str): The user's latest natural language query.
        schema (dict): The Jira project schema for context.

    Returns:
        dict: A dictionary containing the AI's response, structured as
              {'type': 'JQL', 'data': '...'} or
              {'type': 'CLARIFICATION', 'data': '...'}.
    """
    pass
```

## 3. Conversational State Management

The conversation will be managed within the `main.py` application loop.

-   A list named `conversation_history` will be initialized.
-   Each turn of the conversation will be stored as a dictionary in this list, following the format: `{"role": "user", "content": "..."}` or `{"role": "assistant", "content": "..."}`.
-   This history will be passed to the `translation_service.translate_to_jql` function on every call to provide the AI with the full context of the dialogue.

## 4. Runtime AI Integration (`translation_service.py`)

The `translate_to_jql` function will perform the following steps:

1.  **Load Persona:** Read the contents of the `Runtime_Persona_JQL_Translator.md` file.
2.  **Construct Prompt:** Create a single, comprehensive prompt string that includes:
    -   The persona loaded from the file.
    -   The Jira project schema (passed in as the `schema` argument), formatted clearly.
    -   The full `conversation_history`.
    -   The user's `new_query`.
3.  **Call AI Service:** Pass the constructed prompt to a placeholder function representing the cloud AI API call (e.g., `_call_cloud_ai(prompt)`).
4.  **Parse Response:** The AI will be instructed to return a JSON object. The service will parse this JSON, which must conform to one of two structures:
    -   For a successful translation: `{"type": "JQL", "data": "project = 'PROJ' AND status = 'To Do'"}`
    -   For a clarifying question: `{"type": "CLARIFICATION", "data": "Which status are you interested in? 'To Do' or 'In Progress'?"}`
5.  **Return Structured Response:** The parsed dictionary is returned to the caller in `main.py`.

## 5. High-Level Application Flow

1.  User starts the application and selects the "Natural Language First" option from the main menu in `ui.py`.
2.  `main.py` calls `config.load_config()` to get the `JIRA_PROJECT_KEY`.
3.  `main.py` calls `jira_client.get_project_schema()` to fetch the contextual schema for the project.
4.  `main.py` initializes an empty `conversation_history = []`.
5.  `main.py` enters a `while True` conversational loop.
6.  Inside the loop, it calls `ui.get_natural_language_query()` to get the user's input.
7.  It calls `translation_service.translate_to_jql()`, passing the history, new query, and schema.
8.  The service returns a structured response. `main.py` checks the `type`:
    a.  **If `CLARIFICATION`**: The question (`data`) is displayed to the user via `ui.py`. The user's original query and the AI's question are appended to `conversation_history`. The loop continues.
    b.  **If `JQL`**:
        i.  The translated JQL string (`data`) is shown to the user via `ui.display_translated_jql()`.
        ii. `main.py` asks for confirmation using `ui.confirm_jql_execution()`.
        iii. If confirmed, `jira_client.execute_jql()` is called, `ui.display_results()` shows the output, and the loop breaks.
        iv. If not confirmed, the turn is added to history, and the loop continues, allowing the user to refine their query.
9.  The application exits upon successful execution or user cancellation.
