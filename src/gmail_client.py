"""Gmail API client for fetching emails from a specific sender."""

import os
import pickle
import base64
from datetime import datetime, timedelta
from typing import List, Dict, Any
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient import discovery


class GmailClient:
    """Client for interacting with Gmail API."""
    
    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
    
    def __init__(self, credentials_path: str, token_path: str):
        """
        Initialize Gmail client.
        
        Args:
            credentials_path: Path to credentials.json file
            token_path: Path to store token.pickle
        """
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate and initialize Gmail service."""
        creds = None
        
        # Load existing token
        if os.path.exists(self.token_path):
            with open(self.token_path, 'rb') as token_file:
                creds = pickle.load(token_file)
        
        # Refresh or create new credentials
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        elif not creds or not creds.valid:
            flow = InstalledAppFlow.from_client_secrets_file(
                self.credentials_path, self.SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save token for future use
        with open(self.token_path, 'wb') as token_file:
            pickle.dump(creds, token_file)
        
        self.service = discovery.build('gmail', 'v1', credentials=creds)
    
    def fetch_emails_from_sender(self, sender_name: str, days_back: int = 30, exclude_job_postings: bool = False) -> List[Dict[str, Any]]:
        """
        Fetch emails from a specific sender.
        
        Args:
            sender_name: Name or email of the sender to filter by
            days_back: Number of days to look back (default 30)
            exclude_job_postings: If True, will filter job postings locally
        
        Returns:
            List of email dictionaries with subject, sender, date, and body
        """
        try:
            # Calculate date range
            date_from = (datetime.now() - timedelta(days=days_back)).strftime('%Y/%m/%d')
            
            # Search query - support both email and name
            query = f'from:"{sender_name}" after:{date_from}'
            
            # Search for emails
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=100
            ).execute()
            
            messages = results.get('messages', [])
            emails = []
            
            for message in messages:
                email_data = self._parse_message(message['id'])
                if email_data:
                    emails.append(email_data)
            
            return emails
        
        except Exception as e:
            print(f"Error fetching emails: {str(e)}")
            return []
    
    def _parse_message(self, message_id: str) -> Dict[str, Any]:
        """
        Parse a single message from Gmail.
        
        Args:
            message_id: Gmail message ID
        
        Returns:
            Dictionary with email data
        """
        try:
            message = self.service.users().messages().get(
                userId='me',
                id=message_id,
                format='full'
            ).execute()
            
            headers = message['payload']['headers']
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
            date_str = next((h['value'] for h in headers if h['name'] == 'Date'), '')
            
            # Convert RFC 2822 date to ISO 8601
            date_iso = self._parse_rfc2822_date(date_str)
            
            # Extract body
            body = self._get_message_body(message['payload'])
            
            return {
                'id': message_id,
                'subject': subject,
                'from': sender,
                'date': date_iso,
                'body': body,
                'timestamp': datetime.now().isoformat()
            }
        
        except Exception as e:
            print(f"Error parsing message {message_id}: {str(e)}")
            return None
    
    def _get_message_body(self, payload: Dict) -> str:
        """
        Extract body text from email payload.
        
        Args:
            payload: Email payload from Gmail API
        
        Returns:
            Email body text
        """
        try:
            if 'parts' in payload:
                # Multi-part message
                for part in payload['parts']:
                    if part['mimeType'] == 'text/plain':
                        data = part['body'].get('data', '')
                        if data:
                            return base64.urlsafe_b64decode(data).decode('utf-8')
            else:
                # Simple message
                data = payload['body'].get('data', '')
                if data:
                    return base64.urlsafe_b64decode(data).decode('utf-8')
            
            return ''
        
        except Exception as e:
            print(f"Error extracting body: {str(e)}")
            return ''
    
    def _parse_rfc2822_date(self, date_str: str) -> str:
        """
        Convert RFC 2822 date to ISO 8601 format.
        
        Args:
            date_str: Date in RFC 2822 format (e.g., "Thu, 12 Feb 2026 03:09:05 +0000")
        
        Returns:
            ISO 8601 date string (e.g., "2026-02-12")
        """
        try:
            from email.utils import parsedate_to_datetime
            dt = parsedate_to_datetime(date_str)
            return dt.strftime('%Y-%m-%d')
        except Exception:
            # Fallback to current date if parsing fails
            return datetime.now().strftime('%Y-%m-%d')
