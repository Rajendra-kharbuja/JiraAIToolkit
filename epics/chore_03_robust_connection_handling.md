# Chore 03: Implement Robust Connection & Configuration

- **ID:** Chore-03
- **Status:** Planning
- **Priority:** Critical

## 1. Description
The application's startup process is brittle and crashes due to failures when fetching project schema, likely caused by an external API gateway blocking the `/issue/createmeta` endpoint. This chore will implement a robust connection system with graceful error handling to ensure the application can always launch.

## 2. Functional Requirements (FR)

- **FR-C3.1: Add `JIRA_SERVER_URL`:** The application must read the `JIRA_SERVER_URL` from the `.env` file. The `env.example` must be updated to include it.
- **FR-C3.2: Implement Graceful Schema Handling (CRITICAL):** The schema-fetching logic that calls the `/issue/createmeta` endpoint must be wrapped in a `try...except` block.
- **FR-C3.3:** If the schema fetch fails for any reason (401, 403, timeout, etc.), the application must **not crash**. It must log a clear warning (`[WARNING] Could not fetch project schema, an API gateway may be blocking the request. Proceeding in basic mode.`) and successfully launch in a "basic mode."
- **FR-C3.4:** In "basic mode," the application must rely only on a hardcoded list of standard, universally available Jira fields.

## 3. Acceptance Criteria
The application successfully launches and enters a usable "basic mode" even when the `/issue/createmeta` API call fails, allowing a user to perform queries against standard Jira fields.
