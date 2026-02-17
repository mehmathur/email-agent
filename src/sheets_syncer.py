"""Google Sheets syncer for storing emails."""

from typing import List, Dict, Any
import gspread
from pathlib import Path
import pickle
from google.auth.transport.requests import Request


class GoogleSheetsSyncer:
    """Syncer for Google Sheets."""
    
    SCOPES = ['https://www.googleapis.com/auth/spreadsheets',
              'https://www.googleapis.com/auth/drive']
    
    def __init__(self, sheets_id: str, credentials_file: str = None):
        """
        Initialize Google Sheets syncer.
        
        Args:
            sheets_id: Google Sheets ID
            credentials_file: Path to service account credentials JSON
        """
        self.sheets_id = sheets_id
        self.client = None
        self.worksheet = None
        self._authenticate(credentials_file)
    
    def _authenticate(self, credentials_file: str = None):
        """Authenticate with Google Sheets API."""
        try:
            # Try to use saved OAuth token first
            token_path = Path.home() / ".config/gspread/token.pickle"
            creds = None
            
            if token_path.exists():
                try:
                    with open(token_path, 'rb') as f:
                        creds = pickle.load(f)
                    # Refresh if expired
                    if creds and creds.expired and creds.refresh_token:
                        creds.refresh(Request())
                except Exception:
                    creds = None
            
            if creds:
                self.client = gspread.authorize(creds)
            elif credentials_file:
                # Use service account if provided
                from oauth2client.service_account import ServiceAccountCredentials
                creds = ServiceAccountCredentials.from_json_keyfile_name(
                    credentials_file, self.SCOPES)
                self.client = gspread.authorize(creds)
            else:
                # Skip - will be initialized later
                print("Warning: Google Sheets credentials not found.")
                print("Run: python3 setup_sheets.py")
                return
            
            # Open the spreadsheet
            spreadsheet = self.client.open_by_key(self.sheets_id)
            self.worksheet = spreadsheet.sheet1
        
        except Exception as e:
            print(f"Error authenticating with Google Sheets: {str(e)}")
    
    def sync_emails(self, emails: List[Dict[str, Any]]) -> bool:
        """
        Sync emails to Google Sheets.
        
        Args:
            emails: List of email dictionaries
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if not self.worksheet:
                print("Worksheet not initialized")
                return False
            
            # Prepare header row if empty
            if len(self.worksheet.get_all_values()) == 0:
                self.worksheet.append_row([
                    'Subject', 'From', 'Date', 'Category', 'Body', 'Synced At'
                ])
            
            # Get existing emails to avoid duplicates
            existing_subjects = set(row[0] for row in self.worksheet.get_all_values()[1:])
            
            # Append new emails
            rows_to_add = []
            for email in emails:
                if email['subject'] not in existing_subjects:
                    rows_to_add.append([
                        email['subject'][:100],  # Truncate subject
                        email['from'][:50],  # Truncate sender
                        email['date'],
                        email.get('category', 'Others'),
                        email['body'][:500],  # Truncate body for sheets
                        email['timestamp']
                    ])
            
            if rows_to_add:
                self.worksheet.append_rows(rows_to_add)
                print(f"Synced {len(rows_to_add)} emails to Google Sheets")
            else:
                print("No new emails to sync")
            
            return True
        
        except Exception as e:
            print(f"Error syncing to Google Sheets: {str(e)}")
            return False
    
    def get_all_emails(self) -> List[Dict[str, Any]]:
        """Get all emails from Google Sheets."""
        try:
            rows = self.worksheet.get_all_records()
            return rows
        except Exception as e:
            print(f"Error retrieving emails from Google Sheets: {str(e)}")
            return []
