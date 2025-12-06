# Chore 06: Harden Environment Configuration Process

- **ID:** Chore-06
- **Status:** Planning
- **Priority:** Blocker

## 1. Description
There is a critical flaw in our development process. The user's local `.env` file and the agent's development environment are inconsistent, causing confusion and repeated failures. This chore will harden the configuration process to create a clear, inviolable separation between the user's environment and the agent's testing environment.

## 2. Process Requirements (MANDATORY)

- **PR-1: Agent-Specific Configuration File:**
  - The application logic in `src/config.py` must be refactored. It should first look for a file named `.env.dev`. If this file exists, it will be used for all configuration.
  - If `.env.dev` does **not** exist, the application will then look for the standard `.env` file.
  - This logic ensures that if an agent creates a `.env.dev` file for its own testing (e.g., with `host.docker.internal`), it will **never** interfere with or depend on the user's `.env` file.

- **PR-2: Formalize `env.example` as the User Template:**
  - The `env.example` file is the sacred template for the **human user's `.env` file**. Agents are forbidden from modifying this file unless the task explicitly requires adding a new variable.

- **PR-3: Update `.gitignore`:**
  - Both `.env` and `.env.dev` must be added to the `.gitignore` file.

## 3. Agent's Code of Conduct Update (Implicit)
- All agents, when performing validation, will now be required to create and use their own `.env.dev` file and must not touch the user's `.env` or `env.example` files.

## 4. Acceptance Criteria
- The application's configuration logic correctly prioritizes `.env.dev` over `.env`.
- An agent can run its tests using a temporary `.env.dev` file without affecting the user's configuration.
- The Director can run the application using their `.env` file without any interference.
