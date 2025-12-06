# Bug 02: AI call fails because LLM provider is not passed to litellm

- **ID:** Bug-02
- **Status:** Open
- **Priority:** High
- **Reported By:** Director
- **Last Updated:** 2025-07-31

## 1. Description
When a user enters a natural language query, the application fails during the AI translation phase. The `litellm` library throws a `BadRequestError` because the AI provider from the configuration is not being correctly passed into the model completion call.

## 2. Steps to Reproduce
1.  Launch the application successfully.
2.  At the prompt, enter any natural language query (e.g., "show me all bugs").

## 3. Observed Behavior
The application prints an error: `litellm.BadRequestError: LLM Provider NOT provided. You passed model=codestral:latest`.

## 4. Expected Behavior
The application should use the `AI_PROVIDER` from the configuration to make a successful call to the AI model, which should then return a JQL query.

## 5. Acceptance Criteria
A user can enter a natural language query, and the application successfully calls the configured AI provider to translate it into JQL without error.
