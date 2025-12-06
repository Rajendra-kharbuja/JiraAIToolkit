"""
Tests for the session_state.py module.
"""

from src.session_state import SessionState


def test_session_state_initialization():
    """
    TC-STATE-001: Test that SessionState initializes with empty values.
    """
    session = SessionState()
    assert session.dataset == []
    assert session.query_source is None
    assert not session.is_loaded()


def test_session_state_loading_data():
    """
    Test populating the session state with data.
    """
    session = SessionState()
    mock_dataset = [{"key": "TEST-1"}, {"key": "TEST-2"}]
    mock_source = "JQL: project = TEST"

    session.dataset = mock_dataset
    session.query_source = mock_source
    session.loaded = True

    assert session.dataset == mock_dataset
    assert session.query_source == mock_source
    assert session.is_loaded()


def test_session_state_clear():
    """
    TC-STATE-002: Test that the clear() method resets the session.
    """
    session = SessionState()
    session.dataset = [{"key": "TEST-1"}]
    session.query_source = "Test Query"
    session.loaded = True

    # Verify it's loaded before clearing
    assert session.is_loaded()

    session.clear()

    assert session.dataset == []
    assert session.query_source is None
    assert not session.is_loaded()


def test_is_loaded_returns_true_for_empty_dataset_if_loaded():
    """
    Test that is_loaded() returns True if the session was explicitly loaded,
    even if the resulting dataset is empty.
    """
    session = SessionState()
    session.dataset = []
    session.query_source = "Query that returned no results"
    session.loaded = True
    assert session.is_loaded()
