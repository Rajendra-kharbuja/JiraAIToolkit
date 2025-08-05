
"""
Handles all user interface elements for the application.

This module is responsible for displaying information to the user,
gathering input, and formatting output. It keeps the user-facing
text separate from the application's core logic.
"""

def get_natural_language_query() -> str:
    """Prompts the user to enter their natural language query."""
    print("\nPlease describe what you're looking for in plain English:")
    return input("> ")

def display_translated_jql(jql: str) -> bool:
    """
    Displays the translated JQL and asks for user confirmation.
    Returns True if the user confirms, False otherwise.
    """
    print("\n--------------------------------------------------")
    print(f"Translated JQL: {jql}")
    print("--------------------------------------------------")
    confirm = input("Do you want to execute this query? (y/n): ").lower()
    return confirm == 'y'

def display_results(results: list[dict]):
    """
    Displays the query results in a user-friendly format.

    Args:
        results (list[dict]): A list of simplified issue dictionaries.
    """
    print("\n--- Query Results ---")
    if not results:
        print("No issues found.")
        return

    max_key_len = max(len(r.get('key', '')) for r in results) if results else 0

    for issue in results:
        key = issue.get('key', '').ljust(max_key_len)
        status = issue.get('status', 'N/A') or 'N/A'
        assignee = issue.get('assignee', 'Unassigned') or 'Unassigned'
        summary = issue.get('summary', 'No summary') or 'No summary'
        print(f"[{key}] {status:<15} | {assignee:<20} | {summary}")
    print("---------------------")

def display_clarification(message: str):
    """
    Displays a clarifying question from the AI to the user.

    Args:
        message (str): The clarification question to display.
    """
    print(f"\n[AI] {message}")

def display_error(message: str):
    """Displays an error message to the user."""
    print(f"\n[ERROR] {message}")

def display_message(message: str):
    """Displays a general message to the user."""
    print(f"\n{message}")
