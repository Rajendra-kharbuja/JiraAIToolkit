# Chore 01: Implement .env Configuration File

- **ID:** Chore-01
- **Status:** Planning
- **Priority:** High

## 1. Description
To improve usability and streamline the setup process, the application must be refactored to load its configuration from a `.env` file at the project root. This will replace the current, cumbersome method of manually exporting multiple environment variables before each run.

## 2. Functional Requirements (FR)

- **FR-C1.1:** The project must add `python-dotenv` as a dependency.
- **FR-C1.2:** The `src/config.py` module must be updated to automatically find and load variables from a `.env` file located in the project root upon application startup.
- **FR-C1.3:** A template file named `env.example` must be created in the project root. It must list all required and optional configuration variables.
- **FR-C1.4:** The `.env` filename must be added to the `.gitignore` file.

## 3. `env.example` Content
The `env.example` file should contain the following:
