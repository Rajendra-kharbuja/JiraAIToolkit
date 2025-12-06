# Jira AI Toolkit

 ## 1. Vision & Mission

 The Jira AI Toolkit is a powerful, flexible, and user-friendly "workbench" that allows users to interact with their Jira data using natural language. This tool bridges the gap between high-level human questions and the precise, technical queries required by Jira, empowering users to find information, analyze trends, and visualize data effortlessly.

 The final product is a "headless" engine, designed as a robust backend that can later be integrated with various front-end interfaces (e.g., a web app, a command-line interface, or a chatbot).

 ## 2. Prerequisites

 Before you begin, ensure you have the following installed:

 *   **Python 3.10+**
 *   **Pip** (Python package installer)
 *   **Git**
 *   **Ollama (Recommended for local AI):** If you plan to use a local AI model, you must have Ollama installed and running. Visit [https://ollama.com/](https://ollama.com/) for installation instructions.

 ## 3. Setup & Installation

 Follow these steps to set up the project on your local machine.

 ### 3.1. Clone the Repository
 Clone this repository to your local machine using Git:
 ```bash
 git clone <repository-url>
 cd Jira_AI_Toolkit
 ```

 ### 3.2. Create a Virtual Environment
 It is highly recommended to use a Python virtual environment to manage dependencies.
 ```bash
 # Create the virtual environment
 python3 -m venv venv

 # Activate the virtual environment
 # On macOS and Linux:
 source venv/bin/activate
 # On Windows:
 # venv\Scripts\activate
 ```

 ### 3.3. Install Dependencies
 Install the required Python packages using pip:
 ```bash
 pip install -r requirements.txt
 ```

 ## 4. Configuration

 The application's configuration is managed via a `.env` file. A template is provided in `env.example`.

 ### 4.1. Create the `.env` File
 Create a copy of the example file and name it `.env`:
 ```bash
 cp env.example .env
 ```

 ### 4.2. Edit the `.env` File
 Open the `.env` file in a text editor and provide the necessary values for your Jira and AI provider configuration.

 **Key Settings:**

 *   `JIRA_URL`: The full URL of your Jira instance.
 *   `JIRA_AUTH_METHOD`: Your authentication method. Use `cloud` for Jira Cloud or `server` for Jira Server.
 *   **Jira Cloud Credentials:**
     *   `JIRA_USER_EMAIL`: Your Jira Cloud account email.
     *   `JIRA_API_TOKEN`: Your Jira Cloud API token.
 *   **Jira Server Credentials:**
     *   `JIRA_PAT`: Your Personal Access Token (PAT) for Jira Server.
 *   `AI_PROVIDER`: The AI provider to use. Supported options are `ollama` and `openai`.
 *   `AI_MODEL`: The specific model to use (e.g., `llama3`, `gpt-4`).
 *   `OLLAMA_BASE_URL`: The base URL for your local Ollama instance (required if `AI_PROVIDER` is `ollama`).
 *   `AI_API_KEY`: Your API key (required if `AI_PROVIDER` is `openai`).

 **Note on Ollama "Cold Starts":**
 When using Ollama, the first request to a model can take a significant amount of time as the model is loaded into memory. Subsequent requests will be much faster.

 ## 5. Running the Application

 The main entry point for the application is `src/main.py`. You can run the toolkit in one of three modes.

 ### 5.1. Interactive Mode (Natural Language)
 This is the primary mode. The application will guide you through a conversational interface to translate your natural language questions into JQL queries.

 ```bash
 python3 -m src.main
 ```

 ### 5.2. JQL First Mode
 Execute a JQL query directly and receive the results.

 ```bash
 python3 -m src.main --jql "project = 'PROJ' AND status = 'To Do'"
 ```

 ### 5.3. Data First Mode
 Load and analyze Jira issue data from a local CSV or Excel file.

 ```bash
 python3 -m src.main --file ./path/to/your_issues.csv
 ```

 ## 6. Running Tests

 To ensure the application is working correctly, you can run the automated test suite using `pytest`.

 ```bash
 python3 -m pytest
 ```
