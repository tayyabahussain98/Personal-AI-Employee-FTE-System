# Twitter API v2 Setup Guide

Complete guide to setting up Twitter API access for the Twitter Watcher skill.

## Step 1: Create Twitter Developer Account

1. Go to [Twitter Developer Portal](https://developer.twitter.com/)
2. Sign in with your Twitter account
3. Click "Sign up for Free Account"
4. Fill out the application form:
   - **Account name:** Your business name
   - **Use case:** Business automation and social media management
   - **Will you make Twitter content available to government?** No
5. Agree to Terms of Service
6. Verify your email address

**Processing Time:** Usually instant, sometimes up to 24 hours

---

## Step 2: Create a New App

1. Go to [Developer Portal Dashboard](https://developer.twitter.com/en/portal/dashboard)
2. Click "Create Project"
3. Fill in project details:
   - **Project name:** AI Employee Twitter Integration
   - **Use case:** Making a bot
   - **Project description:** Autonomous AI agent for business social media automation

4. Click "Create App"
5. Fill in app details:
   - **App name:** AI-Employee-Bot (must be unique)
   - **App description:** Automated business updates and engagement tracking

---

## Step 3: Generate API Keys

### API Key and Secret

1. In your app dashboard, go to "Keys and tokens"
2. Under "Consumer Keys", click "Generate"
3. **Save these immediately** (you won't see them again):
   ```
   API Key: xxxxxxxxxxxxxxxxxxxx
   API Secret Key: xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

### Access Token and Secret

1. Under "Authentication Tokens", click "Generate"
2. **Save these immediately**:
   ```
   Access Token: xxxxxxxxxxxxxxxxxxxx-xxxxxxxxxxxxxxxxxxxxxxxx
   Access Token Secret: xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

### Bearer Token

1. Under "Bearer Token", click "Generate"
2. **Save this**:
   ```
   Bearer Token: xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

---

## Step 4: Configure App Permissions

1. Go to "Settings" tab
2. Under "App permissions", click "Edit"
3. Select **"Read and Write"** (required for posting tweets)
4. Click "Save"

**Important:** After changing permissions, you must regenerate your Access Token and Secret!

---

## Step 5: Enable API v2

1. Go to "Settings" tab
2. Scroll to "API version"
3. Ensure **"API v2"** is enabled
4. Enable these endpoints:
   - ✅ Tweet
   - ✅ Users
   - ✅ Mentions

---

## Step 6: Store Credentials Securely

### Option 1: Environment Variables (Recommended)

Create `.env` file in project root:

```bash
# .env
TWITTER_API_KEY=your_api_key_here
TWITTER_API_SECRET=your_api_secret_here
TWITTER_ACCESS_TOKEN=your_access_token_here
TWITTER_ACCESS_SECRET=your_access_secret_here
TWITTER_BEARER_TOKEN=your_bearer_token_here
```

**Important:** Add `.env` to `.gitignore`:

```bash
echo ".env" >> .gitignore
```

### Option 2: Config File (Less Secure)

Edit `config.json`:

```json
{
  "twitter_api_key": "your_api_key_here",
  "twitter_api_secret": "your_api_secret_here",
  "twitter_access_token": "your_access_token_here",
  "twitter_access_secret": "your_access_secret_here",
  "twitter_bearer_token": "your_bearer_token_here"
}
```

**Warning:** Never commit this file to Git!

---

## Step 7: Test Connection

```bash
cd .claude/skills/twitter-watcher/scripts

# Install dependencies
pip install -r requirements.txt

# Test connection
python twitter_watcher.py --test
```

**Expected Output:**
```
✅ Connected to Twitter as @yourusername
✅ User ID: 1234567890
✅ Twitter API connection successful!
```

---

## API Rate Limits

### Free Tier (Essential Access)

| Endpoint | Limit | Window |
|----------|-------|--------|
| Tweet creation | 1,500 tweets | Per month |
| Tweet reads | 10,000 tweets | Per month |
| User lookup | 300 requests | Per 15 min |
| Mentions timeline | 180 requests | Per 15 min |

### Basic Tier ($100/month)

| Endpoint | Limit | Window |
|----------|-------|--------|
| Tweet creation | 50,000 tweets | Per month |
| Tweet reads | 1,000,000 tweets | Per month |
| User lookup | 300 requests | Per 15 min |
| Mentions timeline | 180 requests | Per 15 min |

**Recommendation:** Start with Free tier, upgrade if needed

---

## Rate Limit Handling

The Twitter Watcher automatically handles rate limits:

```python
# Tweepy client with automatic rate limit handling
client = tweepy.Client(
    bearer_token=bearer_token,
    consumer_key=api_key,
    consumer_secret=api_secret,
    access_token=access_token,
    access_token_secret=access_secret,
    wait_on_rate_limit=True  # Automatically wait when rate limited
)
```

---

## Troubleshooting

### Error: "Could not authenticate you"

**Cause:** Invalid API credentials

**Solution:**
1. Verify credentials in `.env` file
2. Regenerate tokens in Developer Portal
3. Ensure no extra spaces in credentials

---

### Error: "Read-only application cannot POST"

**Cause:** App permissions set to "Read-only"

**Solution:**
1. Go to App Settings → App permissions
2. Change to "Read and Write"
3. **Regenerate Access Token and Secret**
4. Update credentials in `.env`

---

### Error: "Rate limit exceeded"

**Cause:** Too many API requests

**Solution:**
1. Wait for rate limit window to reset
2. Increase `check_interval` in config
3. Reduce `max_tweets_per_day`
4. Consider upgrading to Basic tier

---

### Error: "Tweet needs to be a bit shorter"

**Cause:** Tweet exceeds 280 characters

**Solution:**
- Watcher automatically truncates to 280 characters
- Check source file content length
- Use threads for longer content

---

## Security Best Practices

### 1. Protect Your Credentials

- ✅ Use `.env` file for credentials
- ✅ Add `.env` to `.gitignore`
- ✅ Never commit credentials to Git
- ✅ Use environment variables in production
- ❌ Don't share credentials in chat/email
- ❌ Don't hardcode credentials in scripts

### 2. Enable 2FA

1. Go to Twitter Settings → Security
2. Enable Two-Factor Authentication
3. Use authenticator app (not SMS)

### 3. Rotate Credentials

- Rotate API keys every 90 days
- Regenerate tokens if compromised
- Monitor app activity in Developer Portal

### 4. Monitor Usage

1. Check Developer Portal dashboard regularly
2. Review posted tweets
3. Monitor API usage metrics
4. Set up alerts for unusual activity

---

## API v2 Endpoints Used

### Tweet Creation

```python
# Post a tweet
response = client.create_tweet(text="Your tweet content")
```

### Get Mentions

```python
# Get recent mentions
mentions = client.get_users_mentions(
    id=user_id,
    max_results=10,
    tweet_fields=['created_at', 'author_id']
)
```

### Get User Info

```python
# Get authenticated user info
me = client.get_me()
```

### Get Tweet Metrics

```python
# Get tweet engagement metrics
tweet = client.get_tweet(
    id=tweet_id,
    tweet_fields=['public_metrics']
)
```

---

## Upgrade to Basic Tier

If you need more than 1,500 tweets/month:

1. Go to [Developer Portal](https://developer.twitter.com/en/portal/products)
2. Click "Upgrade" on Basic tier
3. Add payment method
4. Confirm subscription ($100/month)

**Benefits:**
- 50,000 tweets/month
- 1M tweet reads/month
- Priority support
- Higher rate limits

---

## Additional Resources

- [Twitter API Documentation](https://developer.twitter.com/en/docs/twitter-api)
- [Tweepy Documentation](https://docs.tweepy.org/)
- [API v2 Migration Guide](https://developer.twitter.com/en/docs/twitter-api/migrate)
- [Rate Limits Reference](https://developer.twitter.com/en/docs/twitter-api/rate-limits)

---

## Support

If you encounter issues:

1. Check [Twitter API Status](https://api.twitterstat.us/)
2. Review [Developer Community](https://twittercommunity.com/)
3. Contact Twitter Developer Support
4. Check watcher logs: `AI_Employee_Vault/Logs/twitter_watcher_*.log`

---

*Twitter API Setup Guide v1.0*  
*Last Updated: May 1, 2026*
