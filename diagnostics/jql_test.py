import os
import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- Configuration ---
JIRA_BASE_URL = os.getenv("JIRA_BASE_URL")
JIRA_USERNAME = os.getenv("JIRA_USERNAME")
JIRA_PASSWORD = os.getenv("JIRA_PASSWORD")


# --- JQL Query ---
JQL_QUERY = "project = 'TEST'"


def main():
    """
    This script attempts to execute a JQL search using session-based authentication.
    """
    print("--- Minimal Reproducible Example for JQL Search ---")

    # 1. Create a session object to persist cookies
    session = requests.Session()
    session.headers.update(
        {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",  # noqa: E501
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
    )

    # 2. Authenticate and establish a session
    login_url = f"{JIRA_BASE_URL}/rest/auth/1/session"
    login_payload = {"username": JIRA_USERNAME, "password": JIRA_PASSWORD}
    print(f"Attempting to login to: {login_url}")
    try:
        login_response = session.post(login_url, json=login_payload)
        login_response.raise_for_status()
        print("Login successful. Session established.")
    except requests.exceptions.RequestException as e:
        print(f"Login failed: {e}")
        if e.response is not None:
            print(f"Response content: {e.response.text}")
        return

    # 3. Execute the JQL search using the established session
    search_url = f"{JIRA_BASE_URL}/rest/api/2/search"
    search_payload = {"jql": JQL_QUERY, "maxResults": 5}
    print(f"Executing JQL search to: {search_url}")
    try:
        search_response = session.post(search_url, json=search_payload)
        search_response.raise_for_status()
        print("JQL search successful!")
        print("Response:")
        print(search_response.json())
    except requests.exceptions.RequestException as e:
        print(f"JQL search failed: {e}")
        if e.response is not None:
            print(f"Response content: {e.response.text}")


if __name__ == "__main__":
    main()
