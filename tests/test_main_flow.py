import pytest
from src import main
from src.config import AppConfig

@pytest.fixture
def mock_app_components(mocker):
    """Mocks all external components that main.py interacts with."""
    mock_config = AppConfig(
        jira_base_url="https://test-jira.com",
        jira_user_email="test@example.com",
        jira_api_token="fake_token",
        jira_project_key="TEST",
        ai_provider="openai",
        ai_model="gpt-4-test",
        ai_api_key="fake_ai_key"
    )
    
    mocker.patch("src.main.load_config", return_value=mock_config)
    
    mock_jira = mocker.patch("src.main.JiraClient").return_value
    mock_jira.get_simplified_schema.return_value = {"fields": {"Status": {"type": "status"}}}
    mock_jira.execute_jql.return_value = [{"key": "TEST-123", "summary": "Final result", "status": "In Progress", "assignee": "AI Engineer"}]
    
    mock_nlp = mocker.patch("src.main.nlp")
    
    mock_ui = mocker.patch("src.main.ui")
    
    return mock_config, mock_jira, mock_nlp, mock_ui

def test_tc_e02_flow_01_full_conversational_flow(mock_app_components):
    """
    Tests TC-E02-FLOW-01: Full E2E conversational flow with clarification and execution.
    """
    # Arrange
    mock_config, mock_jira, mock_nlp, mock_ui = mock_app_components
    
    mock_ui.get_natural_language_query.side_effect = [
        "show me high priority stories",
        "in progress",
        "exit"
    ]
    
    mock_nlp.get_ai_translation.side_effect = [
        {"type": "CLARIFICATION", "data": "Which status are you interested in?"},
        {"type": "JQL", "data": "priority = High AND status = 'In Progress'"}
    ]
    
    mock_ui.display_translated_jql.return_value = True

    # Act
    main.main()

    # Assert
    mock_jira.get_simplified_schema.assert_called_once()
    mock_ui.display_clarification.assert_called_with("Which status are you interested in?")
    mock_ui.display_translated_jql.assert_called_with("priority = High AND status = 'In Progress'")
    mock_jira.execute_jql.assert_called_with("priority = High AND status = 'In Progress'")
    mock_ui.display_results.assert_called_with([{"key": "TEST-123", "summary": "Final result", "status": "In Progress", "assignee": "AI Engineer"}])

    history_calls = mock_nlp.get_ai_translation.call_args_list
    assert len(history_calls) == 2
    assert history_calls[0].args[0] == [{"role": "user", "content": "show me high priority stories"}]
    assert history_calls[1].args[0] == [
        {"role": "user", "content": "show me high priority stories"},
        {"role": "assistant", "content": "Which status are you interested in?"},
        {"role": "user", "content": "in progress"}
    ]

def test_tc_e02_flow_02_user_rejects_jql(mock_app_components):
    """
    Tests TC-E02-FLOW-02: User rejects the translated JQL.
    """
    # Arrange
    mock_config, mock_jira, mock_nlp, mock_ui = mock_app_components
    
    mock_ui.get_natural_language_query.side_effect = ["show me open bugs", "exit"]
    mock_nlp.get_ai_translation.return_value = {"type": "JQL", "data": "status = Open"}
    
    mock_ui.display_translated_jql.return_value = False

    # Act
    main.main()

    # Assert
    mock_ui.display_translated_jql.assert_called_with("status = Open")
    mock_jira.execute_jql.assert_not_called()
    
    history_call = mock_nlp.get_ai_translation.call_args
    assert history_call.args[0] == [{"role": "user", "content": "show me open bugs"}]
    
    mock_ui.display_message.assert_any_call("Query execution cancelled. Please refine your request.")

def test_main_flow_handles_jql_execution_error(mock_app_components):
    """
    Tests that the main flow gracefully handles an empty list from execute_jql,
    which indicates an API error.
    """
    # Arrange
    mock_config, mock_jira, mock_nlp, mock_ui = mock_app_components
    
    mock_ui.get_natural_language_query.side_effect = ["show me open bugs", "exit"]
    mock_nlp.get_ai_translation.return_value = {"type": "JQL", "data": "status = Open"}
    mock_ui.display_translated_jql.return_value = True
    
    # Simulate an API error during JQL execution
    mock_jira.execute_jql.return_value = []

    # Act
    main.main()

    # Assert
    mock_jira.execute_jql.assert_called_with("status = Open")
    # Check that the results display function was called with an empty list,
    # which in turn should display a "no results" message.
    mock_ui.display_results.assert_called_with([])
