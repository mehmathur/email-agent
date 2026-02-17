"""Main email agent that orchestrates fetching and syncing emails."""

import os
import time
import schedule
from typing import Optional
from pathlib import Path
from dotenv import load_dotenv
from gmail_client import GmailClient
from sheets_syncer import GoogleSheetsSyncer
from notion_syncer import NotionSyncer
from email_categorizer import EmailCategorizer


class EmailAgent:
    """Main agent for managing email sync."""
    
    def __init__(self):
        """Initialize the email agent with configuration."""
        # Load .env from parent directory if running from src/
        project_root = Path(__file__).parent.parent
        env_path = project_root / '.env'
        load_dotenv(env_path)
        
        self.gmail_credentials = os.getenv('GMAIL_CREDENTIALS_PATH')
        self.gmail_token = os.getenv('GMAIL_TOKEN_PATH')
        self.sheets_id = os.getenv('GOOGLE_SHEETS_ID')
        self.notion_token = os.getenv('NOTION_TOKEN')
        self.notion_db_id = os.getenv('NOTION_DATABASE_ID')
        self.sync_interval = int(os.getenv('SYNC_INTERVAL_HOURS', 24))
        self.days_back = int(os.getenv('DAYS_BACK', 365))
        self.sender_name = os.getenv('SENDER_NAME', 'mypminterview@substack.com')
        # keep all emails including job postings; categorizer will mark them as 'Job Posting'
        # self.exclude_job_postings is intentionally not used
        
        # Make paths absolute if they're relative
        if self.gmail_credentials and not os.path.isabs(self.gmail_credentials):
            self.gmail_credentials = str(project_root / self.gmail_credentials)
        if self.gmail_token and not os.path.isabs(self.gmail_token):
            self.gmail_token = str(project_root / self.gmail_token)
        
        # Initialize clients
        self.gmail_client: Optional[GmailClient] = None
        self.sheets_syncer: Optional[GoogleSheetsSyncer] = None
        self.notion_syncer: Optional[NotionSyncer] = None
        
        self._initialize_clients()
    
    def _initialize_clients(self):
        """Initialize all API clients."""
        print("Initializing email agent...")
        
        # Initialize Gmail client
        try:
            self.gmail_client = GmailClient(self.gmail_credentials, self.gmail_token)
            print("✓ Gmail client initialized")
        except Exception as e:
            print(f"✗ Failed to initialize Gmail client: {str(e)}")
        
        # Initialize Google Sheets syncer
        if self.sheets_id:
            try:
                self.sheets_syncer = GoogleSheetsSyncer(self.sheets_id)
                print("✓ Google Sheets syncer initialized")
            except Exception as e:
                print(f"✗ Failed to initialize Google Sheets syncer: {str(e)}")
        
        # Initialize Notion syncer
        if self.notion_token and self.notion_db_id:
            try:
                self.notion_syncer = NotionSyncer(self.notion_token, self.notion_db_id)
                print("✓ Notion syncer initialized")
            except Exception as e:
                print(f"✗ Failed to initialize Notion syncer: {str(e)}")
        
        if not self.sheets_syncer and not self.notion_syncer:
            print("⚠ Warning: No sync destinations configured")
    
    def sync_emails(self):
        """Fetch emails and sync to all configured destinations."""
        print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Starting email sync...")
        
        if not self.gmail_client:
            print("Gmail client not initialized")
            return
        
        # Fetch emails
        emails = self.gmail_client.fetch_emails_from_sender(
            self.sender_name,
            self.days_back
        )
        
        if not emails:
            print(f"No emails found from '{self.sender_name}'")
            return
        
        print(f"Found {len(emails)} total emails from '{self.sender_name}'")
        
        # Categorize emails (include Job Posting as its own category)
        categorized_emails = []

        for email in emails:
            EmailCategorizer.process_email(email)
            categorized_emails.append(email)

        if not categorized_emails:
            print("No emails to sync")
            return

        print(f"Syncing {len(categorized_emails)} email(s):")
        
        # Group by category for display
        by_category = {}
        for email in categorized_emails:
            cat = email.get('category', 'Others')
            by_category[cat] = by_category.get(cat, 0) + 1
        
        for cat, count in sorted(by_category.items()):
            print(f"  - {cat}: {count}")
        
        # Sync to Google Sheets
        if self.sheets_syncer:
            try:
                self.sheets_syncer.sync_emails(categorized_emails)
            except Exception as e:
                print(f"Error syncing to Google Sheets: {str(e)}")
        
        # Sync to Notion
        if self.notion_syncer:
            try:
                self.notion_syncer.sync_emails(categorized_emails)
            except Exception as e:
                print(f"Error syncing to Notion: {str(e)}")
        
        print("Sync completed successfully")
    
    def start(self, daemon: bool = True):
        """
        Start the email agent scheduler.
        
        Args:
            daemon: Run as daemon (background) process
        """
        print(f"Email Agent started - syncing every {self.sync_interval} hour(s)")
        print(f"Sender filter: '{self.sender_name}'")
        print("Press Ctrl+C to stop...\n")
        
        # Schedule the sync job
        schedule.every(self.sync_interval).hours.do(self.sync_emails)
        
        # Run initial sync
        self.sync_emails()
        
        # Start scheduler loop
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            print("\n\nEmail Agent stopped")
    
    def run_once(self):
        """Run a single sync cycle (useful for testing)."""
        self.sync_emails()


if __name__ == '__main__':
    agent = EmailAgent()
    agent.start()
