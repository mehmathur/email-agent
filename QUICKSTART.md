# Quick Start Guide

Get the Email Agent running in 5 minutes.

## Prerequisites

- Python 3.8+
- Gmail account
- (Optional) Notion account or Google Sheets

## Step 1: Clone Repository

```bash
git clone https://github.com/yourusername/email-agent.git
cd email-agent
```

## Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 3: Set Up Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create project → "Email Agent"
3. Enable **Gmail API**
4. Create **OAuth 2.0 Desktop** credentials
5. Download and save as `config/credentials.json`

## Step 4: Configure

```bash
cp .env.example .env
```

Edit `.env`:
```env
SENDER_NAME=your-sender@example.com
GOOGLE_SHEETS_ID=your-sheet-id-here    # optional
NOTION_TOKEN=your-token                # optional
NOTION_DATABASE_ID=your-db-id          # optional
```

## Step 5: Test

```bash
python3 src/agent.py
```

Or run once:
```bash
cd src
python3 -c "from agent import EmailAgent; EmailAgent().run_once()"
```

## Next Steps

- **Daily sync via Daemon**: `python run_daemon.py`
- **Schedule with LaunchAgent** (macOS): See README.md
- **Schedule with Cron**: See README.md
- **Google Sheets setup**: `python setup_sheets.py`

## Troubleshooting

**Gmail not connecting?**
```bash
rm config/token.pickle
# Run again to re-authenticate
```

**Need help?**
- See README.md for detailed setup
- Check `/tmp/emailagent.log` for errors

That's it! Your agent is now syncing emails. 🎉
