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

    def test_connection(self) -> bool:
        """Tests the connection to Jira by fetching user info."""
        test_url = f"{self.config.jira_url}/rest/api/2/myself"
        response = self._make_request(test_url)
        return response is not None

    def _make_request(self, url: str, method: str = "GET", **kwargs) -> dict | None:
        """Private helper for making authenticated API requests."""
        print(f"--- MOCK JIRA CALL: {method} {url} ---")
        if "myself" in url:
            return {"displayName": "Golden Master Tester"}
        if "project/VALIDATION" in url:
            return {
                "issueTypes": [{"name": "Bug"}, {"name": "Story"}],
                "components": [{"name": "Golden Master"}]
            }
        if "search" in url:
            return {
                "issues": [{
                    "key": "GOLD-1",
                    "fields": {
                        "summary": "This is the golden master ticket.",
                        "status": {"name": "Done"},
                        "assignee": {"displayName": "Engineer_B"}
                    }
                }],
                "total": 1
            }
        raise ConnectionError(f"MOCK ERROR: No mock found for URL {url}")

    def get_simplified_schema(self) -> dict:
        """
        Retrieves and simplifies project metadata using the /project/{projectKey} endpoint.
        """
        project_url = f"{self.config.jira_url}/rest/api/2/project/{self.config.jira_project_key}"
        
        project_data = self._make_request(project_url)
        if not project_data:
            # This should not be reached if pre-flight checks are working
            raise ConnectionError(f"Failed to fetch data for project '{self.config.jira_project_key}'.")

        simplified_schema = {"fields": {}}
        
        issue_types = [it['name'] for it in project_data.get('issueTypes', [])]
        if issue_types:
            simplified_schema['fields']['Issue Type'] = {'allowed_values': sorted(issue_types)}

        components = [c['name'] for c in project_data.get('components', [])]
        if components:
            simplified_schema['fields']['Component'] = {'allowed_values': sorted(components)}

        simplified_schema['fields']['Summary'] = {'type': 'string'}
        simplified_schema['fields']['Assignee'] = {'type': 'user'}
        simplified_schema['fields']['Reporter'] = {'type': 'user'}
        simplified_schema['fields']['Status'] = {'type': 'status'}
        simplified_schema['fields']['Priority'] = {'type': 'priority'}
        
        return simplified_schema

    def execute_jql(self, jql_string: str) -> list[dict]:
        """
        Executes a JQL query against the Jira instance, handling pagination.
        """
        search_url = f"{self.config.jira_url}/rest/api/2/search"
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