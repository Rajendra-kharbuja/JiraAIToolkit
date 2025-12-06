"""
Provides a client for interacting with the Jira REST API.
"""

import base64
import requests
from .config import AppConfig


class JiraAPIError(Exception):
    """Custom exception for Jira API errors."""

    pass


class JiraClient:
    """A client for interacting with the Jira REST API, using a persistent session."""

    def __init__(self, config: AppConfig):
        """
        Initializes the JiraClient and establishes a persistent session.
        """
        self.config = config
        self.session = requests.Session()
        self.session.headers["User-Agent"] = (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/126.0.0.0 Safari/537.36"
        )
        # Add the CSRF protection header required by Jira Server for POST requests
        self.session.headers["X-Atlassian-Token"] = "no-check"

        self._set_auth_strategy()

    def _set_auth_strategy(self):
        """Sets the authentication headers based on the configured method."""
        if self.config.jira_auth_method == "cloud":
            # Basic Auth with email and API token
            auth_token = (
                f"{self.config.jira_user_email}:{self.config.jira_api_token}".encode(
                    "utf-8"
                )
            )
            self.session.headers["Authorization"] = (
                f"Basic {base64.b64encode(auth_token).decode('utf-8')}"
            )
        elif self.config.jira_auth_method == "server":
            # Bearer Token for Personal Access Token (PAT)
            self.session.headers["Authorization"] = f"Bearer {self.config.jira_pat}"

        self.session.headers["Content-Type"] = "application/json"

    def test_connection(self) -> bool:
        """
        Tests the connection to Jira by fetching user information.
        """
        test_url = f"{self.config.jira_url}/rest/api/2/myself"
        try:
            self._make_request(test_url)
            return True
        except JiraAPIError:
            return False

    def _make_request(
        self, url: str, method: str = "GET", **kwargs
    ) -> dict | list | None:
        """
        Private helper for making API requests using the established session.
        The session handles authentication.
        """
        headers = {"Accept": "application/json"}
        if method in ["POST", "PUT", "PATCH"]:
            headers["Content-Type"] = "application/json"

        try:
            response = self.session.request(
                method, url, headers=headers, timeout=30, **kwargs
            )
            response.raise_for_status()
            if response.status_code == 204:  # No Content
                return None
            return response.json()
        except requests.exceptions.RequestException as e:
            error_message = f"Jira API request failed: {e}"
            if e.response is not None:
                error_message += f" | Status: {e.response.status_code}"
                error_message += f" | URL: {e.request.method} {e.request.url}"
                error_message += f" | Response: {e.response.text}"
            raise JiraAPIError(error_message) from e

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
            ConnectionError: If any of the underlying API calls fail.
        """
        # Step 1: Fetch all issue link types
        link_types_url = f"{self.config.jira_url}/rest/api/2/issueLinkType"
        link_types_data = self._make_request(link_types_url)
        issue_link_types = {
            link["name"]: {"inward": link["inward"], "outward": link["outward"]}
            for link in link_types_data.get("issueLinkTypes", [])
        }

        # Step 2: Fetch all projects
        projects_url = f"{self.config.jira_url}/rest/api/2/project"
        projects_data = self._make_request(projects_url)
        if not projects_data:
            raise ConnectionError("Failed to fetch projects.")
        # project_keys = [p["key"] for p in projects_data]  # noQa: E841

        # Step 3: Fetch all fields
        fields_url = f"{self.config.jira_url}/rest/api/2/field"
        fields_data = self._make_request(fields_url)
        fields = {field["id"]: field["name"] for field in fields_data}

        # Step 4: Fetch schema for each project individually
        aggregated_projects = {}
        for project_summary in projects_data:
            project_key = project_summary["key"]
            project_url = f"{self.config.jira_url}/rest/api/2/project/{project_key}"
            params = {"expand": "issueTypes.fields"}
            try:
                project_details = self._make_request(project_url, params=params)
                if not project_details:
                    continue

                issue_types_dict = {}
                for issue_type in project_details.get("issueTypes", []):
                    issue_type_name = issue_type["name"]
                    issue_types_dict[issue_type_name] = {
                        "description": issue_type.get("description", ""),
                        "fields": list(issue_type.get("fields", {}).keys()),
                    }

                aggregated_projects[project_key] = {
                    "name": project_details["name"],
                    "issue_types": issue_types_dict,
                }
            except JiraAPIError as e:
                raise JiraAPIError(
                    f"Failed to fetch schema details for project {project_key}. "
                    f"Error: {e}"
                ) from e

        projects = aggregated_projects

        # Step 5: Fetch all statuses
        statuses_url = f"{self.config.jira_url}/rest/api/2/status"
        statuses_data = self._make_request(statuses_url)
        statuses = {status["id"]: status["name"] for status in statuses_data}

        # Step 6: Fetch all priorities
        priorities_url = f"{self.config.jira_url}/rest/api/2/priority"
        priorities_data = self._make_request(priorities_url)
        priorities = {p["id"]: p["name"] for p in priorities_data}

        return {
            "fields": fields,
            "statuses": statuses,
            "priorities": priorities,
            "issue_link_types": issue_link_types,
            "projects": projects,
        }

    def execute_jql(self, jql_string: str) -> list[dict]:
        """
        Executes a JQL query against the Jira instance, handling pagination.
        """
        search_url = f"{self.config.jira_url}/rest/api/2/search"

        fields = ["summary", "status", "assignee"]
        start_at = 0
        max_results = 50
        all_issues = []

        while True:
            payload = {
                "jql": jql_string,
                "startAt": start_at,
                "maxResults": max_results,
                "fields": fields,
            }
            response_data = self._make_request(search_url, method="POST", json=payload)

            if not response_data or not response_data.get("issues"):
                break

            issues = response_data["issues"]
            all_issues.extend(issues)

            if len(issues) < max_results:
                break
            start_at += len(issues)

        simplified_issues = []
        for issue in all_issues:
            fields_data = issue.get("fields", {})
            assignee_data = fields_data.get("assignee")
            status_data = fields_data.get("status", {})

            simplified_issues.append(
                {
                    "key": issue.get("key"),
                    "summary": fields_data.get("summary"),
                    "status": status_data.get("name", "N/A") if status_data else "N/A",
                    "assignee": (
                        assignee_data.get("displayName", "Unassigned")
                        if assignee_data
                        else "Unassigned"
                    ),
                }
            )
        return simplified_issues


class JiraClientError(Exception):
    """Custom exception for JiraClient errors."""

    pass
