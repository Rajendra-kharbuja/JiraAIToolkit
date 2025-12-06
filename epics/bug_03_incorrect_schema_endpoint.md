# Bug 03: Application uses incorrect API endpoint to fetch project metadata

- **ID:** Bug-03
- **Status:** Open
- **Priority:** Blocker

## 1. Description
The application fails at startup because it uses the `/issue/createmeta` endpoint to fetch project schema information. On our target Jira Server instance, this call fails with an "Issue Does Not Exist" error, indicating this is the wrong endpoint for our needs. This must be replaced with a more direct and compatible API call.

## 2. Technical Requirements

- **TR-1: Refactor Schema Fetching:** The `get_simplified_schema()` function in `src/jira_client.py` must be completely refactored.
- **TR-2: Use Correct Endpoint:** The function must now get project details by calling the `/rest/api/2/project/{projectKey}` endpoint. This endpoint returns all issue types, components, and other metadata associated with a project.
- **TR-3: Graceful Failure:** The function must still handle errors gracefully. If the call to the `/project/{projectKey}` endpoint fails for any reason (e.g., the project truly doesn't exist, or a `403 Forbidden` error), the application must not crash. It should log a clear warning and proceed in "basic mode" as previously designed.

## 3. Acceptance Criteria
The application, when launched with a valid project key in the `.env` file, successfully calls the `/project/{projectKey}` endpoint, loads the schema, and enters the main interactive loop without errors or warnings.
