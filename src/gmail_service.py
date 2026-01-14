"""
Gmail Service Module
Handles OAuth 2.0 authentication and email fetching from Gmail API.
"""

import os
import pickle
from typing import List, Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build, Resource

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SCOPES, CREDENTIALS_FILE, TOKEN_FILE, MAX_RESULTS


class GmailService:
    """
    Gmail API service wrapper for OAuth authentication and email operations.
    """
    
    def __init__(self):
        self.service: Optional[Resource] = None
        self.credentials: Optional[Credentials] = None
    
    def authenticate(self) -> None:
        """
        Authenticate with Gmail API using OAuth 2.0 Desktop flow.
        Reuses existing tokens if available and valid.
        """
        creds = None
        
        # Load existing token if available
        if os.path.exists(TOKEN_FILE):
            with open(TOKEN_FILE, 'rb') as token:
                creds = pickle.load(token)
        
        # Refresh or create new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                print("Refreshing expired token...")
                creds.refresh(Request())
            else:
                if not os.path.exists(CREDENTIALS_FILE):
                    raise FileNotFoundError(
                        f"Credentials file not found: {CREDENTIALS_FILE}\n"
                        "Please download OAuth credentials from Google Cloud Console."
                    )
                
                print("Starting OAuth flow...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    CREDENTIALS_FILE, SCOPES
                )
                creds = flow.run_local_server(port=0)
            
            # Save token for future runs
            os.makedirs(os.path.dirname(TOKEN_FILE), exist_ok=True)
            with open(TOKEN_FILE, 'wb') as token:
                pickle.dump(creds, token)
            print("Token saved successfully.")
        
        self.credentials = creds
        self.service = build('gmail', 'v1', credentials=creds)
        print("Gmail API authenticated successfully.")
    
    def fetch_unread_emails(self) -> List[dict]:
        """
        Fetch all unread emails from the inbox.
        
        Returns:
            List of message dictionaries with full email data.
        """
        if not self.service:
            raise RuntimeError("Gmail service not authenticated. Call authenticate() first.")
        
        messages = []
        
        # Query for unread emails in inbox
        query = 'is:unread in:inbox'
        
        try:
            # Get list of message IDs
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=MAX_RESULTS
            ).execute()
            
            message_refs = results.get('messages', [])
            
            if not message_refs:
                print("No unread emails found.")
                return []
            
            print(f"Found {len(message_refs)} unread email(s).")
            
            # Fetch full message data for each
            for msg_ref in message_refs:
                msg_data = self.service.users().messages().get(
                    userId='me',
                    id=msg_ref['id'],
                    format='full'
                ).execute()
                messages.append(msg_data)
            
            return messages
            
        except Exception as e:
            print(f"Error fetching emails: {e}")
            raise
    
    def mark_as_read(self, message_id: str) -> None:
        """
        Mark a specific email as read by removing the UNREAD label.
        
        Args:
            message_id: The Gmail message ID to mark as read.
        """
        if not self.service:
            raise RuntimeError("Gmail service not authenticated.")
        
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
        except Exception as e:
            print(f"Error marking message {message_id} as read: {e}")
            raise
    
    def mark_multiple_as_read(self, message_ids: List[str]) -> None:
        """
        Mark multiple emails as read.
        
        Args:
            message_ids: List of Gmail message IDs to mark as read.
        """
        for msg_id in message_ids:
            self.mark_as_read(msg_id)
        print(f"Marked {len(message_ids)} email(s) as read.")