# Technical Specification: Epic 2.1 - Context-Aware Conversational JQL Translation

This specification corrects and clarifies the requirements for the Natural Language Interface. The previous implementation was a good first step but missed the key architectural components required for a robust and accurate conversational experience. This document provides a precise implementation path.

**Goal:** To refactor the natural language flow to be context-aware and conversational. This involves fetching a Jira project's schema, managing a conversational history, and handling structured data exchange with the AI translation service.

## 1. Module Architecture & Responsibilities

### `config.py`
- **Responsibility:** Must be updated to manage the `JIRA_PROJECT_KEY` environment variable, which is essential for fetching the correct project schema.
- **Change:** Add `project_key` to the `JiraConfig` dataclass.

### `jira_client.py`
- **Responsibility:** Must be enhanced to fetch and simplify the project schema from Jira.
- **Change:** Add a new method, `get_simplified_schema`, that retrieves metadata from Jira and processes it into a clean, minimal format suitable for an AI prompt.

### `nlp.py`
- **Responsibility:** Must be refactored to handle a full conversational context and structured JSON responses.
- **Change:** The `translate_to_jql` function will be replaced with a new function, `get_ai_translation`, that takes the conversation history and schema, builds a detailed prompt, and parses a JSON object from the AI's response.

### `main.py`
- **Responsibility:** Must be updated to manage the conversational state and loop.
- **Change:** The `run_natural_language_flow` function will be rewritten to maintain a history of the conversation and handle the different response types (`JQL`, `CLARIFICATION`) from the `nlp` service.

## 2. Function & Class Signatures

### `config.py`
```python
# src/config.py

@dataclass
class JiraConfig:
    """Data class to hold Jira configuration."""
    base_url: str
    user_email: str
    api_token: str
    project_key: str # Add this field

# The load_app_config function must be updated to load
# JIRA_PROJECT_KEY and raise a ValueError if it is missing.
```

### `jira_client.py`
```python
# src/jira_client.py

class JiraClient:
    # ... existing methods ...

    def get_simplified_schema(self) -> dict:
        """
        Retrieves the issue creation metadata for the project specified
        in the config and simplifies it for AI consumption.

        The simplification process is crucial. It should extract only
        the names, field types, and allowed values for key fields like
        'issuetype', 'status', 'priority', and any important custom fields.

        Returns:
            dict: A simplified dictionary representing the project schema.
                  Example: {'issuetype': ['Bug', 'Story'], 'status': ['To Do', 'In Progress']}
                  Returns an empty dict on failure.
        """
        pass
```

### `nlp.py`
```python
# src/nlp.py

def get_ai_translation(conversation_history: list[dict], schema: dict, ai_config: AIConfig) -> dict:
    """
    Constructs a detailed prompt and calls a cloud AI to translate a natural
    language conversation into a JQL string or a clarifying question.

    Args:
        conversation_history (list[dict]): A list of previous turns in the
                                            conversation, including user and assistant roles.
        schema (dict): The simplified Jira project schema for context.
        ai_config (AIConfig): The configuration for the AI provider.

    Returns:
        dict: A dictionary containing the AI's structured response.
              Example: {'type': 'JQL', 'data': '...'} or
                       {'type': 'CLARIFICATION', 'data': '...'}
    """
    pass
```

### `main.py`
```python
# src/main.py

def run_natural_language_flow(jira_client: JiraClient, ai_config: AIConfig):
    """
    Manages the full conversational flow for natural language queries.
    """
    pass
```

## 3. Jira Schema Simplification

The `get_simplified_schema` method in `jira_client.py` **must not** return the raw `createmeta` JSON from Jira. It must be processed into a simple dictionary.

**Example of Simplified Schema:**
```json
{
  "fields": {
    "Summary": { "type": "string" },
    "Issue Type": { "allowed_values": ["Story", "Bug", "Task", "Epic"] },
    "Status": { "allowed_values": ["To Do", "In Progress", "Done", "Backlog"] },
    "Priority": { "allowed_values": ["High", "Medium", "Low"] },
    "Assignee": { "type": "user" },
    "Sprint": { "type": "sprint" },
    "Story Points": { "type": "number" }
  }
}
```

## 4. AI Response Contract (JSON)

The `get_ai_translation` function in `nlp.py` must instruct the AI to respond with **only a JSON object**. The function will then parse this JSON. The root of the object must contain a `type` and a `data` field.

-   **Successful Translation:**
    ```json
    {"type": "JQL", "data": "project = 'PROJ' AND status = 'To Do'"}
    ```
-   **Clarifying Question:**
    ```json
    {"type": "CLARIFICATION", "data": "Which status are you interested in? 'To Do' or 'In Progress'?"}
    ```
-   **Error/Unable to Translate:**
    ```json
    {"type": "ERROR", "data": "I cannot translate this request as it does not seem to be asking for Jira issues."}
    ```

## 5. Conversational Flow Logic in `main.py`

The `run_natural_language_flow` function must implement the following logic:

1.  Call `jira_client.get_simplified_schema()` once at the beginning. If it fails, display an error and exit the flow.
2.  Initialize an empty list: `conversation_history = []`.
3.  Start a `while True` loop for the conversation.
4.  Inside the loop, get the user's input via `ui.get_natural_language_query()`.
5.  Append the user's query to `conversation_history`: `conversation_history.append({"role": "user", "content": user_input})`.
6.  Call `nlp.get_ai_translation()`, passing the full `conversation_history` and the `schema`.
7.  Process the returned dictionary based on its `type`:
    -   **If `JQL`**:
        a.  Append the JQL to the history: `conversation_history.append({"role": "assistant", "content": response['data']})`.
        b.  Display the translated JQL and ask for confirmation using `ui.display_translated_jql()`.
        c.  If confirmed, execute the query with `jira_client.execute_jql()` and display results. Then, `break` the loop.
        d.  If not confirmed, inform the user they can refine their query and `continue` the loop.
    -   **If `CLARIFICATION`**:
        a.  Display the clarifying question (`response['data']`) to the user.
        b.  Append the question to the history: `conversation_history.append({"role": "assistant", "content": response['data']})`.
        c.  `continue` the loop to wait for the user's next input.
    -   **If `ERROR`**:
        a.  Display the error message (`response['data']`) using `ui.display_error()`.
        b.  `break` the loop.
8.  The loop terminates when a query is successfully executed, or an unrecoverable error occurs.
