"""
Provides a client for interacting with the Jira REST API.
"""

import requests
from requests.auth import HTTPBasicAuth
from .config import AppConfig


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

        if self.config.jira_auth_method == "cloud":
            self.session.auth = HTTPBasicAuth(
                self.config.jira_user_email, self.config.jira_api_token
            )
        elif self.config.jira_auth_method == "server-session":
            self._login()
        elif self.config.jira_auth_method == "server-basic":
            # For basic auth, the credentials are sent with every request.
            self.session.auth = HTTPBasicAuth(
                self.config.jira_username, self.config.jira_password
            )

    def _login(self):
        """
        Establishes a session with Jira Server by authenticating.
        This is used for 'server-session' auth.
        """
        if not self.config.jira_username or not self.config.jira_password:
            raise ConnectionError(
                "Jira Server session authentication requires JIRA_USERNAME and "
                "JIRA_PASSWORD."
            )

        login_url = f"{self.config.jira_base_url}/rest/auth/1/session"
        login_payload = {
            "username": self.config.jira_username,
            "password": self.config.jira_password,
        }
        try:
            # The session object will store the cookie after this request.
            response = self.session.post(login_url, json=login_payload, timeout=10)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            # Add more context to the error message
            error_message = f"Jira session login failed: {e}"
            if e.response is not None:
                error_message += f" | Status: {e.response.status_code}"
                error_message += f" | Response: {e.response.text}"
            raise ConnectionError(error_message) from e

    def test_connection(self) -> bool:
        """
        Tests the connection to Jira by fetching user information.
        """
        test_url = f"{self.config.jira_base_url}/rest/api/2/myself"
        try:
            # For server-session, auth is handled by the session cookie.
            # For other methods, self.session.auth is used by _make_request.
            self._make_request(test_url)
            return True
        except ConnectionError:
            return False

    def _make_request(
        self, url: str, method: str = "GET", **kwargs
    ) -> dict | list | None:
        """
        Private helper for making API requests using the established session.
        The session handles authentication (cookie for session, basic for others).
        """
        headers = {"Accept": "application/json"}
        if method in ["POST", "PUT", "PATCH"]:
            headers["Content-Type"] = "application/json"

        try:
            # self.session.auth is used automatically by requests if it's set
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
            raise ConnectionError(error_message) from e

    def get_simplified_schema(self) -> dict:
        """
        Retrieves and simplifies project metadata. It uses a combination of
        the project and field APIs to build a schema that is compatible with
        older Jira Server versions.
        """
        # Step 1: Get project-specific information, including issue types
        project_url = (
            f"{self.config.jira_base_url}/rest/api/2/project/"
            f"{self.config.jira_project_key}"
        )
        project_data = self._make_request(project_url, params={"expand": "issueTypes"})
        if not project_data:
            raise ConnectionError(
                f"Failed to fetch data for project '{self.config.jira_project_key}'."
            )

        simplified_schema = {"fields": {}}

        # Extract issue types from the project data
        issue_types = [it["name"] for it in project_data.get("issueTypes", [])]
        if issue_types:
            simplified_schema["fields"]["Issue Type"] = {
                "allowed_values": sorted(issue_types)
            }

        # Step 2: Get all available fields from the Jira instance
        field_url = f"{self.config.jira_base_url}/rest/api/2/field"
        all_fields = self._make_request(field_url)
        if not all_fields:
            raise ConnectionError(
                "Failed to fetch the list of available fields from Jira."
            )

        # Step 3: Add a curated list of common, important fields to the schema
        # This is more reliable across Jira versions than relying on createmeta
        common_fields = {
            "Summary": {"type": "string"},
            "Assignee": {"type": "user"},
            "Reporter": {"type": "user"},
            "Status": {"type": "status"},
            "Priority": {"type": "priority"},
            "Description": {"type": "string"},
            "Labels": {"type": "array"},
            "Component/s": {"type": "array"},
            "Fix Version/s": {"type": "array"},
        }

        # Add the field to our schema if it exists in the instance's field list
        instance_field_names = {field["name"] for field in all_fields}
        for name, schema in common_fields.items():
            if name in instance_field_names:
                simplified_schema["fields"][name] = schema

        return simplified_schema

    def execute_jql(self, jql_string: str) -> list[dict]:
        """
        Executes a JQL query against the Jira instance, handling pagination.
        """
        search_url = f"{self.config.jira_base_url}/rest/api/2/search"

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
