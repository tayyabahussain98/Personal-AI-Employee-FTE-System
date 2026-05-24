---
name: linkedin-watcher
description: Automatically posts business updates on LinkedIn for promotion and sales generation. Creates scheduled posts, generates business content, and posts updates automatically. Use when posting to LinkedIn, scheduling social media, generating business content, or when user mentions LinkedIn, social media, or business promotion.
---

# LinkedIn Business Automation

Automatically post business updates on LinkedIn to generate sales and engagement.

## Prerequisites

1. **LinkedIn Account** - Active profile with business connections
2. **Playwright MCP Skill** - For browser automation (recommended)
3. **OR LinkedIn API Access** - For API-based posting
4. **Python 3.13+**

## Setup

### Option 1: Browser Automation (Recommended)

This uses Playwright to automate LinkedIn web interface.

#### Step 1: Install Dependencies

```bash
cd .qwen/skills/linkedin-watcher/scripts
pip install -r requirements.txt
```

#### Step 2: Configure

Edit `config.json`:

```json
{
  "vault_path": "./AI_Employee_Vault",
  "check_interval": 3600,
  "post_schedule": "09:00",
  "linkedin_email": "your.email@example.com",
  "session_path": "~/.linkedin_session"
}
```

#### Step 3: First Run

```bash
# First run will open browser for login
python linkedin_watcher.py ./AI_Employee_Vault

# Login to LinkedIn manually
# Session will be saved for future runs
```

### Option 2: LinkedIn API

For API-based posting (requires LinkedIn developer approval).

#### Step 1: Create LinkedIn App

1. Go to [LinkedIn Developer Portal](https://www.linkedin.com/developers/)
2. Create new app
3. Get API credentials
4. Request `w_member_social` permission

#### Step 2: Configure API

Edit `config.json`:

```json
{
  "vault_path": "./AI_Employee_Vault",
  "use_api": true,
  "access_token": "your_linkedin_access_token",
  "organization_id": "your_org_id"
}
```

## Usage

### Start Watcher

```bash
# Start monitoring and posting
python linkedin_watcher.py ./AI_Employee_Vault

# Or with config file
python linkedin_watcher.py --config config.json
```

### Create Post Request

Drop a file in `Inbox/` with post content:

```bash
echo "Excited to announce our new AI Employee service! 
#AI #Automation #Business" > AI_Employee_Vault/Inbox/linkedin_post.txt
```

### Schedule Regular Posts

The watcher automatically:
- Checks for post requests in Inbox
- Generates business content from templates
- Posts at scheduled times
- Logs all posts

## Features

### Auto-Post Generation

Generates business posts from templates:
- Product announcements
- Client success stories
- Industry insights
- Tips and tricks

### Content Calendar

Creates posts for:
- Monday: Motivation + Business tip
- Wednesday: Product feature
- Friday: Client success story
- Weekend: Industry news

### Hashtag Suggestions

Automatically suggests relevant hashtags:
- `#AI` `#Automation` `#Business`
- `#Productivity` `#Tech` `#Innovation`

## Post Format

Created posts look like:

```markdown
---
type: linkedin_post
scheduled: 2026-03-14T09:00:00Z
status: posted
post_id: "123456789"
---

## LinkedIn Post

**Posted:** 2026-03-14 09:00

**Content:**
Excited to announce our new AI Employee service!

Our autonomous AI agent works 24/7 to manage your business tasks.

#AI #Automation #Business #Productivity

**Engagement:**
- Likes: Tracking...
- Comments: Tracking...

---
*Posted by LinkedIn Watcher*
```

## Configuration

### config.json

```json
{
  "vault_path": "./AI_Employee_Vault",
  "check_interval": 3600,
  "post_schedule": "09:00",
  "timezone": "UTC",
  "auto_generate": true,
  "require_approval": true,
  "hashtags": ["AI", "Automation", "Business"],
  "session_path": "~/.linkedin_session"
}
```

### Options

| Option | Default | Description |
|--------|---------|-------------|
| `check_interval` | 3600 | Seconds between checks |
| `post_schedule` | "09:00" | Daily post time (HH:MM) |
| `timezone` | "UTC" | Timezone for scheduling |
| `auto_generate` | true | Auto-generate content |
| `require_approval` | true | Require approval before posting |
| `hashtags` | [...] | Default hashtags |

## Logs

Logs saved to:
```
AI_Employee_Vault/Logs/linkedin_watcher_YYYY-MM-DD.log
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Login fails | Check credentials, clear session |
| Post fails | Check internet connection |
| Session expired | Re-login, delete session folder |
| API error | Check access token validity |

## Security Notes

- **Never commit** session folder or tokens
- Store credentials securely
- Use app-specific passwords if 2FA enabled
- Review posted content regularly

## Files

```
linkedin-watcher/
├── SKILL.md              # This file
├── scripts/
│   ├── linkedin_watcher.py  # Main watcher script
│   ├── requirements.txt     # Python dependencies
│   ├── config.json          # Configuration
│   └── templates/           # Post templates
│       └── business_posts.txt
└── references/
    └── linkedin-api-guide.md  # API setup guide
```

## Example Output

```
2026-03-14 09:00:00 - LinkedInWatcher - INFO - Starting LinkedIn Watcher
2026-03-14 09:00:05 - LinkedInWatcher - INFO - Connected to LinkedIn
2026-03-14 09:00:10 - LinkedInWatcher - INFO - Found post request
2026-03-14 09:00:15 - LinkedInWatcher - INFO - Posting to LinkedIn...
2026-03-14 09:00:20 - LinkedInWatcher - INFO - Post successful! ID: 123456789
2026-03-14 09:00:20 - LinkedInWatcher - INFO - Created log: LINKEDIN_POST_123456789.md
```

## Stop Watcher

```bash
# If running directly: Ctrl+C

# If running with PM2
pm2 stop linkedin-watcher
pm2 delete linkedin-watcher
```

## Dependencies

This skill uses:
- **playwright** - For browser automation
- **browsing-with-playwright** - Existing skill for MCP

---

*LinkedIn Watcher Skill v0.1 - Silver Tier*
