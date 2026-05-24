# AI Employee FTE - Commands Reference

All commands you need to work with this project.

---

## 🚀 Quick Start Commands

### Start Odoo
```bash
# Check if Odoo is running
curl http://localhost:8069

# If not running, start Odoo (adjust path as needed)
# Your Odoo startup command here
```

---

## 📊 CEO Briefing Commands

### Generate CEO Briefing
```bash
# Generate briefing now
wsl python3 watchers/ceo_briefing_generator.py AI_Employee_Vault

# Or from WSL directly
python3 watchers/ceo_briefing_generator.py AI_Employee_Vault
```

### Schedule Weekly Briefing (Cron)
```bash
# Edit crontab
crontab -e

# Add this line (runs every Monday at 8 AM)
0 8 * * 1 cd /mnt/c/Users/Tayyaba/Desktop/Hackathon_0_AI_Employee_FTE/Hackathon_0_AI_Employee_FTEs && python3 watchers/ceo_briefing_generator.py AI_Employee_Vault
```

### View Generated Briefings
```bash
# List all briefings
ls -la AI_Employee_Vault/Briefings/

# View latest briefing
cat AI_Employee_Vault/Briefings/Monday_Briefing_*.md | tail -100
```

---

## 🔄 Ralph Wiggum Loop Commands

### Start Ralph Loop
```bash
# From project root
./.claude/hooks/ralph-wiggum/commands/ralph-loop.sh

# Or with full path
bash .claude/hooks/ralph-wiggum/commands/ralph-loop.sh
```

### Check Ralph Status
```bash
# Check if Ralph is running
./.claude/hooks/ralph-wiggum/commands/ralph-status.sh

# Or
bash .claude/hooks/ralph-wiggum/commands/ralph-status.sh
```

### Cancel Ralph Loop
```bash
# Stop Ralph loop
./.claude/hooks/ralph-wiggum/commands/cancel-ralph.sh

# Or
bash .claude/hooks/ralph-wiggum/commands/cancel-ralph.sh
```

### Create Test Tasks for Ralph
```bash
# Create test files in Needs_Action folder
echo "Test task 1" > AI_Employee_Vault/Needs_Action/test_task1.txt
echo "Test task 2" > AI_Employee_Vault/Needs_Action/test_task2.txt
echo "Test task 3" > AI_Employee_Vault/Needs_Action/test_task3.txt
```

---

## 🔧 Odoo Testing Commands

### Test Odoo Connection
```bash
# Navigate to odoo-mcp scripts folder
cd .claude/skills/odoo-mcp/scripts

# Test connection
python3 test_odoo_connection.py

# Test environment variables
python3 test_env.py

# Go back to project root
cd ../../../..
```

### Test Invoice Creation
```bash
cd .claude/skills/odoo-mcp/scripts
python3 test_invoice_creation.py
cd ../../../..
```

### Check Odoo Credentials
```bash
# View .env file (NEVER commit this!)
cat .claude/skills/odoo-mcp/scripts/.env

# Edit .env file
nano .claude/skills/odoo-mcp/scripts/.env
```

---

## 🐦 Twitter Watcher Commands

### Run Twitter Watcher
```bash
# From project root
wsl python3 .claude/skills/twitter-watcher/scripts/twitter_watcher.py AI_Employee_Vault

# Or from WSL
python3 .claude/skills/twitter-watcher/scripts/twitter_watcher.py AI_Employee_Vault
```

### Create Twitter Draft Request
```bash
# Create a tweet request
echo "Your tweet content here #hashtag" > AI_Employee_Vault/Inbox/tweet_request.txt
```

### Check Twitter Drafts
```bash
# View pending drafts
ls -la AI_Employee_Vault/Inbox/TWITTER_DRAFT_*.md

# View approved drafts
ls -la AI_Employee_Vault/Approved/TWITTER_DRAFT_*.md
```

### Approve Twitter Draft
```bash
# Move draft to Approved folder
mv AI_Employee_Vault/Inbox/TWITTER_DRAFT_*.md AI_Employee_Vault/Approved/
```

---

## 📧 Gmail Watcher Commands

### Run Gmail Watcher
```bash
# From project root
wsl python3 .claude/skills/gmail-watcher/scripts/gmail_watcher.py AI_Employee_Vault

# Or from WSL
python3 .claude/skills/gmail-watcher/scripts/gmail_watcher.py AI_Employee_Vault
```

