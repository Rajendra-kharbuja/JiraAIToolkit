"""
Handles data processing tasks such as exporting to different formats.
"""

import csv
from .session_state import SessionState

def export_to_csv(session: SessionState, filename: str) -> bool:
    """
    Exports the dataset from the session state to a CSV file.

    Args:
        session (SessionState): The current session object with the loaded dataset.
        filename (str): The name of the file to export to.

    Returns:
        bool: True if export was successful, False otherwise.
    """
    if not session.is_loaded():
        print("Error: No data to export.")
        return False

    # Ensure filename ends with .csv
    if not filename.lower().endswith('.csv'):
        filename += '.csv'

    try:
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            if not session.dataset:
                # Handle case where session is loaded but dataset is empty
                csvfile.write('')
                return True

            # Use the keys from the first issue as header
            header = session.dataset[0].keys()
            writer = csv.DictWriter(csvfile, fieldnames=header)

            writer.writeheader()
            writer.writerows(session.dataset)

        print(f"\nSuccessfully exported data to {filename}")
        return True
    except IOError as e:
        print(f"\nError writing to file: {e}")
        return False