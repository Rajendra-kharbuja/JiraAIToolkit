import pytest
import requests
import base64
from src.config import AppConfig
from src.jira_client import JiraClient, JiraAPIError


@pytest.fixture
def mock_config_cloud():
    """Provides a mock AppConfig for cloud auth."""
    return AppConfig(
        jira_url="https://test-jira.com",
        jira_auth_method="cloud",
        ai_provider="mock",
        ai_model="mock_model",
        jira_user_email="test@example.com",
        jira_api_token="fake_token",
    )


@pytest.fixture
def mock_config_server():
    """Provides a mock AppConfig for server auth."""
    return AppConfig(
        jira_url="https://test-jira.com",
        jira_auth_method="server",
        ai_provider="mock",
        ai_model="mock_model",
        jira_pat="fake_pat",
    )


def test_jira_client_cloud_auth_strategy(mock_config_cloud):
    """
    Tests that the JiraClient correctly sets the Basic Auth header for cloud auth.
    """
    client = JiraClient(mock_config_cloud)
    auth_string = (
        f"{mock_config_cloud.jira_user_email}:{mock_config_cloud.jira_api_token}"
    )
    expected_header = (
        f"Basic {base64.b64encode(auth_string.encode('utf-8')).decode('utf-8')}"
    )
    assert client.session.headers["Authorization"] == expected_header


def test_jira_client_server_auth_strategy(mock_config_server):
    """
    Tests that the JiraClient correctly sets the Bearer token header for server auth.
    """
    client = JiraClient(mock_config_server)
    expected_header = f"Bearer {mock_config_server.jira_pat}"
    assert client.session.headers["Authorization"] == expected_header


@pytest.fixture
def jira_client(mock_config_cloud):
    """Provides a JiraClient instance initialized with mock config."""
    return JiraClient(mock_config_cloud)


def test_get_instance_schema_happy_path(mocker, jira_client):
    """
    Tests the happy path for get_instance_schema using the N+1 API call method.
    """
    # Arrange
    mock_link_types = {
        "issueLinkTypes": [
            {"name": "Blocks", "inward": "is blocked by", "outward": "blocks"}
        ]
    }
    mock_projects = [
        {"key": "PROJ1", "name": "Project 1"},
        {"key": "PROJ2", "name": "Project 2"},
    ]
    mock_fields = [{"id": "summary", "name": "Summary"}]
    mock_proj1_details = {
        "key": "PROJ1",
        "name": "Project 1",
        "issueTypes": [
            {
                "name": "Story",
                "description": "A user story.",
                "fields": {"summary": {}, "description": {}},
            }
        ],
    }
    mock_proj2_details = {
        "key": "PROJ2",
        "name": "Project 2",
        "issueTypes": [
            {
                "name": "Bug",
                "description": "A software bug.",
                "fields": {"summary": {}, "priority": {}},
            }
        ],
    }
    mock_statuses = [{"id": "1", "name": "To Do"}]
    mock_priorities = [{"id": "1", "name": "High"}]

    mock_make_request = mocker.patch.object(jira_client, "_make_request")
    mock_make_request.side_effect = [
        mock_link_types,
        mock_projects,
        mock_fields,
        mock_proj1_details,
        mock_proj2_details,
        mock_statuses,
        mock_priorities,
    ]

    # Act
    schema = jira_client.get_instance_schema()

    # Assert
    assert "projects" in schema
    assert len(schema["projects"]) == 2
    assert "PROJ1" in schema["projects"]
    assert "PROJ2" in schema["projects"]
    assert "Story" in schema["projects"]["PROJ1"]["issue_types"]
    assert "Bug" in schema["projects"]["PROJ2"]["issue_types"]
    assert "summary" in schema["projects"]["PROJ1"]["issue_types"]["Story"]["fields"]
    assert "priority" in schema["projects"]["PROJ2"]["issue_types"]["Bug"]["fields"]
    assert mock_make_request.call_count == 7


