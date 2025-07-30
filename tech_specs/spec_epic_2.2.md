# Technical Specification: Epic 2.2 - MANDATORY Refactoring for Conversational Context

**This is a corrective specification. The previous implementation (Epic 2.1) was incorrect and did not follow the required architecture. This specification is not optional.**

**Goal:** Implement the core features required for a context-aware, conversational JQL translation engine. This involves a mandatory refactoring of four key modules: `config.py`, `jira_client.py`, `nlp.py`, and `main.py`.

---

## 1. `config.py`: Add Project Key

**Requirement:** The application MUST be aware of the target Jira project.

**File:** `src/config.py`

**Instructions:**
1.  Add the `project_key: str` field to the `JiraConfig` dataclass.
2.  Update the `load_app_config` function to load the `JIRA_PROJECT_KEY` from the `.env` file.
3.  If `JIRA_PROJECT_KEY` is not set, the function MUST raise a `ValueError`.

**Updated `JiraConfig`:**
```python
@dataclass
class JiraConfig:
    """Data class to hold Jira configuration."""
    base_url: str
    user_email: str
    api_token: str
    project_key: str # MANDATORY
```

---

## 2. `jira_client.py`: Implement Schema Fetching

**Requirement:** The application MUST fetch the Jira project's schema to provide context to the AI.

**File:** `src/jira_client.py`

**Instructions:**
1.  Add a **new public method** `get_simplified_schema()` to the `JiraClient` class.
2.  This method will use the `project_key` from its configuration.
3.  It will make an API call to the Jira `/rest/api/2/issue/createmeta` endpoint for that project.
4.  It **MUST NOT** return the raw JSON. It must process the response into a simplified dictionary containing only the essential fields (`issuetype`, `status`, `priority`, and key custom fields) and their allowed values. This is critical for creating a concise AI prompt.

**New Method Signature:**
```python
# In class JiraClient:
def get_simplified_schema(self) -> dict:
    """
    Retrieves and simplifies the issue creation metadata for the configured project.
    This is a mandatory function for providing context to the AI.

    Returns:
        dict: A simplified dictionary of the project's schema.
    """
    pass
```

---

## 3. `nlp.py`: Implement Conversational Translation

**Requirement:** The NLP service MUST handle conversations and return structured JSON.

**File:** `src/nlp.py`

**Instructions:**
1.  **Delete** the old `translate_to_jql` function.
2.  Create a **new function** `get_ai_translation(conversation_history: list[dict], schema: dict, ai_config: AIConfig) -> dict`.
3.  This function MUST construct a prompt that includes the `schema` and the entire `conversation_history`.
4.  It MUST instruct the AI to respond with a JSON object containing a `type` (`JQL`, `CLARIFICATION`, or `ERROR`) and `data`.
5.  It MUST parse the AI's string response into a Python dictionary and return it.

**New Function Signature:**
```python
def get_ai_translation(conversation_history: list[dict], schema: dict, ai_config: AIConfig) -> dict:
    """
    Manages a conversational turn with the AI to produce a JQL query or a
    clarifying question, based on the provided history and schema.

    Returns:
        dict: A structured response from the AI (e.g., {'type': 'JQL', 'data': '...'}).
    """
    pass
```

---

## 4. `main.py`: Implement the Conversational Loop

**Requirement:** The main application flow MUST manage a stateful conversation.

**File:** `src/main.py`

**Instructions:**
1.  The `run_natural_language_flow` function must be completely rewritten to implement the logic from `spec_epic_2.1.md`.
2.  It **MUST** initialize a `conversation_history` list.
3.  It **MUST** call `jira_client.get_simplified_schema()` at the start.
4.  It **MUST** loop, getting user input, appending to the history, and calling `nlp.get_ai_translation`.
5.  It **MUST** handle the different `type` values returned from the NLP service (`JQL`, `CLARIFICATION`, `ERROR`) to manage the conversational flow correctly.

This is not a suggestion. The implementation must follow this conversational model precisely. Any other application flow (like the "Action Menu") should be removed from `main.py` for this epic.
