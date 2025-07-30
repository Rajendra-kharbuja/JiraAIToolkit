# Epic 02: The Natural Language Interface

- **Epic ID:** 02
- **Status:** Completed
- **Last Updated:** 2025-07-26
- **Goal:** Implement the core "AI magic" of the toolkit. Enable a user to have a conversation that results in a valid set of Jira issues by translating their natural language queries into precise JQL.

---

## Key Features & Requirements

This Epic is considered complete when the following features are implemented and functional:

1.  **"Natural Language First" Application Flow:**
    -   The main application menu must feature a "Natural Language Query" entry point.
    -   When selected, the user should be greeted and prompted to enter their query in plain English.

2.  **Conversational Loop for Refinement:**
    -   The system must be able to handle multi-turn conversations.
    -   If the initial query is ambiguous, the system must ask the user a clarifying question.
    -   The user's answer to a clarifying question must be used to refine the JQL query.
    -   The user must be able to provide follow-up commands (e.g., "now filter that for my team") that modify the previous JQL query.

3.  **Runtime AI for JQL Translation:**
    -   The application must make a runtime API call to a high-capability cloud AI to perform the natural language-to-JQL translation.
    -   This process must use a lean, focused "Runtime Persona" (`Runtime_Persona_JQL_Translator.md`) to guide the AI's response.
    -   The system must manage the conversational history and provide it to the AI as context for follow-up queries.

4.  **Schema-Aware Translation:**
    -   Before making the runtime AI call, the system must first fetch the project's technical schema (fields, statuses, etc.).
    -   This schema must be passed to the runtime AI along with the user's query to ensure the generated JQL is valid for that specific project.

5.  **Displaying the Final JQL and Results:**
    -   Once the user is satisfied and the final JQL is constructed, the application should display the final JQL to the user for confirmation/learning.
    -   The application will then use the existing `jira_client` module to execute the JQL and display the results in the standard format.
