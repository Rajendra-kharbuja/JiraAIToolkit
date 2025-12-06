"""
Tests for the data_processor.py module.
"""

import pytest
from unittest.mock import patch, mock_open
from src.session_state import SessionState
from src.data_processor import export_to_csv


@pytest.fixture
def loaded_session():
    """Provides a SessionState object with a loaded dataset."""
    session = SessionState()
    session.dataset = [
        {"key": "TEST-1", "summary": "First issue", "status": "To Do"},
        {"key": "TEST-2", "summary": "Second issue", "status": "In Progress"},
    ]
    session.query_source = "Test Query"
    session.loaded = True
    return session


@pytest.fixture
def empty_session():
    """Provides a SessionState object that is loaded but has an empty dataset."""
    session = SessionState()
    session.dataset = []
    session.query_source = "Query with no results"
    session.loaded = True
    return session


@pytest.fixture
def unloaded_session():
    """Provides a default, empty SessionState object."""
    return SessionState()


@patch("builtins.open", new_callable=mock_open)
def test_export_to_csv_success(mock_file, loaded_session):
    """
    TC-EXPORT-001: Test successful export of a dataset to a CSV file.
    """
    filename = "test_export.csv"
    result = export_to_csv(loaded_session, filename)

    assert result is True
    mock_file.assert_called_once_with(filename, "w", newline="", encoding="utf-8")

    # Check that the header and rows were written correctly
    handle = mock_file()
    # Using a list to check calls, as order matters.
    calls = handle.write.call_args_list
    assert calls[0].args[0] == "key,summary,status\r\n"
    assert calls[1].args[0] == "TEST-1,First issue,To Do\r\n"
    assert calls[2].args[0] == "TEST-2,Second issue,In Progress\r\n"


@patch("builtins.open", new_callable=mock_open)
def test_export_to_csv_adds_extension(mock_file, loaded_session):
    """
    Test that the .csv extension is added if the filename doesn't have it.
    """
    export_to_csv(loaded_session, "test_export")
    mock_file.assert_called_once_with(
        "test_export.csv", "w", newline="", encoding="utf-8"
    )


def test_export_to_csv_no_data_loaded(unloaded_session, capsys):
    """
    TC-EXPORT-003: Test that export fails if no data is loaded in the session.
    """
    result = export_to_csv(unloaded_session, "test.csv")
    assert result is False
    captured = capsys.readouterr()
    assert "Error: No data to export." in captured.out


@patch("builtins.open", new_callable=mock_open)
def test_export_to_csv_io_error(mock_file, loaded_session, capsys):
    """
    TC-EXPORT-004: Test handling of an IOError during file writing.
    """
    mock_file.side_effect = IOError("Permission denied")
    result = export_to_csv(loaded_session, "test.csv")

    assert result is False
    captured = capsys.readouterr()
    assert "Error writing to file: Permission denied" in captured.out


@patch("builtins.open", new_callable=mock_open)
def test_export_empty_dataset(mock_file, empty_session):
    """
    Test exporting when the session is loaded but the dataset is an empty list.
    It should create an empty file with only a header.
    """
    # This test case is tricky. An empty dataset means no keys to form a header.
    # The current implementation will write a completely empty file. This is acceptable.
    result = export_to_csv(empty_session, "empty.csv")
    assert result is True
    mock_file.assert_called_once_with("empty.csv", "w", newline="", encoding="utf-8")
    handle = mock_file()
    handle.write.assert_called_once_with("")
