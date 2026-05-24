---
name: gmail-watcher
description: Monitors Gmail inbox for new important emails and creates action files in Needs_Action folder. Supports keyword filtering for urgent messages like invoice, payment, urgent, asap. Use when monitoring Gmail, processing emails, or when user mentions email monitoring or inbox automation.
---

# Gmail Inbox Monitoring

Automatically monitor Gmail and create action files for important emails.

## Prerequisites

1. **Google Cloud Project** with Gmail API enabled
2. **OAuth 2.0 Credentials** (credentials.json)
3. **Python 3.13+**

## Setup

### Step 1: Enable Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create new project or select existing
3. Enable Gmail API
4. Create OAuth 2.0 credentials
5. Download `credentials.json`

### Step 2: Install Dependencies

```bash
cd .qwen/skills/gmail-watcher/scripts
pip install -r requirements.txt
```

### Step 3: Authorize Gmail Access

```bash
# First run will open browser for authorization
python gmail_watcher.py --authorize
```

### Step 4: Configure

Edit `config.json`:

```json
{
  "vault_path": "/path/to/AI_Employee_Vault",
  "check_interval": 120,
  "keywords": ["urgent", "invoice", "payment", "asap"],
  "label_filter": "IMPORTANT"
}
```

## Usage

### Start Watcher

```bash
# Start monitoring Gmail
python gmail_watcher.py ./AI_Employee_Vault

# Or with config file
python gmail_watcher.py --config config.json
```

### Run as Daemon (PM2)

```bash
# Install PM2
npm install -g pm2

# Start watcher
pm2 start gmail_watcher.py --interpreter python3 --name "gmail-watcher"

# Save PM2 config (auto-start on reboot)
pm2 save
pm2 startup
```

## How It Works

1. **Connects to Gmail API** using OAuth 2.0
2. **Polls every 2 minutes** for new unread emails
3. **Filters by keywords** (urgent, invoice, payment, etc.)
4. **Creates action files** in `Needs_Action/` folder
5. **Tracks processed emails** to avoid duplicates

## Action File Format

Created files look like:

```markdown
---
type: email
from: client@example.com
subject: Urgent: Invoice Payment
received: 2026-03-14T12:00:00Z
priority: high
status: pending
---

## Email Content

[Email body text...]

## Suggested Actions
- [ ] Reply to sender
- [ ] Process payment
- [ ] Archive after processing
```

## Logs

Logs are saved to:
```
AI_Employee_Vault/Logs/gmail_watcher_YYYY-MM-DD.log
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Authorization fails | Delete `token.json` and re-authorize |
| No emails detected | Check Gmail API is enabled |
| Rate limit errors | Increase check_interval |
| Credentials error | Verify credentials.json path |

## Security Notes

- **Never commit** `credentials.json` or `token.json` to git
- Store credentials in secure location
- Rotate credentials monthly
- Use app-specific passwords if 2FA enabled

## Files

```
gmail-watcher/
├── SKILL.md              # This file
├── scripts/
│   ├── gmail_watcher.py  # Main watcher script
│   ├── requirements.txt  # Python dependencies
│   └── config.json       # Configuration
└── references/
    └── gmail-api-setup.md  # Setup guide
```

## Example Output

```
2026-03-14 12:00:00 - GmailWatcher - INFO - Starting GmailWatcher
2026-03-14 12:00:00 - GmailWatcher - INFO - Checking for new emails...
2026-03-14 12:00:01 - GmailWatcher - INFO - Found 2 new emails
2026-03-14 12:00:01 - GmailWatcher - INFO - Created action file: EMAIL_18abc123.md
2026-03-14 12:00:01 - GmailWatcher - INFO - Created action file: EMAIL_19def456.md
```

## Stop Watcher

```bash
# If running directly: Ctrl+C

# If running with PM2
pm2 stop gmail-watcher
pm2 delete gmail-watcher
```

---

*Gmail Watcher Skill v0.1 - Silver Tier*
