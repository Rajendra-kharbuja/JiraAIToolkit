# Comprehensive Test Plan for Epics 01 & 02

## 1. Introduction

This document provides a unified set of test cases to verify the functionality implemented in **Epic 01: Core Connectivity** and **Epic 02: The Natural Language Interface**. The plan is derived from the requirements and technical specifications outlined in `tech_specs/spec_epic_01.md`, `epics/02_natural_language_interface.md`, and the corrective specification `tech_specs/spec_epic_2.2.md`.

**Goal:** To ensure the application connects to Jira correctly, supports the "JQL First" power-user flow, and successfully implements the schema-aware, conversational "Natural Language" flow.

## 2. Test Environment & Prerequisites

-   **System:** A local machine with Python 3.10+ installed.
-   **Dependencies:** All packages from `requirements.txt` must be installed (`pip install -r requirements.txt`).
-   **Configuration (`.env` file):**
    -   A valid `.env` file must exist in the project root.
    -   It must contain valid credentials for `JIRA_BASE_URL`, `JIRA_USER_EMAIL`, and `JIRA_API_TOKEN`.
    -   It must contain a valid `JIRA_PROJECT_KEY` for a real project in the target Jira instance.
-   **Jira Instance:**
    -   A live, accessible Jira Cloud instance.
    -   The project specified by `JIRA_PROJECT_KEY` should have a variety of issue types, statuses, and custom fields to test schema generation.

---

## 3. Test Cases for Epic 01: Core Connectivity & JQL Power-User Gateway

| Test Case ID | Component(s) | Test Description | Steps | Expected Result |
| :--- | :--- | :--- | :--- | :--- |
| **TC-E01-CFG-01** | `config.py` | **Happy Path:** Load valid configuration | 1. Ensure all four `JIRA_*` variables are correctly set in `.env`. <br> 2. Call `config.load_app_config()`. | A `JiraConfig` object is returned with all four fields correctly populated. No errors are raised. |
| **TC-E01-CFG-02** | `config.py` | **Edge Case:** Missing a required variable | 1. Comment out `JIRA_API_TOKEN` from `.env`. <br> 2. Start the application. | The application detects the missing variable and raises a `ValueError` with a clear message (e.g., "JIRA_API_TOKEN is not set"). The app should exit gracefully. |
| **TC-E01-JQL-01** | `jira_client.py`, `main.py` | **Happy Path:** Execute a valid JQL query | 1. Run the app and select the "JQL First" flow. <br> 2. Enter a valid JQL query (e.g., `project = "YOUR_KEY" ORDER BY created DESC`). | The application connects to Jira, executes the query, and `ui.display_results()` prints a list of issues in the specified format (key, summary, status, assignee). |
| **TC-E01-JQL-02** | `jira_client.py` | **Happy Path:** Query with no results | 1. Run the "JQL First" flow. <br> 2. Enter a valid JQL query that returns no issues (e.g., `project = "YOUR_KEY" AND status = "Done" AND created > now()`). | The application executes the query and prints a message indicating that no results were found. It does not raise an error. |
| **TC-E01-JQL-03** | `jira_client.py` | **Edge Case:** Execute an invalid JQL query | 1. Run the "JQL First" flow. <br> 2. Enter syntactically incorrect JQL (e.g., `project = "YOUR_KEY" ANDD status = "Open"`). | The `jira_client` handles the API error from Jira (e.g., a 400 Bad Request) gracefully. It should return an empty list to `main.py`, and `ui.display_error()` should show a user-friendly message about the invalid query. |
| **TC-E01-UI-01** | `ui.py` | **Verification:** Correct result data structure | 1. Execute any valid JQL query that returns at least one result. <br> 2. Inspect the console output. | The displayed results must only contain the four specified fields: `key`, `summary`, `status`, and `assignee`. The assignee field must show "Unassigned" if the issue has no assignee. |
| **TC-E01-JQL-04** | `jira_client.py` | **Edge Case:** Execute a query with an invalid/expired API token. | 1. Set a syntactically valid but incorrect `JIRA_API_TOKEN` in `.env`. <br> 2. Run the "JQL First" flow. | The `jira_client` should handle the `401 Unauthorized` API error gracefully and the UI should display a clear error message about authentication failure. |
| **TC-E01-JQL-05** | `jira_client.py` | **Stress Test:** Execute a query that returns more than 100 results. | 1. Construct a JQL query that is known to return more than 100 issues in the target project. <br> 2. Run the "JQL First" flow with this query. | The `jira_client` should handle API pagination correctly, making multiple API calls if necessary, to fetch ALL matching issues. The UI should display the total count of all fetched issues. |

