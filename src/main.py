"""
Main Orchestrator
Coordinates Gmail fetching, parsing, and Sheets logging.
"""

import os
import json
import sys

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import STATE_FILE
from src.gmail_service import GmailService
from src.sheets_service import SheetsService
from src.email_parser import EmailParser


def load_state() -> set:
    """
    Load processed message IDs from state file.
    
    Returns:
        Set of previously processed message IDs.
    """
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, 'r') as f:
                data = json.load(f)
                return set(data.get('processed_ids', []))
        except (json.JSONDecodeError, IOError):
            print("Warning: Could not load state file. Starting fresh.")
    return set()


def save_state(processed_ids: set) -> None:
    """
    Save processed message IDs to state file.
    
    Args:
        processed_ids: Set of all processed message IDs.
    """
    with open(STATE_FILE, 'w') as f:
        json.dump({'processed_ids': list(processed_ids)}, f, indent=2)
    print(f"State saved: {len(processed_ids)} processed IDs.")


def main():
    """
    Main execution flow:
    1. Authenticate with Gmail
    2. Fetch unread emails
    3. Filter out already processed emails
    4. Parse email data
    5. Append to Google Sheets
    6. Mark emails as read
    7. Update state file
    """
    print("=" * 50)
    print("Gmail to Google Sheets Automation")
    print("=" * 50)
    
    # Load previously processed IDs
    processed_ids = load_state()
    print(f"Loaded {len(processed_ids)} previously processed IDs.")
    
    # Initialize Gmail service and authenticate
    gmail = GmailService()
    gmail.authenticate()
    
    # Fetch unread emails
    print("\nFetching unread emails...")
    unread_emails = gmail.fetch_unread_emails()
    
    if not unread_emails:
        print("No new emails to process. Exiting.")
        return
    
    # Filter out already processed emails
    new_emails = [
        email for email in unread_emails 
        if email['id'] not in processed_ids
    ]
    
    if not new_emails:
        print("All fetched emails were already processed. Exiting.")
        return
    
    print(f"Found {len(new_emails)} new email(s) to process.")
    
    # Initialize Sheets service (reuse Gmail credentials)
    sheets = SheetsService(gmail.credentials)
    sheets.ensure_headers()
    
    # Parse emails and prepare rows
    parser = EmailParser()
    rows = []
    new_ids = []
    
    for email in new_emails:
        parsed = parser.parse_email(email)
        rows.append([
            parsed['message_id'],
            parsed['from'],
            parsed['subject'],
            parsed['date'],
            parsed['body']
        ])
        new_ids.append(parsed['message_id'])
    
    # Append to Google Sheets
    print("\nAppending emails to Google Sheets...")
    sheets.append_emails(rows)
    
    # Mark emails as read
    print("\nMarking emails as read...")
    gmail.mark_multiple_as_read(new_ids)
    
    # Update state with newly processed IDs
    processed_ids.update(new_ids)
    save_state(processed_ids)
    
    print("\n" + "=" * 50)
    print(f"SUCCESS: Processed {len(new_ids)} new email(s).")
    print("=" * 50)


if __name__ == '__main__':
    main()