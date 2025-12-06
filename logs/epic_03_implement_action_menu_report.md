# Final Report: EPIC-03 - Implement the "Action Menu"

**TO:** Director
**FROM:** Engineer_B
**RE:** Mission - Implement the "Action Menu"

This report confirms the successful completion of EPIC-03. The application now features a foundational "Action Menu" that appears after data has been loaded from any of the three entry points.

---

### 1. A Concise Summary

**Root Cause Analysis:**
The application's workflow previously terminated immediately after loading data. To make the application useful, a new persistent state was needed to allow users to perform actions on the loaded dataset.

**Solution Implemented:**
I have architected and implemented a new "Action Menu" flow that provides this persistent state.

1.  **New `run_action_menu_flow` Function:** I created a new, dedicated function to handle the post-data-loading workflow. This function takes a pandas DataFrame as input and enters a loop, prompting the user for an action (`analyze`, `visualize`, `export`, `exit`).
2.  **Placeholder Actions:** I created placeholder functions (`handle_analyze`, `handle_visualize`, `handle_export`) that are called by the action menu. These currently print a "not yet implemented" message, but provide the framework for future development.
3.  **Refactored `main` Logic:** I significantly refactored the `main` function to be a central controller. It now correctly captures the dataset (as a pandas DataFrame) from all three entry points (`--file`, `--jql`, and interactive) and passes it to the `run_action_menu_flow`.
4.  **Modified Return Values:** To enable this, I updated the `run_file_flow` and `run_natural_language_flow` functions to return the loaded DataFrame upon success, or `None` on failure or exit. This provides a clear signal to the `main` function about whether to proceed to the action menu.

This new architecture successfully decouples the data loading from the data analysis and provides a clean, extensible framework for adding new actions in the future.

---

### 2. The `git diff`

The following `git diff` shows the exact changes made to `src/main.py`.

```diff
diff --git a/src/main.py b/src/main.py
index ac4f56c..5ee6f9f 100644
--- a/src/main.py
+++ b/src/main.py
@@ -12,32 +12,58 @@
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
-    Loads data from a local file and prepares it for analysis.
+    Displays the action menu and handles user commands for a loaded dataset.
     """
-    ui.display_message(f"Loading data from {filepath}...")
-    try:
-        if not os.path.exists(filepath):
-            raise FileNotFoundError(f"The file '{filepath}' was not found.")
+
+    if dataset.empty:
+        ui.display_message("The dataset is empty. Nothing to do.")
+        return

-        if filepath.endswith('.csv'):
-            df = pd.read_csv(filepath)
-        elif filepath.endswith(('.xlsx', '.xls')):
-            df = pd.read_excel(filepath)
+    while True:
+        command = ui.get_user_input("What would you like to do? (analyze, visualize, export, exit): ").lower()
+
+        if command == "analyze":
+            handle_analyze()
+        elif command == "visualize":
+            handle_visualize()
+        elif command == "export":
+            handle_export()
+        elif command in ["exit", "quit"]:
+            ui.display_message("Goodbye!")
+            break
         else:
-            raise ValueError("Unsupported file format. Please use a .csv or .xlsx file.")
+            ui.display_error("Invalid command. Please choose from the available options.")

-        ui.display_message(f"Successfully loaded {len(df)} issues from {os.path.basename(filepath)}. Ready for analysis.")
-        # In a future epic, this is where the "Action Menu" would be triggered.
-        # For now, we just exit.
+
def run_file_flow(filepath: str) -> pd.DataFrame | None:
+    """
+    Loads data from a local file and returns a DataFrame.
+    """
+    ui.display_message(f"Loading data from {filepath}...")
+    try:
+        if not os.path.exists(filepath):
+            raise FileNotFoundError(f"The file '{filepath}' was not found.")
+
+        if filepath.endswith('.csv'):
+            df = pd.read_csv(filepath)
+        elif filepath.endswith(('.xlsx', '.xls')):
+            df = pd.read_excel(filepath)
+        else:
+            raise ValueError("Unsupported file format. Please use a .csv or .xlsx file.")
+
+        ui.display_message(f"Successfully loaded {len(df)} issues from {os.path.basename(filepath)}.")
+        return df
+
+    except Exception as e:
+        ui.display_error(f"Failed to load or process file: {e}")
+        return None
+
def run_natural_language_flow(jira_client: JiraClient, config: AppConfig) -> pd.DataFrame | None:
+    """
+    Manages the full conversational flow for natural language queries.
+    Returns a DataFrame if a query is successfully executed, otherwise None.
+    """
+    ui.display_message("Fetching Jira project schema for context...")
+    try:
+        schema = jira_client.get_simplified_schema()
+        if not schema or not schema.get("fields"):
+            ui.display_error("Could not fetch a valid schema for the configured project. Please check JIRA_PROJECT_KEY.")
+            return None
+    except Exception as e:
+        ui.display_error(f"Failed to fetch Jira schema: {e}")
+        return None
+
+    ui.display_message("Schema loaded. You can now ask questions about your project.")
+    ui.display_message("Type 'exit' or 'quit' to end the session.")
+
+    conversation_history = []
+
+    while True:
+        user_query = ui.get_user_input("Ask a question about your Jira project: ")
+
+        if user_query.lower() in ["exit", "quit"]:
+            ui.display_message("Goodbye!")
+            return None
+
+        conversation_history.append({"role": "user", "content": user_query})
+
+        try:
+            # Use the AI to translate the natural language query into a JQL query
+            jql_query = nlp.translate_to_jql(conversation_history, config)
+
+            if ui.display_translated_jql(jql_query):
+                ui.display_message("\nExecuting query...")
+                try:
+                    results = jira_client.execute_jql(jql_query)
+                    ui.display_results(results)
+                    return pd.DataFrame(results)
+                except Exception as e:
+                    ui.display_error(f"Failed to execute JQL query: {e}")
+                    conversation_history.pop()
+            else:
+                # If AI could not translate, provide feedback to the user
+                ui.display_message("I couldn't translate that into a JQL query. Please try rephrasing.")
+                conversation_history.pop() # Remove the user's last message as it wasn't processed
+
+        except Exception as e:
+            ui.display_error(f"An error occurred during AI processing: {e}")
+            conversation_history.pop() # Remove the user's last message due to error
+
+
def main():
+    """The main function to run the Jira AI Toolkit application."""
+    parser = argparse.ArgumentParser(
+        description="Jira AI Toolkit: Interact with Jira using AI, JQL, or local files.",
+        epilog="Example usage: \n"
+               "  python -m src.main (for interactive mode)\