---

## 4. Test Cases for Epic 02: The Natural Language Interface

| Test Case ID | Component(s) | Test Description | Steps | Expected Result |
| :--- | :--- | :--- | :--- | :--- |
| **TC-E02-CFG-01** | `config.py` | **Verification:** `JIRA_PROJECT_KEY` is mandatory | 1. Comment out `JIRA_PROJECT_KEY` from `.env`. <br> 2. Start the application and attempt to enter the "Natural Language" flow. | The application raises a `ValueError` when `load_app_config()` is called, specifically identifying that `JIRA_PROJECT_KEY` is missing. The app exits gracefully. |
| **TC-E02-SCHEMA-01** | `jira_client.py` | **Happy Path:** Fetch and simplify project schema | 1. With a valid `JIRA_PROJECT_KEY`, start the "Natural Language" flow. <br> 2. (Add a temporary print statement if needed) Verify the object returned by `get_simplified_schema()`. | A non-empty dictionary is created. It must contain simplified data for issue types, statuses, priorities, and key custom fields, not the raw `createmeta` JSON. |
| **TC-E02-SCHEMA-02** | `jira_client.py` | **Edge Case:** Invalid project key | 1. Set `JIRA_PROJECT_KEY` to a non-existent key (e.g., "FAKEPROJ"). <br> 2. Start the "Natural Language" flow. | The `get_simplified_schema()` method handles the Jira API error gracefully and returns an empty dictionary or raises a specific, handled exception. The user is notified of the invalid project key. |
| **TC-E02-NLP-01** | `nlp.py`, `main.py` | **Happy Path:** Successful direct translation to JQL | 1. Enter the NL flow. <br> 2. Use a clear, unambiguous query (e.g., "show me all open bugs"). <br> 3. Mock the AI response to be `{'type': 'JQL', 'data': 'project = "YOUR_KEY" AND status = "Open" AND issuetype = "Bug"'}`. | The `get_ai_translation` function correctly parses the JSON. `main.py` receives the dictionary, displays the JQL from the `data` field, and asks the user for confirmation to execute. |
| **TC-E02-NLP-02** | `nlp.py`, `main.py` | **Happy Path:** Conversation with clarification | 1. Enter the NL flow. <br> 2. Use an ambiguous query (e.g., "show me recent tickets"). <br> 3. Mock the AI to return `{'type': 'CLARIFICATION', 'data': 'What do you mean by "recent"? Please specify a timeframe.'}`. <br> 4. Enter a response: "created in the last 7 days". | The clarifying question is displayed. The user's response is captured. The `conversation_history` list is updated with both turns. The `get_ai_translation` function is called again with the updated history. |
| **TC-E02-NLP-03** | `nlp.py` | **Edge Case:** Malformed JSON response from AI | 1. Enter the NL flow. <br> 2. Mock the AI to return a non-JSON string (e.g., "An error occurred"). | The `get_ai_translation` function handles the JSON parsing error gracefully. It should return a structured error dictionary, e.g., `{'type': 'ERROR', 'data': 'Failed to parse AI response.'}`. `main.py` should display a user-friendly error. |
| **TC-E02-FLOW-01** | `main.py` | **End-to-End:** Full conversational flow and execution | 1. Start the NL flow. <br> 2. Query: "show me high priority stories". <br> 3. AI clarifies: "Which status are you interested in?". <br> 4. User responds: "in progress". <br> 5. AI returns JQL. <br> 6. User confirms "yes". | The conversation flows correctly. The final JQL is displayed. After confirmation, the JQL is executed via `jira_client`, and the results are displayed correctly. The application loop terminates. |
| **TC-E02-FLOW-02** | `main.py` | **End-to-End:** User rejects JQL | 1. Start the NL flow. <br> 2. Go through a conversation that results in a JQL query. <br> 3. When asked to confirm, respond "no". | The application does not execute the query. It should return to the start of the conversational loop, ready for a new user prompt. The rejected turn and the preceding user query are removed from the conversation history to ensure the context for the next attempt is clean. |