"""
Handles Natural Language Processing tasks, specifically translating
a conversational context into a JQL query using an AI provider.
"""

import json
import litellm
from .config import AppConfig

def _load_persona() -> str:
    """Loads the JQL translator persona from the file."""
    try:
        # This assumes the script is run from the project root.
        with open("personas/Runtime_Persona_JQL_Translator.md", "r") as f:
            return f.read()
    except FileNotFoundError:
        # Fallback to a basic persona if the file is missing
        return "You are a JQL expert. Translate the user's request into a JQL query."

def get_ai_translation(
    conversation_history: list[dict], schema: dict, config: AppConfig
) -> dict:
    """
    Manages a conversational turn with the AI to produce a JQL query or a
    clarifying question, based on the provided history and schema.

    This function is responsible for:
    - Loading the AI persona.
    - Constructing the full prompt with schema and history.
    - Calling the LLM with a timeout.
    - Parsing the JSON response.

    Returns:
        dict: A structured response from the AI, e.g.,
              {'type': 'JQL', 'data': 'project = "PROJ"'}.
              Returns {'type': 'ERROR', ...} on failure.
    """
    persona = _load_persona()
    schema_str = json.dumps(schema, indent=2)
    system_prompt = persona.replace("{{JIRA_SCHEMA}}", schema_str)

    messages = [
        {"role": "system", "content": system_prompt},
        *conversation_history
    ]

    try:
        response = litellm.completion(
            model=config.ai_model,
            messages=messages,
            api_key=config.ai_api_key,
            timeout=30.0,  # Set a 30-second timeout for the API call
            response_format={"type": "json_object"}, # Request JSON output
        )
        response_text = response.choices[0].message.content
        
        # The response should be a JSON string, so we parse it.
        ai_json = json.loads(response_text)

        # Validate the structure of the JSON response
        if "type" not in ai_json or "data" not in ai_json:
            return {"type": "ERROR", "data": "AI response was missing 'type' or 'data' keys."}
        
        return ai_json

    except json.JSONDecodeError:
        return {"type": "ERROR", "data": f"The AI returned a malformed JSON response: {response_text}"}
    except Exception as e:
        # Catch-all for API errors, timeouts, etc.
        return {"type": "ERROR", "data": f"An unexpected error occurred during the AI call: {e}"}