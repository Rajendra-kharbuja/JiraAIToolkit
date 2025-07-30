# Technical Specification for Epic 02 (Final, Revised)

## 1. Overview
This document provides the definitive technical specification for the Natural Language Query to JQL (NLQ-to-JQL) translation engine. It supersedes all previous specifications for Epic 02 and incorporates peer review feedback.

The core architectural principle is to treat the external Large Language Model (LLM) as a specialized, stateless reasoning engine. The application is responsible for managing all state, providing precise context, and validating the LLM's output. This approach ensures reliability and isolates the unpredictable nature of the AI from the core application logic.

The translation process will be orchestrated by a new, dedicated `JQLTranslator` class, which will manage the conversational context, construct a detailed prompt using a "System Persona," and parse the structured response.

## 2. Module Architecture

### 2.1. New Module: `src/jql_translator.py`
- **Purpose:** To encapsulate all logic related to translating a user's natural language query into a JQL string. This new module decouples the complex AI interaction logic from other potential NLP tasks.
- **Dependencies:**
    - `src.config`: To access `AIConfig` for model names, API keys, etc.
    - `src.session_state`: To read and update the conversational history.
    - `src.jira_client`: To fetch the Jira project schema for context.
    - `litellm`: To provide a consistent interface for calling different LLM providers.

### 2.2. Modified Module: `src/session_state.py`
- **Change:** The `SessionState` class will be updated to store not just raw text, but structured exchanges. Each entry in the history will be a dictionary containing the user's query and the corresponding successful JQL translation. This creates a high-quality, session-specific context for the LLM.

### 2.3. Core Class: `JQLTranslator`
- **Location:** `src/jql_translator.py`
- **Responsibility:** Manages the end-to-end translation process for a single conversational turn.

## 3. Function & Class Signatures

### 3.1. `jql_translator.JQLTranslator`
```python
# In src/jql_translator.py

from .config import AIConfig
from .session_state import SessionState

class JQLTranslator:
    """
    Orchestrates the translation of a natural language query into a JQL string.
    It manages the prompt engineering, LLM interaction, and response validation.
    """

    def __init__(self, ai_config: AIConfig, session_state: SessionState, jira_schema: dict):
        """
        Initializes the translator with necessary configurations and state.

        Args:
            ai_config: Configuration for the AI model (e.g., API key, model name).
            session_state: The current user's session state, including conversation history.
            jira_schema: A simplified dictionary of the Jira project's schema.
        """
        pass

    def translate_query(self, user_query: str) -> str:
        """
        The main public method to translate a user's query.

        This method orchestrates the entire process:
        1. Builds the system prompt.
        2. Retrieves relevant conversation history.
        3. Calls the LLM.
        4. Parses and validates the response.
        5. Updates the session state on success.

        Args:
            user_query: The natural language query from the user.

        Returns:
            A valid JQL string.

        Raises:
            LLMConnectionError: If the call to the LLM API fails.
            InvalidJQLResponseError: If the LLM returns a malformed or non-JQL response.
            AmbiguousQueryError: If the LLM indicates the query is not clear enough.
        """
        pass

    def _build_system_prompt(self) -> str:
        """
        Constructs the detailed system prompt.

        This method is responsible for loading the persona from the
        `Runtime_Persona_JQL_Translator.md` file, injecting the Jira schema,
        and adding instructions for the expected output format.

        Returns:
            The complete system prompt as a string.
        """
        pass

    def _get_conversation_history(self) -> list[dict[str, str]]:
        """
        Retrieves a curated list of successful (user_query, jql_query) pairs
        from the session state to be used as few-shot examples.

        To prevent exceeding the LLM's context window, this method will implement
        a token-aware truncation strategy. It will retrieve the most recent
        conversational turns, ensuring the total token count of the history
        remains below a configurable threshold.

        Returns:
            A list of message dictionaries for the LLM API.
        """
        pass

    def _call_llm(self, system_prompt: str, history: list[dict[str, str]], user_query: str) -> str:
        """
        Makes the actual API call to the configured LLM using the `litellm` library.

        This function MUST implement a reasonable timeout (e.g., 30 seconds) for the
        API call to prevent the application from hanging indefinitely.

        Args:
            system_prompt: The system prompt to guide the AI.
            history: The curated list of few-shot examples from the conversation.
            user_query: The user's current query.

        Returns:
            The raw string response from the LLM.
        """
        pass

    def _parse_llm_response(self, response: str) -> str:
        """
        Parses, validates, and cleans the LLM's response.
        - Ensures the response is a valid JQL string.
        - Trims any extraneous text or markdown formatting.
        - Checks for special tokens indicating ambiguity.

        Args:
            response: The raw string response from the LLM.

        Returns:
            A clean, validated JQL string.
        """
        pass

```

