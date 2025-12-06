# Final Report: EPIC-02 (Task 2) - Implement "Data First" Entry Point

**TO:** Director
**FROM:** Engineer_B
**RE:** Mission - Implement "Data First" Entry Point

This report confirms the successful completion of the second task for EPIC-02. The application now supports a `--file` command-line argument for loading local data files.

---

### 1. A Concise Summary

**Root Cause Analysis:**
The application needed a new entry point to allow users to work with local Jira data, bypassing the need for live connections to Jira or an AI provider. This required new command-line argument handling and data loading logic.

**Solution Implemented:**
I have implemented the "Data First" entry point by adding a `--file` command-line argument and the necessary backend logic.

1.  **Dependency Management:** I added `pandas` and `openpyxl` to `requirements.txt` to enable robust parsing of both CSV and Excel files.
2.  **Mutually Exclusive Arguments:** I refactored the command-line parsing in `src/main.py` to use a `mutually_exclusive_group`. This ensures that the `--jql`, `--file`, and interactive modes cannot be run simultaneously, leading to a cleaner and more predictable user experience.
3.  **Data Loading Function:** I created a new function, `run_file_flow`, which is responsible for handling the file loading. It validates the file's existence and extension, uses the appropriate `pandas` function to load the data, and provides clear success or error messages to the user.
4.  **Connection Bypass:** The main application logic now checks for the `--file` argument first. If it's present, it calls `run_file_flow` and immediately exits, completely bypassing any attempts to load configuration or connect to external Jira or AI services.

This implementation provides a clean, efficient, and isolated workflow for users who wish to analyze local Jira data files.

---

### 2. The `git diff`

The following `git diff` shows the exact changes made to `src/main.py` and `requirements.txt`.

```diff
diff --git a/requirements.txt b/requirements.txt
index 8043219..81b5a5a 100644
--- a/requirements.txt
+++ b/requirements.txt
@@ -1,4 +1,6 @@
 python-dotenv
 requests
 openai
-litellm
\ No newline at end of file
+litellm
+pandas
+openpyxl
diff --git a/src/main.py b/src/main.py
index 7793b13..ac4f56c 100644
--- a/src/main.py
+++ b/src/main.py
@@ -2,12 +2,38 @@

 This script orchestrates the application flow, from loading configuration
 to running the conversational JQL interface.
@@ -84,35 +110,46 @@ def run_natural_language_flow(jira_client: JiraClient, config: AppConfig):

def main():
     """The main function to run the Jira AI Toolkit application."""
-    parser = argparse.ArgumentParser(description="Jira AI Toolkit")
-    parser.add_argument("--jql", type=str, help="Execute a JQL query directly.")
+    parser = argparse.ArgumentParser(
+        description="Jira AI Toolkit: Interact with Jira using AI, JQL, or local files.",
+        epilog="Example usage:
" \
               "  python -m src.main (for interactive mode)
" \
               "  python -m src.main --jql \"project = 'PROJ' AND status = 'To Do'\"
" \
               "  python -m src.main --file ./data/my_issues.csv",
+        formatter_class=argparse.RawTextHelpFormatter
+    )
+    mode = parser.add_mutually_exclusive_group()
+    mode.add_argument("--jql", type=str, help="Execute a JQL query directly.")
+    mode.add_argument("--file", type=str, help="Load data from a local CSV or Excel file.")
     args = parser.parse_args()

     try:
-        config = load_config()
-        jira_client = JiraClient(config)
+        if args.file:
+            # If --file is used, bypass all connections and run the file flow.
+            run_file_flow(args.file)
+
+        elif args.jql:
+            # If --jql is used, only connect to Jira and execute the query.
+            config = load_config()
+            jira_client = JiraClient(config)
+            if not jira_client.test_connection():
+                raise ConnectionError("Jira connection test failed. Please check your credentials and URL.")
+
+            ui.display_message("Executing JQL query...")
+            results = jira_client.execute_jql(args.jql)
+            ui.display_results(results)

-        if not jira_client.test_connection():
-            raise ConnectionError("Jira connection test failed. Please check your JIRA_BASE_URL and credentials.")
-
-        if args.jql:
-            ui.display_message("Executing JQL query...")
-            results = jira_client.execute_jql(args.jql)
-            ui.display_results(results)
         else:
+            # Default to interactive mode, which requires all connections.
+            config = load_config()
+            jira_client = JiraClient(config)
+            if not jira_client.test_connection():
+                raise ConnectionError("Jira connection test failed. Please check your credentials and URL.")
             if not nlp.test_ai_connection(config):
                 raise ConnectionError("AI Provider connection test failed. Please check your provider settings.")

             ui.display_message("\nPre-flight checks passed. Starting interactive session.")
             run_natural_language_flow(jira_client, config)

-    except (ValueError, ConnectionError) as e:
+    except (ValueError, ConnectionError, FileNotFoundError) as e:
         ui.display_error(f"A critical error occurred: {e}")
     except Exception as e:
         ui.display_error(f"An unexpected and fatal error occurred: {e}")

 if __name__ == "__main__":
     main()
+
```
