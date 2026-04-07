import gspread
from google.oauth2.service_account import Credentials
from pathlib import Path

# Only Sheets API scope is needed when using spreadsheet ID
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

# Path to your credentials JSON file (place it in the project root)
CREDENTIALS_FILE = Path(__file__).parent.parent / "credentials.json"

def connect_to_sheet(spreadsheet_id: str, worksheet_index: int = 0):
    """
    Connect to a Google Sheet using its ID and return the worksheet.

    Args:
        spreadsheet_id (str): The ID of the Google Sheet (found in the URL).
        worksheet_index (int): Index of the worksheet (0 = first sheet).

    Returns:
        gspread.Worksheet: The worksheet object.

    Raises:
        Exception: If connection fails.
    """
    try:
        creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPES)
        client = gspread.authorize(creds)
        sheet = client.open_by_key(spreadsheet_id)
        worksheet = sheet.get_worksheet(worksheet_index)
        return worksheet
    except Exception as e:
        print(f"Error connecting to Google Sheet: {e}")
        raise