### 3.2. Custom Exceptions
```python
# In src/jql_translator.py

class JQLTranslationError(Exception):
    """Base exception for this module."""
    pass

class LLMConnectionError(JQLTranslationError):
    """Raised for network or API errors during LLM calls."""
    pass

class InvalidJQLResponseError(JQLTranslationError):
    """Raised when the LLM response is not valid JQL."""
    pass

class AmbiguousQueryError(JQLTranslationError):
    """Raised when the LLM signals the query is ambiguous."""
    pass
```

## 4. AI Integration & Conversational Flow

### 4.1. System Persona (Prompt Engineering)
The `_build_system_prompt` method is critical. It will load the content of `Runtime_Persona_JQL_Translator.md` to form the base of the prompt. This persona file will contain the core instructions for the LLM, including its role, the required output format, and how to handle ambiguity. The method will then dynamically inject the following into the loaded persona content:
- **Context:** "You will be given the technical schema for a Jira project, including issue types, statuses, priorities, and custom fields. Use this schema to construct the query."
- **Schema:** The simplified Jira schema will be injected directly into the prompt.
- **Few-Shot Examples (Static):** The prompt will include 2-3 generic examples of user queries and their correct JQL translations to guide the model's behavior.

### 4.2. Conversational Context (Dynamic Few-Shot Learning)
The `_get_conversation_history` method will retrieve previous, successful `(user_query, jql_query)` pairs from the current `SessionState`. These pairs will be formatted and passed to the LLM along with the new query. This provides powerful, session-specific context, allowing the model to understand follow-up requests like "now filter that for bugs" correctly. To manage the context window, this retrieval will be limited to the most recent exchanges, ensuring the prompt size remains within the LLM's limits.

### 4.3. Interaction Loop
1.  The `main` application loop receives a query from the user.
2.  It calls `JQLTranslator.translate_query()` with the query.
3.  `translate_query` builds the system prompt and gets the conversational history.
4.  It invokes the LLM via `_call_llm`.
5.  The raw response is passed to `_parse_llm_response`.
6.  If the response is `AMBIGUOUS_QUERY`, an `AmbiguousQueryError` is raised, and the UI can prompt the user for clarification.
7.  If the response is otherwise invalid, an `InvalidJQLResponseError` is raised.
8.  If the response is a valid JQL string, it is returned to the `main` loop.
9.  The `main` loop adds the successful `(user_query, jql_query)` pair to the `SessionState`.

## 5. Error Handling & Edge Cases
- **LLM API Failure:** `_call_llm` will wrap the `litellm.completion` call in a `try...except` block to catch API and network errors, re-raising them as a `LLMConnectionError`. It will also enforce a strict request timeout to prevent indefinite hangs.
- **Invalid LLM Response:** `_parse_llm_response` is the primary validation gate. It will use string cleaning and potentially regex checks to ensure the output conforms to JQL structure. If validation fails, it will raise `InvalidJQLResponseError`.
- **Ambiguous User Query:** The system explicitly handles ambiguity by instructing the LLM to return a special token (`AMBIGUOUS_QUERY`). This is a predictable way to handle an unpredictable situation, allowing the application to remain in control and prompt the user for more details.
- **Hallucinated Fields:** By providing the `jira_schema` in the prompt, we significantly reduce the likelihood of the LLM inventing field names. While not foolproof, this is the primary mitigation strategy. Final validation will occur when the `jira_client` attempts to execute the generated JQL.
