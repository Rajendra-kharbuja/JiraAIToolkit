# Technical Specification: CHORE-25 - Configurable AI Timeout

- **Author:** Lead_Systems_Architect
- **Status:** Proposed
- **Date:** 2025-08-27
- **Associated Epic:** CHORE-25

---

## 1. Overview & Rationale

This document outlines the architectural changes required to introduce a configurable timeout for all AI provider API calls. The current implementation has hardcoded timeout values, which leads to critical application failures when using services like Ollama that may have a "cold start" delay.

By making the timeout configurable, we provide users with the flexibility to adapt the application to their specific AI provider's performance characteristics, thereby preventing crashes and improving overall usability.

## 2. Technical Design

The solution involves introducing a new configuration parameter, `AI_TIMEOUT`, and propagating it through the application to the point where the AI API call is made.

### 2.1. Configuration Layer (`.env` and `src/config.py`)

1.  **`env.example`:**
    -   A new optional parameter, `AI_TIMEOUT`, will be added to the "AI CONFIGURATION" section.
    -   It will be documented with a clear explanation of its purpose and a recommended default value.
    -   `AI_TIMEOUT=60`

2.  **`src/config.py`:**
    -   The `AppConfig` dataclass will be updated to include a new field: `ai_timeout: int`.
    -   The `load_config` function will be modified to:
        -   Read the `AI_TIMEOUT` value from the environment variables.
        -   Use a default value of `30` seconds if the variable is not set.
        -   Convert the value to an integer and perform basic validation to ensure it's a positive number.

### 2.2. NLP Layer (`src/nlp.py`)

The `litellm.completion()` calls are the primary targets for this change.

1.  **`test_ai_connection(config: AppConfig)` function:**
    -   The hardcoded `timeout=15.0` will be replaced with `timeout=float(config.ai_timeout)`.

2.  **`get_ai_translation(...)` function:**
    -   The hardcoded `timeout=30.0` will be replaced with `timeout=float(config.ai_timeout)`.

## 3. Implementation Plan

1.  **Modify `env.example`:** Add the `AI_TIMEOUT` variable with comments.
2.  **Modify `src/config.py`:**
    -   Add `ai_timeout: int` to the `AppConfig` dataclass.
    -   Update `load_config` to load, default, and validate the new variable.
3.  **Modify `src/nlp.py`:**
    -   Update the `litellm.completion` call in `test_ai_connection` to use `config.ai_timeout`.
    -   Update the `litellm.completion` call in `get_ai_translation` to use `config.ai_timeout`.
4.  **Testing:** A new unit test will be required in `tests/test_config.py` to verify that `AI_TIMEOUT` is loaded correctly, with and without a value present in the environment.

## 4. Proactive Security Mandate

This change does not introduce any new external integrations or handle sensitive data. Therefore, no specific security analysis is required for this chore. The existing security posture of the application remains unchanged.
