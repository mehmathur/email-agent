# Email Agent - Gmail to Notion/Google Sheets Sync

An automated Python agent that fetches emails from a specific sender in Gmail and syncs them to multiple destinations with intelligent categorization.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## Features

✨ **Email Management**
- Automatically fetch emails from specific Gmail sender
- Full email body extraction (supports plain text and HTML)
- Smart deduplication by subject

🏷️ **Intelligent Categorization**
- Case Studies
- AI Learning
- Career advice
- Transactions
- Job Postings
- Others

📊 **Multi-Destination Sync**
- **Notion**: Full-featured database with formatted email pages
- **Google Sheets**: Quick spreadsheet view
- **Automatic deduplication** on both platforms

⏰ **Automated Scheduling**
- Configurable sync interval (default: 24 hours)
- macOS LaunchAgent integration (works through sleep/wake cycles)
- Cron scheduling support
- Manual sync on demand

## Project Structure

```
.
├── src/
│   ├── agent.py                 # Main orchestrator
│   ├── gmail_client.py          # Gmail API integration
│   ├── sheets_syncer.py         # Google Sheets sync
│   ├── notion_syncer.py         # Notion sync
│   └── email_categorizer.py     # Email categorization logic
├── config/                       # API credentials (gitignored)
├── .env.example                 # Configuration template
├── requirements.txt             # Python dependencies
├── setup_sheets.py              # Google Sheets OAuth setup
├── run_daemon.py                # Continuous sync runner
├── sync_agent.sh                # Shell script for cron/launchd
├── com.emailagent.sync.plist   # macOS LaunchAgent config
└── README.md                    # This file
```

## Prerequisites

- **Python 3.8+**
- **Gmail account** with API access
- **Notion workspace** (optional)
- **Google Sheets account** (optional)
- At least one destination (Notion or Sheets) configured

## Quick Start

### 1. Clone and Install Dependencies

```bash
git clone https://github.com/yourusername/email-agent.git
cd email-agent
pip install -r requirements.txt
```

### 2. Set Up Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (e.g., "Email Agent")
3. Enable the **Gmail API**
4. Go to "OAuth consent screen" → configure as "External" user type
5. Go to "Credentials" → Create "OAuth client ID" (Application type: Desktop)
6. Download the JSON file and save as `config/credentials.json`

### 3. Configure .env

```bash
cp .env.example .env
```

Edit `.env` and fill in:
- `SENDER_NAME`: Email address to sync from (e.g., `mypminterview@substack.com`)
- `GOOGLE_SHEETS_ID` (optional): Your sheet ID from the URL
- `NOTION_TOKEN` (optional): Your Notion API token
- `NOTION_DATABASE_ID` (optional): Your Notion database ID

### 4. (Optional) Set Up Google Sheets

```bash
python setup_sheets.py
# Follow the browser login flow
# Then update GOOGLE_SHEETS_ID in .env
```

### 5. (Optional) Set Up Notion

