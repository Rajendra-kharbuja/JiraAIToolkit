import pytest
import requests
from src.config import AppConfig
from src.jira_client import JiraClient

@pytest.fixture
def mock_config():
    """Provides a mock AppConfig object for tests."""
    return AppConfig(
        jira_base_url="https://test-jira.com",
        jira_user_email="test@example.com",
        jira_api_token="fake_token",
        jira_project_key="TEST",
        ai_provider="mock",
        ai_model="mock_model",
        ai_api_key="mock_key"
    )

@pytest.fixture
def jira_client(mock_config):
    """Provides a JiraClient instance initialized with mock config."""
    return JiraClient(mock_config)

def test_tc_e02_schema_01_get_simplified_schema_happy_path(mocker, jira_client):
    """
    Tests TC-E02-SCHEMA-01: Happy Path - Fetch and simplify project schema.
    """
    # Arrange
    mock_api_response = {
        "projects": [{
            "issuetypes": [{
                "name": "Story",
                "fields": {
                    "summary": {"name": "Summary", "schema": {"type": "string"}},
                    "status": {
                        "name": "Status",
                        "schema": {"type": "status"},
                        "allowedValues": [{"name": "To Do"}, {"name": "In Progress"}]
                    }
                }
            }]
        }]
    }
    mock_response = mocker.Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = mock_api_response
    mocker.patch("requests.request", return_value=mock_response)

    # Act
    schema = jira_client.get_simplified_schema()

    # Assert
    assert "fields" in schema
    assert "Summary" in schema["fields"]
    assert "Status" in schema["fields"]
    assert schema["fields"]["Status"]["allowed_values"] == ["To Do", "In Progress"]

def test_tc_e02_schema_02_get_simplified_schema_invalid_key(mocker, jira_client):
    """
    Tests TC-E02-SCHEMA-02: Edge Case - Invalid project key for schema fetch.
    """
    # Arrange
    mock_response = mocker.Mock()
    mock_response.status_code = 404
    mock_response.json.return_value = {"errorMessages": ["Project not found"]}
    mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError
    mocker.patch("requests.request", return_value=mock_response)

    # Act
    schema = jira_client.get_simplified_schema()

    # Assert
    assert schema == {}

def test_tc_e01_jql_01_execute_jql_happy_path(mocker, jira_client):
    """
    Tests TC-E01-JQL-01: Happy Path - Execute a valid JQL query.
    """
    # Arrange
    mock_api_response = {
        "issues": [{
            "key": "TEST-1",
            "fields": {
                "summary": "Test issue",
                "status": {"name": "To Do"},
                "assignee": {"displayName": "Test User"}
            }
        }],
        "total": 1
    }
    mock_response = mocker.Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = mock_api_response
    mocker.patch("requests.request", return_value=mock_response)

    # Act
    results = jira_client.execute_jql("project = TEST")

    # Assert
    assert len(results) == 1
    assert results[0]["key"] == "TEST-1"

def test_tc_e01_jql_02_execute_jql_no_results(mocker, jira_client):
    """
    Tests TC-E01-JQL-02: Happy Path - Query with no results.
    """
    # Arrange
    mock_response = mocker.Mock(status_code=200, json=lambda: {"issues": [], "total": 0})
    mocker.patch("requests.request", return_value=mock_response)

    # Act
    results = jira_client.execute_jql("project = TEST and status = Done")

    # Assert
    assert len(results) == 0

def test_tc_e01_jql_03_execute_jql_api_error(mocker, jira_client):
    """
    Tests TC-E01-JQL-03: Edge Case - Execute an invalid JQL query.
    """
    # Arrange
    mock_response = mocker.Mock()
    mock_response.status_code = 400
    mock_response.json.return_value = {"errorMessages": ["Invalid JQL query."]}
    mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError
    mocker.patch("requests.request", return_value=mock_response)

    # Act
    results = jira_client.execute_jql("project = TEST ANDD status = Open")

    # Assert
    assert results == []

def test_tc_e01_jql_04_execute_jql_auth_error(mocker, jira_client):
    """
    Tests TC-E01-JQL-04: Edge Case - Execute a query with an invalid/expired API token.
    """
    # Arrange
    mock_response = mocker.Mock()
    mock_response.status_code = 401
    mock_response.json.return_value = {"errorMessages": ["Authentication failed."]}
    mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError
    mocker.patch("requests.request", return_value=mock_response)

    # Act
    results = jira_client.execute_jql("project = TEST")

    # Assert
    assert results == []

def test_tc_e01_jql_05_execute_jql_pagination(mocker, jira_client):
    """
    Tests TC-E01-JQL-05: Stress Test - Handles paginated responses correctly.
    """
    # Arrange
    # Simulate two pages of results
    page1_response = {
        "issues": [{"key": f"TEST-{i}", "fields": {"summary": "Test", "status": {"name": "To Do"}, "assignee": None}} for i in range(100)],
        "total": 150,
        "maxResults": 100,
        "startAt": 0
    }
    page2_response = {
        "issues": [{"key": f"TEST-{i}", "fields": {"summary": "Test", "status": {"name": "To Do"}, "assignee": None}} for i in range(100, 150)],
        "total": 150,
        "maxResults": 100,
        "startAt": 100
    }
    
    mock_request = mocker.patch("requests.request")
    mock_request.side_effect = [
        mocker.Mock(status_code=200, json=lambda: page1_response),
        mocker.Mock(status_code=200, json=lambda: page2_response)
    ]

    # Act
    results = jira_client.execute_jql("project = TEST")

    # Assert
    assert len(results) == 150
    assert mock_request.call_count == 2
    # Check the 'startAt' parameter for the second call
    assert mock_request.call_args_list[1].kwargs['json']['startAt'] == 100