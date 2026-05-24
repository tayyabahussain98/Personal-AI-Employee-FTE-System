---
name: twitter-watcher
description: Automatically posts business updates on Twitter/X for promotion and engagement. Creates scheduled tweets, monitors mentions, generates business content, and posts updates automatically. Use when posting to Twitter, scheduling tweets, generating social media content, or when user mentions Twitter, X, social media, or business promotion.
---

# Twitter/X Business Automation

Automatically post business updates on Twitter/X to generate engagement and sales.

## Prerequisites

1. **Twitter/X Account** - Active account with API access
2. **Twitter API v2 Access** - Free tier available
3. **Python 3.13+**
4. **Tweepy Library** - Python Twitter API wrapper

## Setup

### Step 1: Get Twitter API Access

1. Go to [Twitter Developer Portal](https://developer.twitter.com/)
2. Create a new app (Free tier available)
3. Generate API keys:
   - API Key
   - API Secret Key
   - Access Token
   - Access Token Secret
   - Bearer Token

### Step 2: Install Dependencies

```bash
cd .claude/skills/twitter-watcher/scripts
pip install -r requirements.txt
```

### Step 3: Configure

Create `config.json`:

```json
{
  "vault_path": "./AI_Employee_Vault",
  "check_interval": 1800,
  "post_schedule": "10:00",
  "timezone": "UTC",
  "twitter_api_key": "your_api_key",
  "twitter_api_secret": "your_api_secret",
  "twitter_access_token": "your_access_token",
  "twitter_access_secret": "your_access_secret",
  "twitter_bearer_token": "your_bearer_token",
  "auto_generate": true,
  "require_approval": true,
  "monitor_mentions": true,
  "hashtags": ["AI", "Automation", "Business", "Tech"]
}
```

**Security:** Store credentials in `.env` file (add to `.gitignore`):

```bash
# .env
TWITTER_API_KEY=your_api_key
TWITTER_API_SECRET=your_api_secret
TWITTER_ACCESS_TOKEN=your_access_token
TWITTER_ACCESS_SECRET=your_access_secret
TWITTER_BEARER_TOKEN=your_bearer_token
```

### Step 4: Test Connection

```bash
python twitter_watcher.py --test
```

## Usage

### Start Watcher

```bash
# Start monitoring and posting
python twitter_watcher.py ./AI_Employee_Vault

# Or with config file
python twitter_watcher.py --config config.json
```

### Create Tweet Request

Drop a file in `Inbox/` with tweet content:

```bash
echo "🚀 Excited to announce our new AI Employee service! 

Autonomous AI agent that works 24/7 to manage your business tasks.

#AI #Automation #Business" > AI_Employee_Vault/Inbox/twitter_post.txt
```

### Schedule Regular Tweets

The watcher automatically:
- Checks for tweet requests in Inbox
- Generates business content from templates
- Posts at scheduled times
- Monitors mentions and replies
- Logs all tweets and engagement

## Features

### Auto-Tweet Generation

Generates business tweets from templates:
- Product announcements
- Quick tips (280 characters)
- Industry insights
- Engagement questions
- Thread starters

### Content Calendar

Creates tweets for:
- **Monday:** Motivation + Business tip
- **Wednesday:** Product feature highlight
- **Friday:** Client success story
- **Daily:** Industry news and insights

### Mention Monitoring

Automatically monitors:
- @mentions of your account
- Replies to your tweets
- Keywords related to your business
- Creates action files for important mentions

### Hashtag Optimization

Automatically suggests relevant hashtags:
- `#AI` `#Automation` `#Business`
- `#Productivity` `#Tech` `#Innovation`
- `#Startup` `#Entrepreneur`

### Thread Support

Create multi-tweet threads:

```markdown
---
type: twitter_thread
---

Tweet 1: Introduction to our AI Employee 🧵

Tweet 2: How it works - autonomous task processing

Tweet 3: Key features - 24/7 operation, human-in-the-loop

Tweet 4: Get started today! Link in bio
```

## Tweet Format

Created tweets look like:

```markdown
---
type: twitter_post
scheduled: 2026-05-01T10:00:00Z
status: posted
tweet_id: "1234567890123456789"
---

## Twitter Post

**Posted:** 2026-05-01 10:00

**Content:**
🚀 Excited to announce our new AI Employee service!

Autonomous AI agent that works 24/7 to manage your business tasks.

#AI #Automation #Business

**Engagement:**
- Likes: 15
- Retweets: 3
- Replies: 2
- Impressions: 450

**Link:** https://twitter.com/yourusername/status/1234567890123456789

---
*Posted by Twitter Watcher*
```

## Mention Handling

When someone mentions you:

```markdown
---
type: twitter_mention
from: @potential_client
mention_id: "9876543210987654321"
received: 2026-05-01T11:30:00Z
priority: high
status: pending
---

## Twitter Mention

**From:** @potential_client  
**Content:** "Interested in your AI Employee service. Can you share pricing?"

**Suggested Actions:**
- [ ] Reply with pricing information
- [ ] Send DM with detailed proposal
- [ ] Add to CRM as lead

**Link:** https://twitter.com/potential_client/status/9876543210987654321

---
*Detected by Twitter Watcher*
```

## Configuration

### config.json

```json
{
  "vault_path": "./AI_Employee_Vault",
  "check_interval": 1800,
  "post_schedule": "10:00",
  "timezone": "UTC",
  "auto_generate": true,
  "require_approval": true,
  "monitor_mentions": true,
  "monitor_keywords": ["AI Employee", "automation", "business AI"],
  "hashtags": ["AI", "Automation", "Business", "Tech"],
  "max_tweets_per_day": 10,
  "reply_to_mentions": false,
  "track_engagement": true
}
```

### Options

| Option | Default | Description |
|--------|---------|-------------|
| `check_interval` | 1800 | Seconds between checks (30 min) |
| `post_schedule` | "10:00" | Daily post time (HH:MM) |
| `timezone` | "UTC" | Timezone for scheduling |
| `auto_generate` | true | Auto-generate content |
| `require_approval` | true | Require approval before posting |
| `monitor_mentions` | true | Monitor @mentions |
| `monitor_keywords` | [...] | Keywords to track |
| `max_tweets_per_day` | 10 | Rate limit |
| `reply_to_mentions` | false | Auto-reply (use with caution) |
| `track_engagement` | true | Track likes, RTs, replies |

## Rate Limits

Twitter API v2 Free Tier:
- **Tweets:** 1,500 per month (~50/day)
- **Reads:** 10,000 per month
- **Follows:** 50 per day

The watcher respects these limits automatically.

## Logs

Logs saved to:
```
AI_Employee_Vault/Logs/twitter_watcher_YYYY-MM-DD.log
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Authentication fails | Check API credentials in .env |
| Rate limit exceeded | Reduce check_interval or max_tweets_per_day |
| Tweet fails | Check character limit (280) |
| Mentions not detected | Verify bearer token is valid |
| Connection error | Check internet connection |

## Security Notes

- **Never commit** `.env` file or API credentials
- Store credentials in environment variables
- Use read-only tokens when possible
- Review posted content regularly
- Enable 2FA on Twitter account
- Rotate API keys monthly

## Files

```
twitter-watcher/
├── SKILL.md                    # This file
├── scripts/
│   ├── twitter_watcher.py      # Main watcher script
│   ├── requirements.txt        # Python dependencies
│   ├── config.json             # Configuration
│   └── templates/              # Tweet templates
│       └── business_tweets.txt
└── references/
    └── twitter-api-guide.md    # API setup guide
```

## Example Output

```
2026-05-01 10:00:00 - TwitterWatcher - INFO - Starting Twitter Watcher
2026-05-01 10:00:05 - TwitterWatcher - INFO - Connected to Twitter API v2
2026-05-01 10:00:10 - TwitterWatcher - INFO - Found tweet request
2026-05-01 10:00:15 - TwitterWatcher - INFO - Posting tweet...
2026-05-01 10:00:20 - TwitterWatcher - INFO - Tweet posted! ID: 1234567890123456789
2026-05-01 10:00:25 - TwitterWatcher - INFO - Checking mentions...
2026-05-01 10:00:30 - TwitterWatcher - INFO - Found 2 new mentions
2026-05-01 10:00:35 - TwitterWatcher - INFO - Created action files
```

## Advanced Features

### Thread Creation

Create a thread by numbering tweets:

```markdown
---
type: twitter_thread
---

1/ Introduction to AI Employees 🧵

Our autonomous AI agent revolutionizes business automation.

2/ How it works:
- Monitors emails, WhatsApp, LinkedIn
- Processes tasks autonomously
- Creates invoices in Odoo
- Generates CEO briefings

3/ Key benefits:
- 24/7 operation
- 85-90% cost savings
- Human-in-the-loop for safety
- Local-first privacy

4/ Get started today!
Visit our website or DM for details.

#AI #Automation #Business
```

### Engagement Tracking

Track tweet performance:

```bash
# View engagement stats
python twitter_watcher.py --stats

# Output:
# Last 7 days:
# - Total tweets: 15
# - Total likes: 234
# - Total retweets: 45
# - Total replies: 23
# - Avg engagement rate: 4.2%
```

### Keyword Monitoring

Monitor industry keywords:

```json
{
  "monitor_keywords": [
    "AI automation",
    "business automation",
    "digital employee",
    "AI assistant"
  ]
}
```

Creates action files when keywords are mentioned by others.

## Stop Watcher

```bash
# If running directly: Ctrl+C

# If running with PM2
pm2 stop twitter-watcher
pm2 delete twitter-watcher
```

## Integration with AI Employee

Works seamlessly with:
- **Orchestrator** - Auto-processes tweet requests
- **Ralph Loop** - Batch tweet posting
- **CEO Briefing** - Includes social media metrics
- **Approval Workflow** - Review tweets before posting

## Example Workflow

1. **Morning:** Watcher generates daily business tip
2. **Creates:** Draft tweet in `Pending_Approval/`
3. **You review:** Move to `Approved/` or edit
4. **Watcher posts:** At scheduled time (10:00 AM)
5. **Monitors:** Tracks engagement throughout day
6. **Mentions:** Creates action files for important replies
7. **Evening:** Includes metrics in CEO Briefing

## Dependencies

```txt
tweepy>=4.14.0
python-dotenv>=1.0.0
schedule>=1.2.0
requests>=2.31.0
```

## API Costs

- **Free Tier:** 1,500 tweets/month (sufficient for most)
- **Basic Tier:** $100/month (50,000 tweets)
- **Pro Tier:** $5,000/month (unlimited)

**Recommendation:** Start with Free tier

---

*Twitter Watcher Skill v0.1 - Gold Tier*
