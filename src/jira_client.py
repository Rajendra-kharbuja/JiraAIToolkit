"""
Provides a client for interacting with the Jira REST API.
"""

import requests
from requests.auth import HTTPBasicAuth
from .config import AppConfig

class JiraClient:
    """A client for interacting with the Jira REST API."""

    def __init__(self, config: AppConfig):
        """Initializes the JiraClient."""
        self.config = config
        self.auth = HTTPBasicAuth(config.jira_user_email, config.jira_api_token)
        self.headers = {"Accept": "application/json", "Content-Type": "application/json"}

    def _make_request(self, url: str, method: str = "GET", **kwargs) -> dict | None:
        """Private helper for making authenticated API requests."""
        try:
            response = requests.request(
                method,
                url,
                headers=self.headers,
                auth=self.auth,
                timeout=30,
                **kwargs
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error making request to {url}: {e}")
            return None

    def get_simplified_schema(self) -> dict:
        """
        Retrieves and simplifies the issue creation metadata for the configured project.
        """
        meta_url = (f"{self.config.jira_base_url}/rest/api/2/issue/createmeta?"
                    f"projectKeys={self.config.jira_project_key}&expand=projects.issuetypes.fields")

        raw_schema = self._make_request(meta_url)
        if not raw_schema or not raw_schema.get("projects"):
            return {}

        simplified_schema = {"fields": {}}
        project_meta = raw_schema["projects"][0]
        for issuetype in project_meta.get("issuetypes", []):
            for field_id, field_meta in issuetype.get("fields", {}).items():
                field_name = field_meta.get("name")
                if field_name not in simplified_schema["fields"]:
                    simplified_schema["fields"][field_name] = {
                        "type": field_meta.get("schema", {}).get("type"),
                        "allowed_values": [v.get("name") for v in field_meta.get("allowedValues", [])] or None
                    }
        return simplified_schema

    def execute_jql(self, jql_string: str) -> list[dict]:
        """
        Executes a JQL query against the Jira instance, handling pagination.
        Returns an empty list if the API call fails for any reason.
        """
        search_url = f"{self.config.jira_base_url}/rest/api/2/search"
        all_issues = []
        start_at = 0
        max_results = 100

        while True:
            payload = {
                "jql": jql_string,
                "fields": ["summary", "status", "assignee"],
                "maxResults": max_results,
                "startAt": start_at
            }
            
            response_data = self._make_request(search_url, method="POST", json=payload)
            
            # On API error or invalid response, return an empty list as per review feedback
            if not response_data or "issues" not in response_data:
                return []

            issues = response_data.get("issues", [])
            all_issues.extend(issues)

            total = response_data.get("total", 0)
            if len(all_issues) >= total:
                break
            
            start_at += len(issues)

        simplified_issues = []
        for issue in all_issues:
            fields = issue.get("fields", {})
            assignee_info = fields.get("assignee")
            simplified_issues.append({
                "key": issue.get("key"),
                "summary": fields.get("summary"),
                "status": fields.get("status", {}).get("name"),
                "assignee": assignee_info.get("displayName") if assignee_info else "Unassigned"
            })
        return simplified_issues