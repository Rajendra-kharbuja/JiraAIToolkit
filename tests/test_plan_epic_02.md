# Test Plan for Epic 02: The Natural Language Interface

## 1. Introduction

This document outlines the test plan for the features implemented in **Epic 02**. The goal is to verify that the Natural Language to JQL translation functionality is implemented correctly, as per `tech_specs/spec_epic_02.md`.

## 2. Scope

### In Scope

-   Updates to `config.py` to handle `JIRA_PROJECT_KEY`.
-   New `get_project_schema()` method in `jira_client.py`.
-   New UI functions in `ui.py` for conversational interaction.
-   The new `translation_service.py` module.
-   The "Natural Language First" application flow in `main.py`.
-   Integration of all the above components.

### Out of Scope

-   Testing of existing features not modified by this epic.
-   Performance testing of the cloud AI service.
-   Testing the underlying AI model's accuracy beyond the defined JSON output structure.

## 3. Test Objectives

-   Verify that the application correctly loads the `JIRA_PROJECT_KEY` from the configuration.
-   Ensure the `JiraClient` can fetch and simplify a project's schema.
-   Validate that the UI prompts for and displays conversational elements correctly.
-   Confirm that the `translation_service` can correctly construct a prompt and parse the AI's structured response (both JQL and Clarification).
-   Verify that the main application loop correctly handles the conversation flow, including state management.
-   Ensure the end-to-end flow, from user query to JQL execution, functions as specified.

## 4. Test Cases

| Test Case ID | Component | Test Description | Steps | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-CFG-01** | `config.py` | **Happy Path:** Load valid configuration | 1. Set a valid `JIRA_PROJECT_KEY` in the `.env` file. <br> 2. Run `load_config()`. | The `JiraConfig` object is returned with the `project_key` field correctly populated. | | Not Run |
| **TC-CFG-02** | `config.py` | **Edge Case:** Missing `JIRA_PROJECT_KEY` | 1. Do not set `JIRA_PROJECT_KEY` in the `.env` file. <br> 2. Run `load_config()`. | The application raises a specific `ValueError` or `KeyError` indicating the missing variable. | | Not Run |
| **TC-JRA-01** | `jira_client.py` | **Happy Path:** Get project schema | 1. Provide a valid `project_key` to `get_project_schema()`. | A non-empty dictionary representing the simplified schema is returned. | | Not Run |
| **TC-JRA-02** | `jira_client.py` | **Edge Case:** Invalid project key | 1. Provide a non-existent `project_key` (e.g., "FAKE") to `get_project_schema()`. | The method handles the error gracefully and returns an empty dictionary. | | Not Run |
| **TC-UI-01** | `ui.py` | **Happy Path:** Get user query | 1. Call `get_natural_language_query()`. <br> 2. Enter a string. | The function returns the exact string entered by the user. | | Not Run |
| **TC-UI-02** | `ui.py` | **Happy Path:** Display JQL | 1. Call `display_translated_jql()` with a sample JQL string. | The JQL string is printed to the console in a clear, readable format. | | Not Run |
| **TC-UI-03** | `ui.py` | **Happy Path:** Confirm JQL execution (Yes) | 1. Call `confirm_jql_execution()`. <br> 2. Enter "y" or "yes". | The function returns `True`. | | Not Run |
| **TC-UI-04** | `ui.py` | **Happy Path:** Confirm JQL execution (No) | 1. Call `confirm_jql_execution()`. <br> 2. Enter "n" or "no". | The function returns `False`. | | Not Run |
| **TC-SVC-01** | `translation_service.py` | **Happy Path:** Successful JQL Translation | 1. Call `translate_to_jql()` with a clear query. <br> 2. Mock the AI response to be `{'type': 'JQL', 'data': '...'}`. | The function returns the parsed dictionary correctly. | | Not Run |
| **TC-SVC-02** | `translation_service.py` | **Happy Path:** Clarification Question | 1. Call `translate_to_jql()` with an ambiguous query. <br> 2. Mock the AI response to be `{'type': 'CLARIFICATION', 'data': '...'}`. | The function returns the parsed dictionary correctly. | | Not Run |
| **TC-SVC-03** | `translation_service.py` | **Edge Case:** Malformed AI Response | 1. Call `translate_to_jql()`. <br> 2. Mock the AI response to be invalid JSON. | The function handles the `JSONDecodeError` gracefully and returns a predefined error structure. | | Not Run |
| **TC-FLOW-01** | `main.py` | **End-to-End:** JQL Generation and Execution | 1. Start the app. <br> 2. Select "Natural Language First". <br> 3. Enter a query that translates directly to JQL. <br> 4. Confirm execution. | The app displays the JQL, asks for confirmation, executes the query, and shows the results. The loop then terminates. | | Not Run |
| **TC-FLOW-02** | `main.py` | **End-to-End:** JQL Generation and Rejection | 1. Start the app. <br> 2. Select "Natural Language First". <br> 3. Enter a query. <br> 4. Reject the translated JQL. | The app displays the JQL, asks for confirmation. After rejection, it prompts the user for a new query, with the previous turn added to history. | | Not Run |
| **TC-FLOW-03** | `main.py` | **End-to-End:** Clarification Loop | 1. Start the app. <br> 2. Enter an ambiguous query. <br> 3. The AI asks a clarifying question. <br> 4. Provide an answer. | The AI's question is displayed. The app takes the user's answer, appends both to history, and re-calls the translation service. | | Not Run |

## 5. Test Environment

-   **System:** Local machine with Python 3.10+ installed.
-   **Jira Instance:** A live, accessible Jira Cloud instance.
-   **Credentials:** A valid `.env` file with `JIRA_BASE_URL`, `JIRA_USER_EMAIL`, `JIRA_API_TOKEN`, and a valid `JIRA_PROJECT_KEY`.
-   **Dependencies:** All packages from `requirements.txt` must be installed.

## 6. Test Data

-   A dedicated Jira project (identified by `JIRA_PROJECT_KEY`) should be used for testing.
-   This project should contain a variety of issue types, statuses, and custom fields to ensure the `get_project_schema()` function is adequately tested.
