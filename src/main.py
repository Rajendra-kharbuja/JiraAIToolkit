"""
The main entry point for the Jira AI Toolkit.

This script orchestrates the application flow, from loading configuration
to running the conversational JQL interface.
"""

import argparse
import os
import pandas as pd
from .config import AppConfig, load_config
from .jira_client import JiraClient
from . import ui
from . import nlp


def handle_analyze():
    """Placeholder for the analysis action."""
    ui.display_message("Analysis action is not yet implemented.")


def handle_visualize():
    """Placeholder for the visualization action."""
    ui.display_message("Visualization action is not yet implemented.")


def handle_export():
    """Placeholder for the export action."""
    ui.display_message("Export action is not yet implemented.")


def run_action_menu_flow(dataset: pd.DataFrame):
    """
    Displays the action menu and handles user commands for a loaded dataset.
    """
    if dataset.empty:
        ui.display_message("The dataset is empty. Nothing to do.")
        return

    while True:
        command = ui.get_user_input(
            "What would you like to do? (analyze, visualize, export, exit): "
        ).lower()

        if command == "analyze":
            handle_analyze()
        elif command == "visualize":
            handle_visualize()
        elif command == "export":
            handle_export()
        elif command in ["exit", "quit"]:
            ui.display_message("Goodbye!")
            break
        else:
            ui.display_error(
                "Invalid command. Please choose from the available options."
            )


def run_file_flow(filepath: str) -> pd.DataFrame | None:
    """
    Loads data from a local file and returns a DataFrame.
    """
    ui.display_message(f"Loading data from {filepath}...")
    try:
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"The file '{filepath}' was not found.")

        if filepath.endswith(".csv"):
            df = pd.read_csv(filepath)
        elif filepath.endswith((".xlsx", ".xls")):
            df = pd.read_excel(filepath)
        else:
            raise ValueError(
                "Unsupported file format. Please use a .csv or .xlsx file."
            )

        ui.display_message(
            f"Successfully loaded {len(df)} issues from {os.path.basename(filepath)}."
        )
        return df

    except Exception as e:
        ui.display_error(f"Failed to load or process file: {e}")
        return None


def run_natural_language_flow(
    jira_client: JiraClient, config: AppConfig
) -> pd.DataFrame | None:
    """
    Manages the full conversational flow for natural language queries.
    Returns a DataFrame if a query is successfully executed, otherwise None.
    """
    ui.display_message("Fetching Jira project schema for context...")
    try:
        schema = jira_client.get_simplified_schema()
        if not schema or not schema.get("fields"):
            ui.display_error(
                "Could not fetch a valid schema for the configured project. "
                "Please check JIRA_PROJECT_KEY."
            )
            return None
    except Exception as e:
        ui.display_error(f"Failed to fetch Jira schema: {e}")
        return None

    ui.display_message("Schema loaded. You can now ask questions about your project.")
    ui.display_message("Type 'exit' or 'quit' to end the session.")

    conversation_history = []

    while True:
        user_query = ui.get_natural_language_query()
        if not user_query:
            continue

        if user_query.lower() in ["exit", "quit"]:
            ui.display_message("Goodbye!")
            return None

        conversation_history.append({"role": "user", "content": user_query})

        ui.display_message("\nThinking...")
        ai_response = nlp.get_ai_translation(conversation_history, schema, config)

        response_type = ai_response.get("type")
        response_data = ai_response.get("data")

        if response_type == "JQL":
            jql_query = response_data.strip()
            if not jql_query:
                ui.display_error("The AI returned an empty JQL query.")
                conversation_history.pop()
                continue

            if ui.display_translated_jql(jql_query):
                ui.display_message("\nExecuting query...")
                try:
                    results = jira_client.execute_jql(jql_query)
                    ui.display_results(results)
                    return pd.DataFrame(results)
                except Exception as e:
                    ui.display_error(f"Failed to execute JQL query: {e}")
                    conversation_history.pop()
            else:
                conversation_history.pop()
                ui.display_message(
                    "Query execution cancelled. Please refine your request."
                )

        elif response_type == "CLARIFICATION":
            ui.display_clarification(response_data)
            conversation_history.append({"role": "assistant", "content": response_data})

        elif response_type == "ERROR":
            ui.display_error(f"An error occurred: {response_data}")
            conversation_history.pop()

        else:
            ui.display_error(
                f"Received an unknown response type from the AI: {response_type}"
            )
            conversation_history.pop()


def main():
    """The main function to run the Jira AI Toolkit application."""
    parser = argparse.ArgumentParser(
        description=(
            "Jira AI Toolkit: Interact with Jira using AI, JQL, or local files."
        ),
        epilog="""Example usage:
  python -m src.main (for interactive mode)
  python -m src.main --jql "project = 'PROJ' AND status = 'To Do'"
  python -m src.main --file ./data/my_issues.csv""",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--jql", type=str, help="Execute a JQL query directly.")
    mode.add_argument(
        "--file", type=str, help="Load data from a local CSV or Excel file."
    )
    args = parser.parse_args()

    dataset = None
    try:
        if args.file:
            dataset = run_file_flow(args.file)

        elif args.jql:
            config = load_config()
            jira_client = JiraClient(config)
            if not jira_client.test_connection():
                raise ConnectionError(
                    "Jira connection test failed. "
                    "Please check your credentials and URL."
                )

            ui.display_message("Executing JQL query...")
            results = jira_client.execute_jql(args.jql)
            ui.display_results(results)
            dataset = pd.DataFrame(results)

        else:
            config = load_config()
            jira_client = JiraClient(config)
            if not jira_client.test_connection():
                raise ConnectionError(
                    "Jira connection test failed. "
                    "Please check your credentials and URL."
                )
            if not nlp.test_ai_connection(config):
                raise ConnectionError(
                    "AI Provider connection test failed. "
                    "Please check your provider settings."
                )

            ui.display_message(
                "\nPre-flight checks passed. Starting interactive session."
            )
            dataset = run_natural_language_flow(jira_client, config)

        # If a dataset was loaded, enter the action menu flow.
        if dataset is not None:
            run_action_menu_flow(dataset)

    except (ValueError, ConnectionError, FileNotFoundError) as e:
        ui.display_error(f"A critical error occurred: {e}")
    except Exception as e:
        ui.display_error(f"An unexpected and fatal error occurred: {e}")


if __name__ == "__main__":
    main()
# Trivial change for testing pre-commit hook
