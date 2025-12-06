# Chore 07: Golden Master Build

- **ID:** Chore-07
- **Status:** Planning
- **Priority:** BLOCKER - SUPERSEDES ALL OTHER TASKS

## 1. Description
The application is in a completely non-functional state due to critical, cascading integration failures. All previous bug fixes are considered failed. This chore is a final, all-encompassing effort to produce a "Golden Master" build that is verifiably functional from end-to-end.

## 2. MANDATORY REQUIREMENTS - The Definition of Done

### 2.1. Jira Server-First Connectivity (Unambiguous Logic)
- **Problem:** The app confuses Jira Cloud and Jira Server URLs.
- **Required Fix:**
  1. The `src/config.py` must be refactored. It must use a single, unambiguous variable: `JIRA_URL`.
  2. The `load_config()` must no longer require separate `base` and `server` URLs.
  3. The `jira_client.py` must use this `JIRA_URL` for all API calls, period.

### 2.2. Correct `litellm` Implementation (Final)
- **Problem:** The `litellm` call is still broken.
- **Required Fix:**
  1. The `src/nlp.py` module must be corrected, once and for all, to pass the `provider` and `api_base` as separate parameters to `litellm.completion()`. There will be no more debate on this.

### 2.3. Pre-Flight Checks (Mandatory)
- **Problem:** The app proceeds with broken connections.
- **Required Fix:**
  1. On startup, the app MUST successfully connect to the Jira `JIRA_URL` (`/myself` endpoint).
  2. On startup, the app MUST successfully connect to the AI Provider.
  3. If EITHER of these checks fails, the application MUST terminate immediately with a clear, fatal error message. The "basic mode" is a failed concept and must be removed.

## 3. The "Golden Master" Acceptance Test
The chore is not complete until the assigned engineer provides a final report that includes a **screen recording (video)** or an **unbroken, continuous console log** demonstrating the following sequence in a single run:
1. The application launches.
2. It successfully connects to both Jira and Ollama.
3. The user types a natural language query.
4. The application prints a valid JQL response.
5. The application correctly queries Jira with that JQL and prints the results.

This is a zero-tolerance task. The application must work.
