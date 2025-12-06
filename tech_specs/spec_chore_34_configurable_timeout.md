# Technical Specification: CHORE-34 - Configurable AI Provider Timeout

**Author:** Lead_Systems_Architect
**Status:** Approved

## 1. Overview

This specification details the necessary changes to introduce a configurable request timeout for all interactions with the AI provider via the `litellm` library. This addresses a critical flaw where a hardcoded or default timeout value causes connection errors in environments with slower network responses or longer model load times.

## 2. `config.py` Modifications

### 2.1. Add New Configuration Variable

In the `AppConfig` class, add a new attribute:

-   `ai_request_timeout`: An integer representing the timeout in seconds for AI provider requests.

### 2.2. Update `load_config` Function

Modify the `load_config` function to read the `AI_REQUEST_TIMEOUT` variable from the environment.

-   The value should be cast to an `int`.
-   A sensible default value of **120 seconds** must be provided if the environment variable is not set.

## 3. `nlp.py` Modifications

### 3.1. Update `get_ai_translation` Function

Locate the `litellm.completion` call within this function. You must add the `timeout` parameter to this call, passing the value from the `config.ai_request_timeout` attribute.

**Example:**
```python
# Inside get_ai_translation
response = litellm.completion(
    # ... existing parameters
    timeout=config.ai_request_timeout
)
```

### 3.2. Update `test_ai_connection` Function

Locate the `litellm.completion` call within this function. You must also add the `timeout` parameter to this call, passing the value from `config.ai_request_timeout`.

**Example:**
```python
# Inside test_ai_connection
litellm.completion(
    # ... existing parameters
    timeout=config.ai_request_timeout
)
```

## 4. `env.example` Update

Add the new `AI_REQUEST_TIMEOUT` variable to the `env.example` file to ensure it is properly documented for operators.

```
# env.example

# ... other variables

# Timeout for AI provider requests in seconds (e.g., 120)
AI_REQUEST_TIMEOUT=120
```

## 5. Acceptance Criteria

-   The application successfully uses the `AI_REQUEST_TIMEOUT` value from the environment configuration for all `litellm.completion` calls.
-   If the `AI_REQUEST_TIMEOUT` variable is not set, the application defaults to 120 seconds without error.
-   All existing tests continue to pass.
