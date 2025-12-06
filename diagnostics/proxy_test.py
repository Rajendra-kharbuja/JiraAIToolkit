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

# --- Proxy Settings ---
proxies = {
    "http": "http://localhost:8080",
    "https": "http://localhost:8080",
}


def main():
    """
    This script attempts to execute a JQL search using a direct requests call
    through the mitmproxy.
    """
    print("--- Minimal JQL Search via Proxy ---")

    search_url = f"{JIRA_BASE_URL}/rest/api/2/search"

    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "X-Atlassian-Token": "no-check",
    }

    search_payload = {"jql": JQL_QUERY, "maxResults": 5}

    print(f"Executing JQL search to: {search_url}")
    try:
        response = requests.post(
            search_url,
            headers=headers,
            json=search_payload,
            auth=(JIRA_USERNAME, JIRA_PASSWORD),
            proxies=proxies,
            verify=False,  # DO NOT USE IN PRODUCTION
            timeout=30,
        )
        response.raise_for_status()
        print("JQL search successful!")
        print("Response:")
        print(response.json())
    except requests.exceptions.RequestException as e:
        print(f"JQL search failed: {e}")
        if e.response is not None:
            print(f"Response content: {e.response.text}")


if __name__ == "__main__":
    main()
