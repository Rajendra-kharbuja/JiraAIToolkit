# Epics & Tasks: Jira_AI_Toolkit

This ledger tracks the high-level workstreams for the project.

## IN PROGRESS

### CHORE-17: Architect and Implement Instance-Level Schema Discovery
- **Status:** IN PROGRESS
- **Description:** Design a new, instance-level schema architecture capable of supporting complex, cross-project, and procedural multi-step queries. This is the foundational work for the V2.0 vision.

## BACKLOG

### EPIC-04 (Formerly V2.0 Vision): Implement Multi-Step AI Execution Engine
- **Status:** BACKLOG
- **Description:** Re-architect the core application loop to support a "planner" AI. This engine will execute a sequence of JQL queries, using the results of one step to formulate the next, enabling complex, multi-project procedural queries.

## SHELVED / BLOCKED

### EPIC-03: Implement "Action Menu" Functionality
- **Status:** SHELVED
- **Description:** Implement the Analyze, Visualize, and Export actions. This work is temporarily shelved pending the critical re-architecture defined in CHORE-17.

## COMPLETED

### EPIC-02: Implement "JQL First" & "Data First" Entry Points
- **Status:** COMPLETED
- **Description:** Build the functionality for users to bypass NLP by providing a direct JQL query or uploading a local data file.

### EPIC-01: Implement "Natural Language First" Entry Point
- **Status:** COMPLETED
- **Description:** Create the core functionality for translating a user's natural language query into a valid JQL query string.

### CHORE-01_to_14: Golden Master Stabilization & Hardening
- **Status:** COMPLETED
- **Description:** A series of chores to debug, refactor, and stabilize the initial codebase into a production-ready foundation, including the implementation of automated quality gates.
