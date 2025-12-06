Chore 05: System Integration and Process Hardening
ID: Chore-05
Status: Planning
Priority: Blocker
1. Description
The application and our development process are fundamentally unstable. This chore will fix all known bugs and harden the development process to prevent configuration conflicts between the user environment and the agent development environment. The goal is a truly stable and usable application.
2. Process Requirements (MANDATORY)
PR-1: Agent-Specific Configuration:
For all future tasks, you will perform your validation using a dedicated .env.dev file.
You are forbidden from modifying the env.example file unless the task explicitly requires adding a new variable.
The .env.dev file must be added to .gitignore.
PR-2: Pre-Flight Checks:
The application startup sequence in src/main.py must be refactored to perform a "pre-flight check" as its very first action.
This check will attempt a simple connection to both the Jira Server (/rest/api/2/myself) and the AI Provider.
If either connection fails, the application must terminate immediately with a clear, fatal error message that includes the URL it tried to connect to, helping the user debug their local .env file. The concept of "basic mode" is deprecated.
3. Technical Requirements
TR-1: Jira Client: Ensure the client exclusively uses the JIRA_SERVER_URL for all API calls.
TR-2: NLP Client: Ensure the litellm call is structured correctly with the provider and api_base parameters.
4. Acceptance Criteria
The development process is updated to use .env.dev.
The application performs a pre-flight check on launch and exits with a clear error on failure.
When configured correctly with a user's .env file, the application launches and successfully performs an end-to-end translation of a natural language query to JQL.
