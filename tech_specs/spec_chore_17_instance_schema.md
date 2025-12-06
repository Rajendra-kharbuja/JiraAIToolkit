# Technical Specification: CHORE-17 - Instance-Level Schema Architecture

**Author:** Lead_Architect
**Date:** 2025-08-15
**Status:** Proposed

## 1. Overview

This document outlines the technical design for a comprehensive, instance-level Jira schema. The current architecture, which relies on a single-project schema, is insufficient for the project's strategic goal of handling complex, cross-project, and multi-step queries.

The proposed schema will serve as a foundational "map" of the entire Jira instance. This map will empower a future AI planning agent to reason about entities, their relationships, and their capabilities across all projects, enabling it to construct sequences of JQL queries to answer procedural user requests (e.g., "Find all the bugs in Project A that are blocked by unfinished stories in Project B").

---

## 2. API Strategy

To build the instance schema, the `JiraClient` will execute a sequence of API calls to gather all necessary metadata. The strategy is designed to be as efficient as possible, minimizing the number of required HTTP requests.

The following REST API endpoints will be called in order:

1.  **Fetch All Issue Link Types:**
    -   **Endpoint:** `GET /rest/api/2/issueLinkType`
    -   **Purpose:** To retrieve the complete list of how issues can be related to one another (e.g., "Blocks", "Relates to", "Clones"). This is critical for understanding dependencies between issues.

2.  **Fetch All Projects:**
    -   **Endpoint:** `GET /rest/api/2/project`
    -   **Purpose:** To get a list of all projects in the Jira instance, including their keys, names, and IDs.

3.  **Fetch All Fields:**
    -   **Endpoint:** `GET /rest/api/2/field`
    -   **Purpose:** To get a list of all available fields, including standard and custom fields, with their unique IDs and names.

4.  **Fetch All Issue Types (with Field Schema per Project):**
    -   **Endpoint:** `GET /rest/api/2/issue/createmeta`
    -   **Parameters:** `projectKeys=<PROJECT_KEY_1>,<PROJECT_KEY_2>,...` & `expand=projects.issuetypes.fields`
    -   **Purpose:** This is the most critical and efficient call. Instead of fetching issue types and then separately determining their field availability for each project, this single call retrieves all projects, the issue types available within them, and the specific fields applicable to each issue type in that project context. This provides the detailed, project-specific part of our schema map.

5.  **Fetch All Statuses:**
    -   **Endpoint:** `GET /rest/api/2/status`
    -   **Purpose:** To get a global list of all possible statuses (e.g., "To Do", "In Progress", "Done").

6.  **Fetch All Priorities:**
    -   **Endpoint:** `GET /rest/api/2/priority`
    -   **Purpose:** To get a global list of all possible priorities (e.g., "High", "Medium", "Low").

---

## 3. Data Model: The Instance Schema

The collected API data will be aggregated into a single, coherent dictionary. This "instance schema" object will be structured as follows to be easily consumable by the AI planner.

```json
{
  "fields": {
    "customfield_10010": "Story Points",
    "summary": "Summary",
    "assignee": "Assignee"
  },
  "statuses": {
    "10000": "To Do",
    "3": "In Progress",
    "10001": "Done"
  },
  "priorities": {
    "1": "Highest",
    "3": "Medium"
  },
  "issue_link_types": {
    "Blocks": {
      "inward": "is blocked by",
      "outward": "blocks"
    },
    "Relates": {
      "inward": "relates to",
      "outward": "relates to"
    }
  },
  "projects": {
    "PROJA": {
      "name": "Project A",
      "issue_types": {
        "Bug": {
          "description": "A problem which impairs or prevents the functions of the product.",
          "fields": ["summary", "assignee", "reporter", "priority", "status", "customfield_10020"]
        },
        "Story": {
          "description": "A user story.",
          "fields": ["summary", "assignee", "status", "customfield_10010"]
        }
      }
    },
    "PROJB": {
      "name": "Project B",
      "issue_types": {
        "Task": {
          "description": "A task that needs to be done.",
          "fields": ["summary", "assignee", "status", "priority"]
        },
        "Story": {
          "description": "A user story.",
          "fields": ["summary", "assignee", "status", "customfield_10010"]
        }
      }
    }
  }
}
```

**Design Rationale:**

-   **Normalized Global Lists:** `fields`, `statuses`, `priorities`, and `issue_link_types` are stored globally with their IDs/names as keys. This avoids duplication and provides a single source of truth.
-   **Project-Centric View:** The `projects` dictionary is the main entry point for contextual reasoning. The AI can look up a project by its key (`PROJA`).
-   **Contextual Issue Types:** Inside each project, `issue_types` defines which types are available and, crucially, which `fields` are applicable to that specific issue type within that project. This allows the AI to know that it can query for "Story Points" (`customfield_10010`) on a "Story" in "PROJA", but not on a "Task" in "PROJB".
-   **Link Semantics:** `issue_link_types` explicitly defines the semantics of relationships (e.g., a "Blocks" link has a direction). This is essential for the AI to build dependency-based queries.

---

## 4. Function Signature

The new method will be added to the `JiraClient` class in `src/jira_client.py`.

```python
# In src/jira_client.py

class JiraClient:
    # ... existing methods ...

    def get_instance_schema(self) -> dict:
        """
        Builds a comprehensive schema of the entire Jira instance.

        This method executes a series of API calls to gather metadata about
        all projects, issue types, fields, statuses, priorities, and
        issue link types. It then assembles this information into a
        structured dictionary that can be used by an AI planner to
        construct complex, cross-project JQL queries.

        Returns:
            A dictionary representing the complete instance schema.

        Raises:
            JiraAPIError: If any of the underlying API calls fail.
        """
        pass
```

---

## 5. Future-Proofing Statement

This instance-level schema design directly supports the development of a multi-step AI query planner by providing a complete and structured world model.

1.  **Pathfinding:** With a full map of all projects and, critically, the `issue_link_types`, the AI can identify potential paths between issues across the entire instance. It can reason that an issue in `PROJA` can be linked to an issue in `PROJB` via a "blocks" relationship.
2.  **Tool Selection:** The schema allows the AI to know what "tools" (fields, issue types, statuses) are available for any given project. This prevents the AI from "hallucinating" JQL with invalid fields for a specific context, making its plans more reliable.
3.  **Stateful Planning:** A planner can use this schema to formulate a sequence of actions. For example:
    -   **Step 1:** "The user mentioned 'unfinished stories' in Project B. According to the schema, the statuses for 'Story' in 'PROJB' are 'To Do', 'In Progress', and 'Done'. I will query for stories in `PROJB` where `status` is not 'Done'."
    -   **Step 2:** "The user wants bugs in Project A that are 'blocked by' these stories. The schema confirms a 'Blocks' link type exists. I will take the keys from Step 1 and construct a second query: `project = PROJA AND issueType = Bug AND issue in linkedIssues(...)`."

This design transforms the AI from a simple translator into an agent that can intelligently navigate the Jira environment and execute a logical plan.
