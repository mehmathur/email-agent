"""
Setup Google Sheets integration for the Email Agent.

This script guides you through setting up Google Sheets OAuth for the agent.
"""

import os
import sys
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow
import pickle

def setup_google_sheets():
    """Guide user through Google Sheets OAuth setup."""
    print("=" * 60)
    print("Google Sheets Integration Setup")
    print("=" * 60)
    
    # Use Gmail credentials (they have Sheets API scope too)
    project_root = Path(__file__).parent
    creds_path = project_root / "config" / "credentials.json"
    token_path = Path.home() / ".config/gspread/token.pickle"
    token_path.parent.mkdir(parents=True, exist_ok=True)
    
    if not creds_path.exists():
        print(f"\n✗ Error: credentials.json not found at {creds_path}")
        print("\nPlease ensure:")
        print("  1. You've downloaded your credentials.json from Google Cloud Console")
        print("  2. Saved it to: config/credentials.json")
        return
    
    scopes = ['https://www.googleapis.com/auth/spreadsheets',
              'https://www.googleapis.com/auth/drive']
    
    try:
        print("\n1. Authenticating with Google Sheets...")
        print("   (A browser window will open)\n")
        
        # Run OAuth flow
        flow = InstalledAppFlow.from_client_secrets_file(
            str(creds_path), scopes)
        creds = flow.run_local_server(port=0)
        
        # Save credentials
        token_path.parent.mkdir(parents=True, exist_ok=True)
        with open(token_path, 'wb') as f:
            pickle.dump(creds, f)
        
        print("✓ Successfully authenticated with Google Sheets!")
        print(f"✓ Credentials saved to: {token_path}")
        
        # Try to connect and list sheets
        print("\n2. Testing connection...")
        try:
            import gspread
            client = gspread.authorize(creds)
            spreadsheets = client.openall()
            
            print(f"✓ Found {len(spreadsheets)} spreadsheet(s):")
            for i, sheet in enumerate(spreadsheets[:10], 1):
                print(f"   {i}. {sheet.title}")
                print(f"      ID: {sheet.id}")
        except Exception as e:
            print(f"   (Could not list spreadsheets: {e})")
        
        print("\n3. To use with the agent:")
        print("   - Copy your sheet ID")
        print("   - Update GOOGLE_SHEETS_ID in .env")
        print("   - Run: python3 src/agent.py")
        
    except Exception as e:
        print(f"\n✗ Authentication failed: {e}")
        print("\nTroubleshooting:")
        print("  - Ensure Desktop OAuth credentials exist at: config/credentials.json")
        print("  - Ensure Google Sheets & Drive APIs are enabled in your project")
        print("  - Try running this script again")

if __name__ == '__main__':
    setup_google_sheets()
