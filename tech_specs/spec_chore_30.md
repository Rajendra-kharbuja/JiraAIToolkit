# Technical Specification: CHORE-30 - Definitive Schema Discovery Architecture

- **Author:** Lead_Systems_Architect
- **Status:** Proposed
- **Date:** 2025-08-27
- **Associated Epic:** CHORE-30

---

## 1. Overview & Rationale

This document specifies the definitive and final architectural redesign of the `get_instance_schema` method in `src/jira_client.py`. Previous attempts to solve schema discovery issues focused on scalability workarounds (batching) for the `/issue/createmeta` endpoint. Root cause analysis has determined that `/issue/createmeta` is the incorrect endpoint for discovering a project's available issue types and fields, leading to `404` errors in certain Jira Server environments.

This new architecture abandons the flawed endpoint entirely. It is based on the correct, official, and more direct Jira REST API endpoints for project discovery, ensuring a robust, scalable, and correct implementation. This design is not an iteration; it is a full replacement of the previous logic.

## 2. Technical Design

The new architecture is based on a two-stage query process that is inherently scalable and uses the correct API resources.

### 2.1. Endpoint Selection Analysis

The `/issue/createmeta` endpoint will no longer be used for project schema discovery. The correct and authoritative endpoints are:
1.  `GET /rest/api/2/project`: To retrieve a list of all projects on the instance.
2.  `GET /rest/api/2/project/{projectIdOrKey}?expand=issuetypes.fields`: To retrieve the detailed configuration for a single project, including its issue types and their respective fields.

### 2.2. New Control Flow & Data Aggregation

The `get_instance_schema` method will be re-architected to replace the existing "Step 4" entirely. The new logic shall be as follows:

1.  **Initial Steps (Largely Unchanged):** The logic for fetching `fields`, `statuses`, `priorities`, and `issue_link_types` is sound and will remain. The initial call to `GET /rest/api/2/project` to get all project keys also remains as the first step.

2.  **Project Schema Iteration (New Core Logic):**
    -   Initialize an empty dictionary, `aggregated_projects = {}`, to store the results.
    -   Iterate through the list of project summaries fetched in the initial step.
    -   **For each project in the list:**
        a.  Make a dedicated API call to `GET /rest/api/2/project/{project_key}?expand=issuetypes.fields`.
        b.  Parse the JSON response from this call. The response will be a single project object.
        c.  From the project object, extract the `key` and `name`.
        d.  Extract the `issueTypes` array from the project object.
        e.  Process this `issueTypes` array to build the required nested structure for the final schema. The logic must be as follows:
            ```python
            # Pseudocode for processing the response of the detailed project call
            project_key = response['key']
            project_name = response['name']
            issue_types_dict = {}
            for issue_type in response.get('issueTypes', []):
                issue_type_name = issue_type['name']
                issue_types_dict[issue_type_name] = {
                    "description": issue_type.get("description", ""),
                    "fields": list(issue_type.get("fields", {}).keys()),
                }

            aggregated_projects[project_key] = {
                "name": project_name,
                "issue_types": issue_types_dict,
            }
            ```
    -   After the loop completes, the `aggregated_projects` dictionary will contain the complete and correct project schema information.

3.  **Error Handling:** The mandate from previous designs remains critical. If any single API call to `GET /rest/api/2/project/{project_key}` fails, the entire `get_instance_schema` operation **must** be aborted immediately. It shall raise a `JiraAPIError`, preventing the return of a partial and dangerously misleading schema.

### 2.3. Configuration Impact (Deprecation)

The previous workaround for the incorrect endpoint, `JIRA_SCHEMA_BATCH_SIZE`, is now architecturally obsolete. This iterative, per-project approach does not require batching.

-   The `JIRA_SCHEMA_BATCH_SIZE` parameter **must be removed** from `env.example`.
-   The `jira_schema_batch_size` field **must be removed** from the `AppConfig` dataclass in `src/config.py`.
-   The corresponding loading and validation logic **must be removed** from the `load_config` function.

## 3. Implementation Plan

1.  **Modify `src/config.py` and `env.example`:**
    -   Remove all traces of the `JIRA_SCHEMA_BATCH_SIZE` configuration parameter.
2.  **Modify `src/jira_client.py`:**
    -   Completely replace the logic in `get_instance_schema` for fetching project metadata (the old "Step 4") with the new iterative control flow described in section 2.2.
3.  **Modify `tests/`:**
    -   Remove the unit test for `JIRA_SCHEMA_BATCH_SIZE` from `tests/test_config.py`.
    -   Update `tests/test_jira_client.py` to reflect the new N+1 API call pattern. The tests must mock the initial `GET /project` call, followed by a series of mocked calls to `GET /project/{key}` for each project, and assert that the final aggregated schema is constructed correctly.
    -   The test for error handling must be updated to ensure a failure on any of the *individual* project detail calls causes the entire function to fail.

## 4. Proactive Security Mandate

This architectural change corrects the usage of existing, authenticated API endpoints. It does not introduce new libraries, change authentication mechanisms, or alter the nature of the data being handled. The security posture of the application remains unchanged.
