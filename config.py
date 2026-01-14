"""
Configuration settings for Gmail to Sheets automation.
Contains OAuth scopes, spreadsheet ID, and file paths.
"""

# OAuth 2.0 Scopes
# - Gmail: Read and modify messages (to mark as read)
# - Sheets: Read and write spreadsheet data
SCOPES = [
    'https://www.googleapis.com/auth/gmail.modify',
    'https://www.googleapis.com/auth/spreadsheets'
]

# Google Sheets Configuration
# Replace with your actual spreadsheet ID from the URL:
# https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit
SPREADSHEET_ID = '1a1MIFQTRitJZ7DgfIEEdv1EWuu_g9HKYmYT9N_UVf80'

# Sheet name where emails will be logged
SHEET_NAME = 'Emails'

# File paths
CREDENTIALS_FILE = 'credentials/credentials.json'
TOKEN_FILE = 'credentials/token.json'
STATE_FILE = 'state.json'

# Email processing settings
MAX_RESULTS = 100  # Maximum emails to fetch per run