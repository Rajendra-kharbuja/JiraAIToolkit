# Epic 04: Project-Agnostic Operation

- **ID:** 04
- **Status:** Planning
- **Priority:** Critical
- **Last Updated:** 2025-07-31

## 1. Description
This epic addresses a fundamental strategic pivot. The application will be refactored to remove the dependency on a single, pre-configured Jira project key. The tool must operate holistically across the entire Jira instance, with the project scope being determined exclusively by the user's natural language query at runtime. This enables multi-project queries and true holistic analysis.

## 2. User Stories

- **As a user,** I want to run the application without having to configure a specific project key beforehand.
- **As a power user,** I want to ask questions that span multiple projects (e.g., "show me all open epics in the PHOENIX and VULCAN projects") and get a consolidated result.
- **As a team lead,** I want to analyze dependencies between my team's project and another team's project to identify blockers.
- **As a user,** if my query does not specify a project, I expect the search to run across all projects I have permission to see.

## 3. Functional Requirements (FR)

- **FR-4.1:** The `JIRA_PROJECT_KEY` environment variable must be made **optional**. The application must start and operate correctly even if it is not set.
- **FR-4.2:** The NLP translation component must be updated. When a user's query does **not** contain a project specifier, the generated JQL must **not** include a `project = "..."` clause.
- **FR-4.3:** The NLP component must be explicitly enhanced to recognize and correctly parse queries that involve multiple projects, generating JQL with the `project in (...)` syntax.
- **FR-4.4:** The core application logic must be reviewed and updated to ensure all functions (e.g., data processing, session state) can handle data coming from multiple projects simultaneously.

## 4. Acceptance Criteria
The application is considered compliant with this epic when a user can successfully launch the tool without setting `JIRA_PROJECT_KEY` and execute a query like "show me bugs in PHOENIX, VULCAN" to retrieve issues from both projects.