1. Go to [Notion Developers](https://www.notion.com/my-integrations)
2. Create a new integration
3. Copy the API token to `.env` as `NOTION_TOKEN`
4. Create a database in Notion with these properties:
   - **Subject** (Title)
   - **From** (Text)
   - **Date** (Date)
   - **Category** (Select: Case Studies, AI Learning, Career, Transactions, Job Posting, Others)
   - **Synced At** (Date)
5. Share the database with your integration
6. Copy the database ID (from URL: `https://www.notion.so/{DATABASE_ID}`) to `.env`

### 6. Test

```bash
cd src
python -c "from agent import EmailAgent; EmailAgent().run_once()"
```

Should see output like:
```
Initializing email agent...
✓ Gmail client initialized
✓ Google Sheets syncer initialized
✓ Notion syncer initialized

[2026-02-18 12:34:56] Starting email sync...
Found 50 total emails from 'sender@example.com'
Syncing 3 email(s):
  - AI Learning: 1
  - Case Studies: 2
Synced 3 emails to Google Sheets
Synced 2 emails to Notion
Sync completed successfully
```

## Usage

### Manual Sync

```bash
./sync_agent.sh
```

### Continuous Sync (Option A: Daemon)

```bash
python run_daemon.py
```
Runs continuously, syncs every 24 hours (keep terminal open).

### Scheduled Sync (Option B: macOS LaunchAgent)

1. Edit `com.emailagent.sync.plist`:
   - Replace `/path/to/EmailAgent` with your actual project path
   - Run: `pwd` to get the full path

2. Install:
   ```bash
   cp com.emailagent.sync.plist ~/Library/LaunchAgents/
   launchctl load ~/Library/LaunchAgents/com.emailagent.sync.plist
   ```

3. Verify:
   ```bash
   launchctl list | grep emailagent
   ```

4. View logs:
   ```bash
   tail -f /tmp/emailagent.log
   ```

### Scheduled Sync (Option C: Cron)

```bash
crontab -e
# Add this line to run daily at 11 AM:
0 11 * * * /path/to/email-agent/sync_agent.sh >> /tmp/emailagent_cron.log 2>&1
```

## Monitoring & Debugging

### View Logs

**LaunchAgent:**
```bash
tail -f /tmp/emailagent.log
```

**Cron:**
```bash
tail -f /tmp/emailagent_cron.log
```

### Check Scheduling Status

```bash
# LaunchAgent
launchctl list | grep emailagent

# Cron
crontab -l
```

### Test Gmail Authentication

```bash
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from gmail_client import GmailClient
client = GmailClient('config/credentials.json', 'config/token.pickle')
print("✓ Gmail client connected")
EOF
```

## Email Categorization

The agent uses keyword-based categorization with this priority:

1. **Case Studies** - Keywords: case study, teardown, product analysis, etc.
2. **AI Learning** - Keywords: ai, machine learning, llm, gpt, etc.
3. **Career** - Keywords: career, resume, interview tips, etc.
4. **Transactions** - Keywords: receipt, payment, invoice, etc.
5. **Job Posting** - Heuristic detection (3+ job keywords or subject+action words)
6. **Others** - Everything else

## Troubleshooting

### "Worksheet not initialized" Error

```bash
python setup_sheets.py
# Update GOOGLE_SHEETS_ID in .env
```

### Gmail Authentication Fails

Delete cached token and re-authenticate:
```bash
rm config/token.pickle
# Run agent again - browser will prompt
```

### Cron Job Not Running

1. Check if executable:
   ```bash
   chmod +x sync_agent.sh
   ```

2. Verify cron is active:
   ```bash
   ps aux | grep cron
   crontab -l
   ```

3. Check cron logs (macOS):
   ```bash
   log stream --predicate 'process == "cron"' --level debug
   ```

### LaunchAgent Not Running

1. Reload configuration:
   ```bash
   launchctl unload ~/Library/LaunchAgents/com.emailagent.sync.plist
   launchctl load ~/Library/LaunchAgents/com.emailagent.sync.plist
   ```

2. Check status:
   ```bash
   launchctl list | grep emailagent
   tail -f /tmp/emailagent.error.log
   ```

### No Emails Found

- Check `SENDER_NAME` matches exactly
- Verify `DAYS_BACK` setting (default 365)
- Ensure Gmail API has access to your mailbox

## Configuration Reference

| Variable | Default | Description |
|----------|---------|-------------|
| `GMAIL_CREDENTIALS_PATH` | `config/credentials.json` | Path to Gmail OAuth credentials |
| `GMAIL_TOKEN_PATH` | `config/token.pickle` | Path for Gmail token cache |
| `GOOGLE_SHEETS_ID` | - | Google Sheets ID (optional) |
| `NOTION_TOKEN` | - | Notion API token (optional) |
| `NOTION_DATABASE_ID` | - | Notion database ID (optional) |
| `SYNC_INTERVAL_HOURS` | 24 | Sync interval in hours |
| `DAYS_BACK` | 365 | How many days back to fetch |
| `SENDER_NAME` | - | Email sender to filter (required) |
| `CATEGORIES` | (all) | Categories to sync (comma-separated) |

## Performance Notes

- **First sync**: May be slower (fetches up to 100 emails)
- **Subsequent syncs**: Fast (only new emails fetched)
- **Deduplication**: By subject on both platforms
- **Rate limiting**: Respects Gmail and Notion API quotas

## Limitations

- Gmail API limited to 100 emails per query
- Plain-text email bodies only (no HTML formatting)
- Notion block size limit (splits large bodies into chunks)
- Requires laptop to be awake for cron jobs (use LaunchAgent for reliability)

## Contributing

Contributions welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests

## License

MIT License - see LICENSE file for details

## Security

⚠️ **Important:** Never commit:
- `.env` file
- `config/credentials.json`
- `config/token.pickle`

These are already in `.gitignore` — don't override it.

## Support

For issues:
1. Check [Troubleshooting](#troubleshooting) section
2. Review logs in `/tmp/`
3. Open a GitHub issue with error details

---

**Built for efficient email management and automation.**
