"""
The main entry point for the Jira AI Toolkit.

This script orchestrates the application flow, from loading configuration
to running the conversational JQL interface.
"""

from config import load_config, AppConfig
from jira_client import JiraClient
import ui
import nlp

def run_natural_language_flow(jira_client: JiraClient, config: AppConfig):
    """
    Manages the full conversational flow for natural language queries.
    """
    ui.display_message("Fetching Jira project schema for context...")
    try:
        schema = jira_client.get_simplified_schema()
        if not schema or not schema.get("fields"):
            ui.display_error("Could not fetch a valid schema for the configured project. Please check JIRA_PROJECT_KEY.")
            return
    except Exception as e:
        ui.display_error(f"Failed to fetch Jira schema: {e}")
        return

    ui.display_message("Schema loaded. You can now ask questions about your project.")
    ui.display_message("Type 'exit' or 'quit' to end the session.")
    
    # This list will store the entire conversation history.
    conversation_history = []

    while True:
        user_query = ui.get_natural_language_query()
        if not user_query:
            continue

        if user_query.lower() in ["exit", "quit"]:
            ui.display_message("Goodbye!")
            break
        
        # Add the user's query to the history for context.
        conversation_history.append({"role": "user", "content": user_query})

        ui.display_message("\nThinking...")
        ai_response = nlp.get_ai_translation(conversation_history, schema, config)
        
        response_type = ai_response.get("type")
        response_data = ai_response.get("data")

        if response_type == "JQL":
            # If the user accepts the JQL, add it to the history.
            if ui.display_translated_jql(response_data):
                ui.display_message("\nExecuting query...")
                results = jira_client.execute_jql(response_data)
                ui.display_results(results)
                # Add the successful JQL to the history for future context.
                conversation_history.append({"role": "assistant", "content": response_data})
            else:
                # If the user rejects the JQL, do NOT add it to the history.
                # This prevents polluting the context.
                # We also remove the last user query to allow a clean retry.
                conversation_history.pop()
                ui.display_message("Query execution cancelled. Please refine your request.")

        elif response_type == "CLARIFICATION":
            # The AI needs more info. Display the question and add it to history.
            ui.display_clarification(response_data)
            conversation_history.append({"role": "assistant", "content": response_data})
        
        elif response_type == "ERROR":
            ui.display_error(f"An error occurred: {response_data}")
            # Remove the last user query from history to avoid resubmitting a faulty request.
            conversation_history.pop()
        
        else:
            ui.display_error(f"Received an unknown response type from the AI: {response_type}")
            conversation_history.pop()

def main():
    """The main function to run the Jira AI Toolkit application."""
    try:
        config = load_config()
        jira_client = JiraClient(config)
        run_natural_language_flow(jira_client, config)
    except ValueError as e:
        ui.display_error(str(e))
    except Exception as e:
        ui.display_error(f"An unexpected startup error occurred: {e}")

if __name__ == "__main__":
    main()