def test_get_instance_schema_project_detail_failure(mocker, jira_client):
    """
    Tests that get_instance_schema raises an error if fetching a single
    project's details fails.
    """
    # Arrange
    mock_link_types = {"issueLinkTypes": []}
    mock_projects = [
        {"key": "PROJ1", "name": "Project 1"},
        {"key": "PROJ2", "name": "Project 2"},
    ]
    mock_fields = []
    mock_proj1_details = {"key": "PROJ1", "name": "Project 1", "issueTypes": []}

    mock_make_request = mocker.patch.object(jira_client, "_make_request")
    mock_make_request.side_effect = [
        mock_link_types,
        mock_projects,
        mock_fields,
        mock_proj1_details,
        JiraAPIError("Failed to fetch PROJ2"),  # Simulate failure on the second project
    ]

    # Act & Assert
    with pytest.raises(
        JiraAPIError, match="Failed to fetch schema details for project PROJ2"
    ):
        jira_client.get_instance_schema()


def test_get_instance_schema_api_error(mocker, jira_client):
    """
    Tests that get_instance_schema raises a JiraAPIError on API failure.
    """
    # Arrange
    mocker.patch.object(
        jira_client.session,
        "request",
        side_effect=requests.exceptions.RequestException("API Error"),
    )

    # Act & Assert
    with pytest.raises(JiraAPIError):
        jira_client.get_instance_schema()


def test_tc_e01_jql_01_execute_jql_happy_path(mocker, jira_client):
    """
    Tests TC-E01-JQL-01: Happy Path - Execute a valid JQL query.
    """
    # Arrange
    mock_api_response = {
        "issues": [
            {
                "key": "TEST-1",
                "fields": {
                    "summary": "Test issue",
                    "status": {"name": "To Do"},
                    "assignee": {"displayName": "Test User"},
                },
            }
        ],
        "total": 1,
    }
    mocker.patch.object(jira_client, "_make_request", return_value=mock_api_response)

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
    mocker.patch.object(
        jira_client, "_make_request", return_value={"issues": [], "total": 0}
    )

    # Act
    results = jira_client.execute_jql("project = TEST and status = Done")

    # Assert
    assert len(results) == 0


def test_tc_e01_jql_03_execute_jql_api_error(mocker, jira_client):
    """
    Tests TC-E01-JQL-03: Edge Case - Execute an invalid JQL query.
    """
    # Arrange
    mocker.patch.object(
        jira_client.session,
        "request",
        side_effect=requests.exceptions.RequestException("API Error"),
    )

    # Act
    with pytest.raises(JiraAPIError):
        jira_client.execute_jql("project = TEST ANDD status = Open")


def test_tc_e01_jql_04_execute_jql_auth_error(mocker, jira_client):
    """
    Tests TC-E01-JQL-04: Edge Case - Execute a query with an invalid/expired API token.
    """
    # Arrange
    mocker.patch.object(
        jira_client.session,
        "request",
        side_effect=requests.exceptions.RequestException("API Error"),
    )

    # Act
    with pytest.raises(JiraAPIError):
        jira_client.execute_jql("project = TEST")


def test_tc_e01_jql_05_execute_jql_pagination(mocker, jira_client):
    """
    Tests TC-E01-JQL-05: Stress Test - Handles paginated responses correctly.
    """
    # Arrange
    # Simulate two pages of results
    page1_response = {
        "issues": [
            {
                "key": f"TEST-{i}",
                "fields": {
                    "summary": "Test",
                    "status": {"name": "To Do"},
                    "assignee": None,
                },
            }
            for i in range(50)
        ],
        "total": 150,
        "maxResults": 50,
        "startAt": 0,
    }
    page2_response = {
        "issues": [
            {
                "key": f"TEST-{i}",
                "fields": {
                    "summary": "Test",
                    "status": {"name": "To Do"},
                    "assignee": None,
                },
            }
            for i in range(50, 100)
        ],
        "total": 150,
        "maxResults": 50,
        "startAt": 50,
    }
    page3_response = {
        "issues": [
            {
                "key": f"TEST-{i}",
                "fields": {
                    "summary": "Test",
                    "status": {"name": "To Do"},
                    "assignee": None,
                },
            }
            for i in range(100, 150)
        ],
        "total": 150,
        "maxResults": 50,
        "startAt": 100,
    }
    mock_make_request = mocker.patch.object(jira_client, "_make_request")
    mock_make_request.side_effect = [
        page1_response,
        page2_response,
        page3_response,
        {"issues": [], "total": 150, "maxResults": 50, "startAt": 150},
    ]

    # Act
    results = jira_client.execute_jql("project = TEST")

    # Assert
    assert len(results) == 150
    assert mock_make_request.call_count == 4
    # Check the 'startAt' parameter for the second call
    assert mock_make_request.call_args_list[1].kwargs["json"]["startAt"] == 50
