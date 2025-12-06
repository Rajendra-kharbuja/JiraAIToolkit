# Epic 06: Refactor for Jira Server Basic Authentication

- **Epic ID:** 06
- **Status:** Planning
- **Last Updated:** 2025-07-26
- **Goal:** Modify the application's core connectivity and configuration to support authentication with a Jira Server instance using a username and password, instead of an API token.

---

## Key Features & Requirements

1.  **Configuration Update:**
    -   The `config.py` module and the `.env` file must be updated.
    -   The required variables will now be `JIRA_BASE_URL`, `JIRA_USERNAME`, and `JIRA_PASSWORD`.
    -   `JIRA_USER_EMAIL` and `JIRA_API_TOKEN` should be removed.

2.  **Jira Client Refactoring:**
    -   The `jira_client.py` module must be refactored.
    -   All API calls made with the `requests` library must use HTTP Basic Authentication, passing the `JIRA_USERNAME` and `JIRA_PASSWORD`.

3.  **Test Suite Update:**
    -   The test suite, particularly `tests/test_config.py` and `tests/test_jira_client.py`, must be updated to reflect these changes.
    -   Tests should now check for the presence of `JIRA_USERNAME` and `JIRA_PASSWORD`.
    -   Mocked API calls in the tests must be updated to verify that the `auth` parameter is being correctly passed.

4.  **Documentation Update:**
    -   Any user-facing documentation (like a future `README.md`) must be updated to instruct users on how to configure the tool for Jira Server.