### Check Gmail Logs
```bash
# View logs
ls -la .claude/AI_Employee_Vault/Logs/*gmail*.log
cat .claude/AI_Employee_Vault/Logs/*gmail*.log
```

---

## 💼 LinkedIn Watcher Commands

### Test LinkedIn API
```bash
# Test connection
python3 .claude/skills/linkedin-watcher/scripts/linkedin_api.py

# Expected output:
# ✅ Connected to LinkedIn API
# User: Tayyaba Hussain
```

### Post to LinkedIn
```bash
# Post manually
python3 .claude/skills/linkedin-watcher/scripts/linkedin_api.py "Your message here #AI #Automation"

# Expected output:
# ✅ Successfully posted to LinkedIn!
```

### Run LinkedIn Watcher (Auto-posting)
```bash
# From project root
python3 .claude/skills/linkedin-watcher/scripts/linkedin_watcher.py AI_Employee_Vault

# With custom interval (for testing)
python3 .claude/skills/linkedin-watcher/scripts/linkedin_watcher.py AI_Employee_Vault --interval 5

# Or from WSL
wsl python3 .claude/skills/linkedin-watcher/scripts/linkedin_watcher.py AI_Employee_Vault
```

### Check LinkedIn Posts
```bash
# View posted content
ls -la AI_Employee_Vault/Done/LINKEDIN_POST_*.md

# View latest post
cat AI_Employee_Vault/Done/LINKEDIN_POST_*.md | tail -30

# Count posts today
find AI_Employee_Vault/Done/ -name "LINKEDIN_POST_*" -mtime -1 | wc -l
```

### LinkedIn Configuration
```bash
# View config
cat .claude/skills/linkedin-watcher/scripts/config.json

# Edit config
nano .claude/skills/linkedin-watcher/scripts/config.json

# Config includes:
# - require_approval: false (auto-posting enabled)
# - max_retries: 3 (retry failed posts)
# - retry_delay: 5 (seconds between retries)
# - post_delay: 10 (seconds between posts)
```

### Create LinkedIn Post Request
```bash
# Create a post request
echo "Your LinkedIn post content here" > AI_Employee_Vault/Inbox/linkedin_post.txt
```

### Check LinkedIn Logs
```bash
# View logs
ls -la AI_Employee_Vault/Logs/*LinkedIn*.md
cat AI_Employee_Vault/Logs/*LinkedIn*.md
```

---

## 💼 LinkedIn Watcher Commands

### Run LinkedIn Watcher
```bash
# From project root
wsl python3 .claude/skills/linkedin-watcher/scripts/linkedin_watcher.py AI_Employee_Vault

# Or from WSL
python3 .claude/skills/linkedin-watcher/scripts/linkedin_watcher.py AI_Employee_Vault
```

### Create LinkedIn Post Request
```bash
# Create a post request
echo "Your LinkedIn post content here" > AI_Employee_Vault/Inbox/linkedin_post.txt
```

### Check LinkedIn Logs
```bash
# View logs
ls -la AI_Employee_Vault/Logs/*LinkedIn*.md
cat AI_Employee_Vault/Logs/*LinkedIn*.md
```

---

## 📁 File Management Commands

### View Vault Structure
```bash
# List all folders
ls -la AI_Employee_Vault/

# View Inbox (incoming tasks)
ls -la AI_Employee_Vault/Inbox/

# View Needs_Action (tasks to process)
ls -la AI_Employee_Vault/Needs_Action/

# View Done (completed tasks)
ls -la AI_Employee_Vault/Done/

# View Approved (approved content)
ls -la AI_Employee_Vault/Approved/

# View Rejected (rejected content)
ls -la AI_Employee_Vault/Rejected/

# View Briefings (CEO reports)
ls -la AI_Employee_Vault/Briefings/

# View Logs
ls -la .claude/AI_Employee_Vault/Logs/
```

### Move Files Between Folders
```bash
# Move to Needs_Action
mv AI_Employee_Vault/Inbox/file.txt AI_Employee_Vault/Needs_Action/

# Move to Done
mv AI_Employee_Vault/Needs_Action/file.txt AI_Employee_Vault/Done/

# Move to Approved
mv AI_Employee_Vault/Inbox/draft.md AI_Employee_Vault/Approved/

# Move to Rejected
mv AI_Employee_Vault/Inbox/draft.md AI_Employee_Vault/Rejected/
```

