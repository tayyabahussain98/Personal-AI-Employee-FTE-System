---
name: ceo-briefing-skill
description: Generates comprehensive Monday Morning CEO Briefing reports with Odoo financial data, task completion tracking, social media metrics, and proactive AI suggestions. Use when generating executive summaries, weekly reports, financial overviews, or when user mentions CEO briefing or business summary.
---

# Enhanced CEO Briefing Generator

Automatically generate comprehensive Monday Morning CEO Briefing reports with real-time business intelligence.

## What It Does

Generates executive-level weekly briefings that include:

### 📊 Financial Performance (Odoo Integration)
- **Revenue & Expenses** - Real-time financial data from Odoo
- **Profit/Loss Analysis** - Automatic profit margin calculations
- **Pending Revenue** - Track outstanding invoices
- **Invoice & Bill Activity** - Count of financial transactions

### ✅ Task Completion Tracking
- **Completed Tasks** - Automatic tracking from Done folder
- **Completion Timeline** - When tasks were finished
- **Weekly Productivity** - Task completion rate metrics

### 📱 Social Media Activity
- **LinkedIn Posts** - Track professional content published
- **Twitter Activity** - Monitor tweet engagement
- **Platform Metrics** - Cross-platform performance overview

### 💡 Proactive AI Suggestions
- **Financial Alerts** - Negative profit warnings, pending invoice reminders
- **Productivity Insights** - Task completion recommendations
- **Social Media Strategy** - Content posting suggestions
- **Business Intelligence** - Data-driven action items

## How to Use

### Manual Generation

```bash
# From project root
python3 watchers/ceo_briefing_generator.py AI_Employee_Vault

# Or with custom vault path
python3 watchers/ceo_briefing_generator.py /path/to/vault
```

### Schedule Weekly (Recommended)

```bash
# Run every Monday at 8:00 AM
0 8 * * 1 cd /path/to/project && python3 watchers/ceo_briefing_generator.py AI_Employee_Vault
```

## Requirements

- Python 3.13+
- Odoo connection (for financial data)
- python-dotenv
- odoo_client module

## Configuration

Odoo credentials in `.claude/skills/odoo-mcp/scripts/.env`:

```bash
ODOO_URL=http://localhost:8069
ODOO_DB=odoo_ai_employee
ODOO_USERNAME=your_email@gmail.com
ODOO_PASSWORD=your_password
```

## Output

Briefings saved to:
```
AI_Employee_Vault/Briefings/Monday_Briefing_YYYY-MM-DD.md
```

### Sample Output

```markdown
# Monday Morning CEO Briefing

## 📊 Executive Summary

### Financial Performance
| Metric | Amount | Status |
|--------|--------|--------|
| Revenue | $218,220.00 | ✅ |
| Expenses | $17,880.00 | - |
| Profit/Loss | $200,340.00 | 📈 |

## ✅ Task Completion
Completed This Week: 6 tasks

## 📱 Social Media Activity
LinkedIn: 3 posts | Twitter: 5 tweets

## 💡 Proactive Suggestions
- ✅ All metrics healthy - Continue current strategy
```

## Features

### Intelligent Data Analysis
- Automatically calculates profit margins
- Identifies revenue trends
- Tracks productivity patterns
- Monitors social media engagement

### Proactive Alerts
- Warns about negative profits
- Highlights pending invoices
- Suggests productivity improvements
- Recommends social media actions

### Graceful Degradation
- Works without Odoo (shows warning)
- Handles missing data folders
- Continues on partial data
- Never crashes on errors

## Troubleshooting

### Odoo Not Connected
```
⚠️ Could not connect to Odoo: Authentication failed
```
**Solution:** Check `.env` credentials and ensure Odoo is running

### No Financial Data
```
⚠️ Financial data unavailable - Odoo not connected
```
**Solution:** Briefing still generates with task and social metrics

### No Tasks Found
```
Completed This Week: 0 tasks
```
**Solution:** Normal if no tasks in Done folder for the week

---

*Enhanced CEO Briefing Skill v2.0*  
*With Odoo Financial Integration & AI Proactive Suggestions*
