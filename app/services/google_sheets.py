from typing import List, Dict, Any
import gspread
from google.oauth2.service_account import Credentials

SCOPES = ['https://www.googleapis.com/auth/spreadsheets.readonly']

def read_sheet_rows(keyfile_path: str, spreadsheet_id: str, worksheet_name: str) -> List[Dict[str, Any]]:
    creds = Credentials.from_service_account_file(keyfile_path, scopes=SCOPES)
    gc = gspread.authorize(creds)
    sh = gc.open_by_key(spreadsheet_id)
    ws = sh.worksheet(worksheet_name)
    rows = ws.get_all_records()
    return rows