### Clean Up Old Files
```bash
# Remove old logs (older than 30 days)
find .claude/AI_Employee_Vault/Logs/ -name "*.log" -mtime +30 -delete

# Remove old done tasks (older than 90 days)
find AI_Employee_Vault/Done/ -name "*.md" -mtime +90 -delete
```

---

## 🔍 Monitoring Commands

### Check All Logs
```bash
# View all logs
ls -la .claude/AI_Employee_Vault/Logs/

# View today's logs
ls -la .claude/AI_Employee_Vault/Logs/*$(date +%Y-%m-%d)*.log

# Tail latest log
tail -f .claude/AI_Employee_Vault/Logs/*.log
```

### Check System Status
```bash
# Check if Odoo is running
curl -s http://localhost:8069 > /dev/null && echo "✅ Odoo is running" || echo "❌ Odoo is down"

# Check Python version
python3 --version

# Check installed packages
pip3 list | grep -E "dotenv|tweepy|google"
```

### Check Disk Space
```bash
# Check vault size
du -sh AI_Employee_Vault/

# Check logs size
du -sh .claude/AI_Employee_Vault/Logs/

# Check total project size
du -sh .
```

---

## 🔐 Security Commands

### Check for Exposed Credentials
```bash
# Search for potential credential leaks (should return nothing)
grep -r "password" --include="*.md" --include="*.json" --exclude-dir=".git" .

# Verify .gitignore is protecting files
git status --ignored
```

### Update Credentials
```bash
# Edit Odoo credentials
nano .claude/skills/odoo-mcp/scripts/.env

# Edit Twitter credentials
nano .claude/skills/twitter-watcher/scripts/.env

# Edit Gmail credentials (if needed)
nano .claude/skills/gmail-watcher/scripts/config.json
```

---

## 🧪 Testing Commands

### Test All Components
```bash
# Test Odoo
cd .claude/skills/odoo-mcp/scripts && python3 test_odoo_connection.py && cd ../../../..

# Test CEO Briefing
wsl python3 watchers/ceo_briefing_generator.py AI_Employee_Vault

# Test Ralph Loop (create test files first)
echo "Test 1" > AI_Employee_Vault/Needs_Action/test1.txt
echo "Test 2" > AI_Employee_Vault/Needs_Action/test2.txt
./.claude/hooks/ralph-wiggum/commands/ralph-loop.sh
```

### Run Individual Watchers
```bash
# Test Twitter watcher
wsl python3 .claude/skills/twitter-watcher/scripts/twitter_watcher.py AI_Employee_Vault

# Test Gmail watcher
wsl python3 .claude/skills/gmail-watcher/scripts/gmail_watcher.py AI_Employee_Vault

# Test LinkedIn watcher
wsl python3 .claude/skills/linkedin-watcher/scripts/linkedin_watcher.py AI_Employee_Vault
```

---

## 📦 Installation Commands

### Install Python Dependencies
```bash
# Install for Odoo MCP
cd .claude/skills/odoo-mcp/scripts
pip3 install -r requirements.txt
cd ../../../..

# Install for Twitter watcher
cd .claude/skills/twitter-watcher/scripts
pip3 install -r requirements.txt
cd ../../../..

# Install for Gmail watcher
cd .claude/skills/gmail-watcher/scripts
pip3 install -r requirements.txt
cd ../../../..

# Install for LinkedIn watcher
cd .claude/skills/linkedin-watcher/scripts
pip3 install -r requirements.txt
cd ../../../..
```

### Setup Virtual Environment (Optional)
```bash
# Create virtual environment
python3 -m venv .venv

# Activate (Linux/WSL)
source .venv/bin/activate

# Activate (Windows PowerShell)
.\.venv\Scripts\Activate.ps1

# Deactivate
deactivate
```

---

## 🔄 Git Commands

### Check Status
```bash
# Check what files changed
git status

# Check what's ignored
git status --ignored
```

### Commit Changes
```bash
# Add specific files
git add file1.py file2.md

# Add all changes (be careful!)
git add .

# Commit with message
git commit -m "Your commit message"

# Push to GitHub
git push origin main
```

### View History
```bash
# View commit history
git log --oneline

# View changes in last commit
git show

# View changes in specific file
git log -p filename.py
```

