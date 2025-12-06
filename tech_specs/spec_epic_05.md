# Technical Specification: EPIC-05 - Environment-Aware, Multi-Method Authentication

- **Author:** Lead_Architect
- **Status:** Proposed
- **Version:** 1.0
- **Related Epic:** EPIC-05

---

## 1. Overview & Goals

### 1.1. The Problem
The current `Jira_AI_Toolkit` has a hardcoded authentication method tailored for Jira Cloud (user email + API token). This creates a critical failure when connecting to different Jira environments, specifically the Director's Jira Server instance, which requires a Personal Access Token (PAT). The application fails to launch if the `.env` file is not configured for the single, hardcoded method, making it brittle and not environment-agnostic.

### 1.2. The Objective
This specification outlines an architectural refactoring to make the authentication system flexible, environment-aware, and secure. The system will dynamically adapt its authentication strategy based on configuration, supporting both Jira Cloud and Jira Server instances without code changes.

### 1.3. Acceptance Criteria
- The application MUST support two distinct authentication methods:
    1.  **`cloud`:** User Email & API Token.
    2.  **`server`:** Personal Access Token (PAT).
- The desired authentication method MUST be selectable via a single, clear environment variable (`JIRA_AUTH_METHOD`).
- The `JiraClient` MUST construct the correct authentication headers based on the selected method.
- The application MUST raise a clear `ConfigurationError` at startup if the necessary credentials for the selected auth method are missing.
- All sensitive information (API tokens, PATs) MUST be loaded from environment variables, never hardcoded.

---

## 2. Proposed Architecture

The core of this design is to introduce a strategy pattern within the `JiraClient` that is configured at application startup. The configuration loading process will be enhanced to validate the presence of required variables based on the chosen authentication method.

### 2.1. Configuration (`src/config.py`)
The `AppConfig` dataclass will be updated to manage the new authentication settings. We will introduce a new required field, `jira_auth_method`, and an optional field for the PAT.

```python
# src/config.py (Proposed Changes)

@dataclass
class AppConfig:
    # ... existing fields ...
    jira_auth_method: str  # New: 'cloud' or 'server'
    jira_pat: Optional[str] = None # New: Personal Access Token

def load_config() -> AppConfig:
    # ... existing load logic ...

    config = AppConfig(
        # ... existing assignments ...
        jira_auth_method=os.getenv("JIRA_AUTH_METHOD"),
        jira_pat=os.getenv("JIRA_PAT")
    )

    # Add validation logic
    if config.jira_auth_method not in ['cloud', 'server']:
        raise ConfigurationError("JIRA_AUTH_METHOD must be 'cloud' or 'server'.")
    if config.jira_auth_method == 'cloud' and not (config.jira_user_email and config.jira_api_token):
        raise ConfigurationError("For 'cloud' auth, JIRA_USER_EMAIL and JIRA_API_TOKEN are required.")
    if config.jira_auth_method == 'server' and not config.jira_pat:
        raise ConfigurationError("For 'server' auth, JIRA_PAT is required.")

    return config
```

### 2.2. Jira Client (`src/jira_client.py`)
The `JiraClient` will be modified to handle the authentication strategy selection in its constructor. The `_make_request` method will then use the configured authentication headers for all subsequent API calls.

```python
# src/jira_client.py (Proposed Changes)

class JiraClient:
    def __init__(self, config: AppConfig):
        self.config = config
        self.session = requests.Session()
        self._set_auth_strategy()

    def _set_auth_strategy(self):
        """Sets the authentication headers based on the configured method."""
        if self.config.jira_auth_method == 'cloud':
            # Basic Auth with email and API token
            auth_token = f"{self.config.jira_user_email}:{self.config.jira_api_token}".encode("utf-8")
            self.session.headers["Authorization"] = f"Basic {base64.b64encode(auth_token).decode('utf-8')}"
        elif self.config.jira_auth_method == 'server':
            # Bearer Token for Personal Access Token (PAT)
            self.session.headers["Authorization"] = f"Bearer {self.config.jira_pat}"

        self.session.headers["Content-Type"] = "application/json"

    def _make_request(self, method: str, endpoint: str, **kwargs) -> dict:
        # This method no longer needs to handle auth directly.
        # It will use the pre-configured self.session.
        url = f"{self.config.jira_url}/rest/api/2/{endpoint}"
        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise JiraAPIError(f"Failed to connect to Jira: {e}")

    # ... other methods remain the same ...
```

---

## 3. Authentication & Security Analysis (Proactive Security Mandate)

This section addresses the mandatory security requirements for handling credentials.

-   **Credential Storage:** All sensitive credentials (API Tokens, PATs) **MUST NOT** be stored in source code, configuration files, or any other version-controlled asset. They must only be loaded from the environment (e.g., a `.env` file ignored by git, or system-level environment variables).
-   **Authentication Methods:**
    -   **Jira Cloud (Basic Auth):** This method uses a base64-encoded string of `user_email:api_token`. While standard, it is critical that the underlying connection is always over HTTPS to prevent token interception. Our implementation will rely on the `requests` library, which performs necessary TLS verification by default.
    -   **Jira Server (Bearer Token):** This method uses a Personal Access Token (PAT) in an `Authorization: Bearer <token>` header. This is a more modern and secure approach, as the token is not tied to a user's primary credentials and can be issued with specific scopes and expiry dates.
-   **Error Handling:** The explicit validation in `load_config` prevents the application from running in a misconfigured state, reducing the risk of accidental credential exposure or vague runtime errors.

---

## 4. Testing Strategy

The `Jira_Engineer` must implement unit tests to verify the new authentication logic.

-   **Configuration Tests (`tests/test_config.py`):**
    -   Test that `load_config` raises `ConfigurationError` if `JIRA_AUTH_METHOD` is missing or invalid.
    -   Test that `load_config` raises `ConfigurationError` if `JIRA_AUTH_METHOD` is `cloud` but `JIRA_USER_EMAIL` or `JIRA_API_TOKEN` is missing.
    -   Test that `load_config` raises `ConfigurationError` if `JIRA_AUTH_METHOD` is `server` but `JIRA_PAT` is missing.
-   **Jira Client Tests (`tests/test_jira_client.py`):**
    -   Write a test to verify that when `jira_auth_method` is `cloud`, the `JiraClient` instance correctly sets the `Authorization` header to the `Basic ...` base64-encoded value.
    -   Write a test to verify that when `jira_auth_method` is `server`, the `JiraClient` instance correctly sets the `Authorization` header to `Bearer ...` with the PAT.
    -   Existing tests for `_make_request` should be reviewed to ensure they function correctly with the new pre-configured session object.
