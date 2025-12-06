# Technical Specification: CHORE-28 - Scalable Schema Discovery

- **Author:** Lead_Systems_Architect
- **Status:** Proposed
- **Date:** 2025-08-27
- **Associated Epic:** CHORE-28

---

## 1. Overview & Rationale

This document specifies the architectural redesign of the `get_instance_schema` method in `src/jira_client.py`. The current implementation fetches metadata for all projects in a single API call. This approach is not scalable and results in a `404 Not Found` error on Jira instances with a large number of projects, as the generated URL for the API request exceeds the server's maximum length limit.

The new architecture will implement a batching (or "chunking") strategy to ensure the schema discovery process is robust, scalable, and can operate on Jira instances of any size.

## 2. Technical Design

The core of the solution is to break down the single, large API request in the `get_instance_schema` method into multiple, smaller requests that are executed iteratively. The results from each request will be aggregated to build the final, complete schema object.

### 2.1. Configuration Layer (`.env` and `src/config.py`)

To allow for environment-specific tuning, a new configuration parameter will be introduced.

1.  **`env.example`:**
    -   A new optional parameter, `JIRA_SCHEMA_BATCH_SIZE`, will be added.
    -   It will be documented to explain its purpose: controlling the number of projects to query per API call during schema discovery.
    -   A safe default value will be recommended.
    -   `JIRA_SCHEMA_BATCH_SIZE=50`

2.  **`src/config.py`:**
    -   The `AppConfig` dataclass will be updated to include a new field: `jira_schema_batch_size: int`.
    -   The `load_config` function will be modified to:
        -   Read the `JIRA_SCHEMA_BATCH_SIZE` value from the environment variables.
        -   Use a default value of `50` if the variable is not set.
        -   Convert the value to an integer and validate that it is a positive number.

### 2.2. Jira Client Layer (`src/jira_client.py`)

The `get_instance_schema` method will be re-architected as follows:

1.  **Initial Steps (Unchanged):** Steps 1, 2, 3, 5, and 6, which fetch link types, all project keys, all fields, statuses, and priorities, are independent of the number of projects and will remain as they are.

2.  **Step 4 (Rearchitected): `createmeta` Fetching**
    -   The current implementation of Step 4 will be replaced entirely.
    -   **Batching:** The `project_keys` list (from Step 2) will be divided into smaller lists ("batches" or "chunks"). The size of each batch will be determined by `config.jira_schema_batch_size`.
    -   **Iteration:** The code will loop through each batch of project keys.
    -   **API Calls:** Inside the loop, a single call to the `/rest/api/2/issue/createmeta` endpoint will be made for *each batch*. The `projectKeys` parameter will now contain a much smaller, manageable list of keys.
    -   **Result Aggregation:**
        -   An empty dictionary, `aggregated_projects = {}`, will be initialized before the loop begins.
        -   After each successful API call, the `projects` list from the response will be processed. The data for each project in the batch will be merged into the `aggregated_projects` dictionary.
    -   **Error Handling:**
        -   Each API call within the loop must be robust.
        -   If any single batch request fails (e.g., due to a network error or a 500 server error), the entire `get_instance_schema` operation must fail immediately. It shall raise a `JiraAPIError` or `ConnectionError`, clearly indicating that the schema discovery failed and could not be completed. Returning a partial schema is strictly forbidden, as it would provide incomplete context to the AI and lead to incorrect behavior.

3.  **Final Assembly:** The final `projects` object in the returned schema will be the `aggregated_projects` dictionary.

## 3. Implementation Plan

1.  **Modify `env.example`:** Add the `JIRA_SCHEMA_BATCH_SIZE` variable with comments.
2.  **Modify `src/config.py`:**
    -   Add `jira_schema_batch_size: int` to the `AppConfig` dataclass.
    -   Update `load_config` to handle the new variable (load, default, validate).
3.  **Modify `src/jira_client.py`:**
    -   In `get_instance_schema`, locate the section labeled "Step 4: Fetch createmeta for all projects".
    -   Replace this section with the new batching, iteration, and aggregation logic as described in section 2.2 of this document.
4.  **Testing:**
    -   Add a unit test to `tests/test_config.py` to verify the `JIRA_SCHEMA_BATCH_SIZE` configuration loading.
    -   Modify `tests/test_jira_client.py` to mock the new iterative API calls and ensure the aggregation logic correctly builds the final schema object. The test should also verify that a failure in one batch correctly raises an exception.

## 4. Proactive Security Mandate

This architectural change modifies the data retrieval pattern to be more robust but does not alter the authentication mechanism, introduce new external libraries, or change the nature of the data being handled. The security posture of the application remains unchanged.