---

## 🛠️ Maintenance Commands

### Update Project
```bash
# Pull latest changes
git pull origin main

# Update Python packages
pip3 install --upgrade -r requirements.txt
```

### Backup Vault
```bash
# Create backup
tar -czf vault_backup_$(date +%Y%m%d).tar.gz AI_Employee_Vault/

# List backups
ls -lh vault_backup_*.tar.gz

# Restore from backup
tar -xzf vault_backup_20260502.tar.gz
```

### Clean Project
```bash
# Remove Python cache
find . -type d -name "__pycache__" -exec rm -rf {} +
find . -type f -name "*.pyc" -delete

# Remove old logs
find .claude/AI_Employee_Vault/Logs/ -name "*.log" -mtime +30 -delete
```

---

## 📊 Reporting Commands

### Generate Reports
```bash
# Generate CEO briefing
wsl python3 watchers/ceo_briefing_generator.py AI_Employee_Vault

# Count completed tasks this week
find AI_Employee_Vault/Done/ -name "*.md" -mtime -7 | wc -l

# Count tweets this week
find AI_Employee_Vault/Logs/ -name "TWITTER_POST_*.md" -mtime -7 | wc -l

# Count LinkedIn posts this week
find AI_Employee_Vault/Logs/ -name "*LinkedIn*.md" -mtime -7 | wc -l
```

### View Statistics
```bash
# Total tasks completed
ls -1 AI_Employee_Vault/Done/ | wc -l

# Total briefings generated
ls -1 AI_Employee_Vault/Briefings/ | wc -l

# Total logs
ls -1 .claude/AI_Employee_Vault/Logs/ | wc -l
```

---

## 🚨 Troubleshooting Commands

### Fix Common Issues

#### Odoo Connection Failed
```bash
# Check if Odoo is running
curl http://localhost:8069

# Test credentials
cd .claude/skills/odoo-mcp/scripts
python3 test_env.py
python3 test_odoo_connection.py
cd ../../../..
```

#### Python Not Found
```bash
# Use WSL
wsl python3 --version

# Or install Python
sudo apt update
sudo apt install python3 python3-pip
```

#### Permission Denied
```bash
# Make scripts executable
chmod +x .claude/hooks/ralph-wiggum/commands/*.sh

# Fix ownership
sudo chown -R $USER:$USER .
```

#### Module Not Found
```bash
# Install missing module
pip3 install module_name

# Or reinstall all requirements
pip3 install -r requirements.txt
```

---

## 📱 Quick Reference

### Most Used Commands
```bash
# 1. Generate CEO Briefing
wsl python3 watchers/ceo_briefing_generator.py AI_Employee_Vault

# 2. Start Ralph Loop
./.claude/hooks/ralph-wiggum/commands/ralph-loop.sh

# 3. Check Ralph Status
./.claude/hooks/ralph-wiggum/commands/ralph-status.sh

# 4. Test Odoo Connection
cd .claude/skills/odoo-mcp/scripts && python3 test_odoo_connection.py && cd ../../../..

# 5. View Latest Briefing
cat AI_Employee_Vault/Briefings/Monday_Briefing_*.md | tail -100
```

### File Locations
```
Project Root:           /mnt/c/Users/Tayyaba/Desktop/Hackathon_0_AI_Employee_FTE/Hackathon_0_AI_Employee_FTEs
Vault:                  AI_Employee_Vault/
Odoo Scripts:           .claude/skills/odoo-mcp/scripts/
Twitter Scripts:        .claude/skills/twitter-watcher/scripts/
Ralph Commands:         .claude/hooks/ralph-wiggum/commands/
CEO Briefing Script:    watchers/ceo_briefing_generator.py
Logs:                   .claude/AI_Employee_Vault/Logs/
```

---

## 💡 Tips

1. **Always use WSL** for Python commands on Windows
2. **Check Odoo first** before running CEO briefing
3. **Use Ralph Loop** for autonomous task processing
4. **Backup vault** before major changes
5. **Never commit .env files** to Git
6. **Check logs** when something fails
7. **Use absolute paths** in cron jobs

---

**Last Updated:** May 2, 2026  
**Project:** AI Employee FTE - Gold Tier  
**Status:** 95% Complete

---

*Keep this file handy for quick reference!* 📚
