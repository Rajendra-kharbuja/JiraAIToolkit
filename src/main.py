"""
Main entry point for the Jira AI Toolkit.
"""

import argparse
import pandas as pd
from src.config import load_config, AppConfig
from src.jira_client import JiraClient
from src.session_state import SessionState
from src import nlp
from src import ui
from src import data_processor


def run_jql_flow(jira_client: JiraClient, jql: str) -> pd.DataFrame | None:
    """
    Executes a JQL query and returns the results as a DataFrame.
    """
    ui.display_message(f"Executing JQL query: {jql}")
    try:
        issues = jira_client.execute_jql(jql)
        if not issues:
            ui.display_message("No issues found for the given JQL query.")
            return None
        return pd.DataFrame(issues)
    except Exception as e:
        ui.display_error(f"Failed to execute JQL query: {e}")
        return None


def run_file_flow(filepath: str) -> pd.DataFrame | None:
    """
    Loads Jira issues from a CSV file into a DataFrame.
    """
    ui.display_message(f"Loading data from file: {filepath}")
    try:
        return pd.read_csv(filepath)
    except FileNotFoundError:
        ui.display_error(f"File not found: {filepath}")
        return None
    except Exception as e:
        ui.display_error(f"Failed to load data from file: {e}")
        return None


def run_natural_language_flow(
    jira_client: JiraClient, config: AppConfig, conversation_history: list
) -> pd.DataFrame | None:
    """
    Manages the full conversational flow for natural language queries.
    Returns a DataFrame if a query is successfully executed, otherwise None.
    """
    ui.display_message("Fetching Jira instance schema for context...")
    try:
        schema = jira_client.get_instance_schema()
        if not schema or not schema.get("projects"):
            ui.display_error(
                "Could not fetch a valid schema for the Jira instance. "
                "Please check your connection and permissions."
            )
            return None
    except Exception as e:
        ui.display_error(f"Failed to fetch Jira schema: {e}")
        return None

    ui.display_message(
        "Schema loaded. You can now ask questions about your Jira instance."
    )
    ui.display_message("Type 'exit' or 'quit' to end the session.")

    while True:
        user_query = ui.get_natural_language_query()
        if user_query.lower() in ["exit", "quit"]:
            break

        conversation_history.append({"role": "user", "content": user_query})

        ai_response = nlp.get_ai_translation(conversation_history, schema, config)

        if ai_response["type"] == "CLARIFICATION":
            ui.display_clarification(ai_response["data"])
            conversation_history.append(
                {"role": "assistant", "content": ai_response["data"]}
            )
            continue  # Ask for more input

        if ai_response["type"] == "JQL":
            jql = ai_response["data"]
            if ui.display_translated_jql(jql):
                return run_jql_flow(jira_client, jql)
            else:
                ui.display_message(
                    "Query execution cancelled. Please refine your request."
                )
                # Remove the last user query and AI response from history
                conversation_history.pop()
                conversation_history.pop()

        if ai_response["type"] == "ERROR":
            ui.display_error(f"AI Error: {ai_response['data']}")
            conversation_history.pop()  # Remove the failed query

    return None


def run_action_menu(session: SessionState, config: AppConfig):
    """
    Displays the action menu and handles user choices for a loaded dataset.
    """
    while True:
        choice = ui.display_action_menu(session.query_source)
        if choice == "analyze":
            # Placeholder for analysis logic
            print("Analysis feature coming soon.")
        elif choice == "visualize":
            # Placeholder for visualization logic
            print("Visualization feature coming soon.")
        elif choice == "export":
            filename = ui.get_export_filename()
            data_processor.export_to_csv(session, filename)
        elif choice == "new":
            break
        elif choice == "exit":
            session.clear()  # To signal exit to the main loop
            break


def main():
    """
    Main function to run the Jira AI Toolkit.
    """
    parser = argparse.ArgumentParser(description="Jira AI Toolkit")
    parser.add_argument("--jql", help="Execute a direct JQL query.")
    parser.add_argument("--file", help="Load data from a CSV file.")
    args = parser.parse_args()

    try:
        config = load_config()
        jira_client = JiraClient(config)
    except ValueError as e:
        ui.display_error(str(e))
        return

    # Pre-flight check for AI connection
    if not nlp.test_ai_connection(config):
        ui.display_error(
            "Failed to connect to the AI provider. Please check your configuration."
        )
        return

    session = SessionState()
    dataset = None

    if args.jql:
        dataset = run_jql_flow(jira_client, args.jql)
    elif args.file:
        dataset = run_file_flow(args.file)
    else:
        # Interactive mode
        ui.display_welcome_message()
        if not jira_client.test_connection():
            ui.display_error(
                "Failed to connect to Jira. Please check your URL and credentials."
            )
            return
        ui.display_message("\nPre-flight checks passed. Starting interactive session.")
        dataset = run_natural_language_flow(jira_client, config, [])

    # If a dataset was loaded, enter the action menu flow.
    if dataset is not None:
        session.dataset = dataset.to_dict("records")
        session.query_source = args.jql or args.file or "Natural Language Query"
        run_action_menu(session, config)


if __name__ == "__main__":
    main()
