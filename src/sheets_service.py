"""
Google Sheets Service Module
Handles OAuth 2.0 authentication and data appending to Google Sheets.
"""

import os
from typing import List, Optional
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build, Resource

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SPREADSHEET_ID, SHEET_NAME


class SheetsService:
    """
    Google Sheets API service wrapper for appending email data.
    """
    
    def __init__(self, credentials: Credentials):
        """
        Initialize Sheets service with existing credentials.
        
        Args:
            credentials: Valid OAuth credentials (reuse from Gmail auth).
        """
        self.service: Resource = build('sheets', 'v4', credentials=credentials)
        self.spreadsheet_id = SPREADSHEET_ID
        self.sheet_name = SHEET_NAME
    
    def ensure_headers(self) -> None:
        """
        Ensure the sheet has proper headers. Creates them if missing.
        """
        headers = ['Message ID', 'From', 'Subject', 'Date', 'Body']
        
        try:
            # Check if sheet has any data
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range=f'{self.sheet_name}!A1:E1'
            ).execute()
            
            existing = result.get('values', [])
            
            if not existing or existing[0] != headers:
                # Write headers
                self.service.spreadsheets().values().update(
                    spreadsheetId=self.spreadsheet_id,
                    range=f'{self.sheet_name}!A1:E1',
                    valueInputOption='RAW',
                    body={'values': [headers]}
                ).execute()
                print("Headers added to sheet.")
                
        except Exception as e:
            print(f"Error ensuring headers: {e}")
            raise
    
    def append_emails(self, email_rows: List[List[str]]) -> int:
        """
        Append email data rows to the Google Sheet.
        
        Args:
            email_rows: List of rows, each containing 
                        [message_id, from, subject, date, body]
        
        Returns:
            Number of rows appended.
        """
        if not email_rows:
            print("No emails to append.")
            return 0
        
        try:
            # Append rows after the last row with data
            result = self.service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id,
                range=f'{self.sheet_name}!A:E',
                valueInputOption='RAW',
                insertDataOption='INSERT_ROWS',
                body={'values': email_rows}
            ).execute()
            
            updated_rows = result.get('updates', {}).get('updatedRows', 0)
            print(f"Appended {updated_rows} row(s) to Google Sheets.")
            return updated_rows
            
        except Exception as e:
            print(f"Error appending to sheet: {e}")
            raise
    
    def get_existing_message_ids(self) -> set:
        """
        Fetch all message IDs already in the sheet to prevent duplicates.
        
        Returns:
            Set of message IDs already logged.
        """
        try:
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range=f'{self.sheet_name}!A:A'
            ).execute()
            
            values = result.get('values', [])
            # Skip header row, get all message IDs
            return {row[0] for row in values[1:] if row}
            
        except Exception as e:
            print(f"Error fetching existing IDs: {e}")
            return set()