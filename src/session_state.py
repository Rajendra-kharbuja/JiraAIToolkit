"""
Manages the application's session state.

This module defines the SessionState class, which is responsible for
holding the active dataset (e.g., a list of Jira issues) and any
metadata related to the user's current session. This allows data to
be loaded once and then acted upon by multiple different tools
(analysis, visualization, export).
"""

from dataclasses import dataclass, field


@dataclass
class SessionState:
    """
    A dataclass to hold the state of the current user session.

    Attributes:
        dataset (list[dict]): The current list of Jira issues loaded into the
                              session. Each issue is a dictionary.
        query_source (str): A description of where the data came from,
                            e.g., a JQL query or a filename.
        loaded (bool): A flag to indicate if a dataset has been loaded.
    """

    dataset: list[dict] = field(default_factory=list)
    query_source: str | None = None
    loaded: bool = False

    def is_loaded(self) -> bool:
        """Checks if a dataset is currently loaded in the session."""
        return self.loaded

    def clear(self):
        """Clears the current session state."""
        self.dataset = []
        self.query_source = None
        self.loaded = False
