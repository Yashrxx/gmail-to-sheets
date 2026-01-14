# Gmail to Google Sheets Automation

Automatically fetch unread emails from Gmail and log them to Google Sheets using OAuth 2.0.

## 🏗️ Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   Gmail API     │────▶│  Python Script   │────▶│  Google Sheets  │
│  (OAuth 2.0)    │     │   (Orchestrator) │     │      API        │
└─────────────────┘     └──────────────────┘     └─────────────────┘
         │                       │                        │
         │                       ▼                        │
         │              ┌──────────────────┐              │
         └──────────────│   state.json     │──────────────┘
                        │ (Deduplication)  │
                        └──────────────────┘
```

## 📁 Project Structure

```
gmail-to-sheets/
├── src/
│   ├── gmail_service.py    # Gmail OAuth + email fetching
│   ├── sheets_service.py   # Google Sheets operations
│   ├── email_parser.py     # Email header/body extraction
│   └── main.py             # Main orchestrator
├── credentials/
│   └── credentials.json    # OAuth credentials (gitignored)
├── config.py               # Configuration settings
├── state.json              # Processed message IDs
├── requirements.txt        # Python dependencies
├── .gitignore
└── README.md
```

## 🔐 OAuth 2.0 Flow

This project uses the **Desktop Application** OAuth flow:

1. **First Run**: Opens browser for Google login consent
2. **Authorization**: User grants Gmail + Sheets permissions  
3. **Token Storage**: Access/refresh tokens saved to `credentials/token.json`
4. **Subsequent Runs**: Tokens auto-refresh, no user interaction needed

### Required Scopes

- `gmail.modify` - Read emails and modify labels (mark as read)
- `spreadsheets` - Read/write to Google Sheets

## 🚫 Duplicate Prevention

Two-layer deduplication ensures no duplicate rows:

### Layer 1: Local State File
- `state.json` stores all processed Gmail message IDs
- Checked before processing each email
- Persists across script runs

### Layer 2: Sheet Validation (Backup)
- `SheetsService.get_existing_message_ids()` queries column A
- Prevents duplicates if state file is lost

## 🚀 Setup Instructions

### 1. Google Cloud Console Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select existing)
3. Enable these APIs:
   - Gmail API
   - Google Sheets API

4. Configure OAuth Consent Screen:
   - User Type: External (or Internal for Workspace)
   - Add scopes: `gmail.modify`, `spreadsheets`
   - Add your email as a test user

5. Create OAuth Credentials:
   - Go to Credentials → Create Credentials → OAuth Client ID
   - Application Type: **Desktop Application**
   - Download the JSON file

### 2. Project Setup

```bash
# Clone/create the project directory
mkdir gmail-to-sheets && cd gmail-to-sheets

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create credentials directory
mkdir credentials

# Move your OAuth credentials
mv ~/Downloads/client_secret_*.json credentials/credentials.json
```

### 3. Google Sheets Setup

1. Create a new Google Sheet
2. Copy the Spreadsheet ID from the URL:
   ```
   https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit
   ```
3. Update `config.py` with your Spreadsheet ID

### 4. Run the Script

```bash
python src/main.py
```

On first run:
- Browser opens for OAuth consent
- Grant permissions
- Script processes unread emails

## ⚙️ Configuration

Edit `config.py`:

```python
SPREADSHEET_ID = 'your-spreadsheet-id-here'
SHEET_NAME = 'Emails'  # Target sheet tab name
MAX_RESULTS = 100      # Max emails per run
```

## 📊 Output Format

| Message ID | From | Subject | Date | Body |
|------------|------|---------|------|------|
| 18abc123... | sender@example.com | Hello | 2024-01-15 10:30:00 | Email content... |

## ⚠️ Known Limitations

1. **Rate Limits**: Gmail API has quotas; script handles up to 100 emails/run
2. **Body Truncation**: Long email bodies truncated to 5000 chars
3. **HTML Fallback**: Plain text preferred; HTML tags stripped if no text/plain
4. **Single Account**: Designed for single Gmail account
5. **OAuth Expiry**: Tokens refresh automatically but may require re-auth after 7 days if not run

## 🔧 Troubleshooting

### "Credentials file not found"
Ensure `credentials/credentials.json` exists with OAuth client data.

### "Access Denied" Error
- Verify your email is added as a test user in OAuth consent screen
- Check that both API are enabled in Google Cloud

### "Invalid Spreadsheet ID"
- Confirm the ID in `config.py` matches your sheet URL
- Ensure the authenticated user has edit access to the sheet

### Token Refresh Issues
Delete `credentials/token.json` and re-run to re-authenticate.

## 📄 License

MIT License - Feel free to modify and distribute.