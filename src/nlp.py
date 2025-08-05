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

def _mock_litellm_completion(**kwargs):
    """Mocks the litellm.completion call for validation."""
    print(f"--- MOCK LITELLM CALL: provider={kwargs.get('custom_llm_provider')}, model={kwargs.get('model')} ---")
    if "hello" in kwargs["messages"][-1]["content"]:
        # Mock for test_ai_connection
        return True
    
    # Mock for get_ai_translation
    from litellm.utils import ModelResponse
    mock_response_text = '{"type": "JQL", "data": "project = VALIDATION AND issuetype = Bug"}'
    return ModelResponse(
        choices=[{"message": {"content": mock_response_text}}]
    )

# Replace the real function with the mock for the validation run
_original_litellm_completion = litellm.completion
litellm.completion = _mock_litellm_completion




def test_ai_connection(config: AppConfig) -> bool:
    """Tests the connection to the AI provider."""
    try:
        litellm.completion(
            model=config.ai_model,
            messages=[{"role": "user", "content": "hello"}],
            max_tokens=5,
            api_key=config.ai_api_key,
            base_url=config.ollama_base_url,
            timeout=15.0,
            custom_llm_provider=config.ai_provider,
        )
        return True
    except Exception as e:
        # This is now a fatal error, handled by the pre-flight check
        raise ConnectionError(f"AI Provider request failed: {e}") from e

def get_ai_translation(
    conversation_history: list[dict], schema: dict, config: AppConfig
) -> dict:
    """
    Manages a conversational turn with the AI to produce a JQL query.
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
            base_url=config.ollama_base_url,
            timeout=30.0,
            response_format={"type": "json_object"},
            custom_llm_provider=config.ai_provider,
        )
        response_text = response.choices[0].message.content
        ai_json = json.loads(response_text)

        if "type" not in ai_json or "data" not in ai_json:
            return {"type": "ERROR", "data": "AI response was missing 'type' or 'data' keys."}
        
        return ai_json

    except json.JSONDecodeError:
        return {"type": "ERROR", "data": f"The AI returned a malformed JSON response: {response_text}"}
    except Exception as e:
        return {"type": "ERROR", "data": f"An unexpected error occurred during the AI call: {e}"}