# 🤖 AI Employee Watchers

Background services that monitor and process tasks automatically.

---

## 📁 Files

### 1. orchestrator.py
Main orchestrator that routes tasks to appropriate handlers.

### 2. ceo_briefing_generator.py
Generates weekly CEO briefings with financial data.

---

## 🚀 Orchestrator Usage

### Start Monitoring
```bash
# Default (checks every 10 seconds)
python3 watchers/orchestrator.py

# Custom interval (checks every 5 seconds)
python3 watchers/orchestrator.py --interval 5

# Custom vault path
python3 watchers/orchestrator.py /path/to/vault
```

### Stop Monitoring
Press `Ctrl+C` to stop

---

## 🎯 How Orchestrator Works

### 1. Monitors Folder
- Watches: `AI_Employee_Vault/Needs_Action/`
- Interval: Every 10 seconds (configurable)

### 2. Routes Tasks by Type

#### Invoice Requests
- **Trigger:** File with `type: invoice_request` or filename contains "invoice"
- **Action:** Creates invoice directly in Odoo
- **Extracts:** Client name, amount, description
- **Result:** Invoice created, task moved to Done

#### Email Invoices
- **Trigger:** Email with invoice keywords (invoice, bill, payment, amount)
- **Action:** Extracts details and creates Odoo invoice
- **Result:** Invoice created from email, task moved to Done

#### General Tasks
- **Trigger:** Any other task
- **Action:** Calls Claude via CCR API at http://127.0.0.1:3456
- **Result:** Task processed by AI, moved to Done

### 3. Updates Dashboard
- Counts pending/completed tasks
- Fetches Odoo financial data
- Updates `Dashboard.md` automatically

---

## 📋 Task File Formats

### Invoice Request
```markdown
---
type: invoice_request
client: Demo Corporation
amount: $10,000
description: AI automation services - May 2026
---

Create invoice for Demo Corporation
Amount: $10,000
Description: AI automation services - May 2026
Due Date: June 15, 2026
Contact: demo@democorp.com
```

### Email with Invoice
```markdown
---
item_type: email
from: client@example.com
subject: Invoice Request
---

Hi,

Please send invoice for consulting services.
Amount: $5,000
Client: ABC Company

Thanks!
```

### General Task
```markdown
---
type: task
---

Generate monthly financial report for April 2026
Include: Revenue, Expenses, Profit Margin, Top Clients
```

---

## ⚙️ Configuration

### Environment Variables
Required in `.claude/skills/odoo-mcp/scripts/.env`:

```bash
ODOO_URL=http://127.0.0.1:8069
ODOO_DB=tayyaba
ODOO_USERNAME=tayyabahussain685@gmail.com
ODOO_PASSWORD=your_password
```

### Claude CCR API
- **URL:** http://127.0.0.1:3456
- **API Key:** dummy (not validated)
- **Model:** claude-3-5-sonnet-20241022

---

## 📊 Features

### ✅ Automatic Task Routing
- Detects task type from metadata or content
- Routes to appropriate handler
- No manual intervention needed

### ✅ Odoo Integration
- Creates invoices automatically
- Extracts client and amount from text
- Validates data before creation

### ✅ Claude AI Processing
- Handles complex tasks
- Uses CCR API for local processing
- Fallback if API unavailable

### ✅ Completion Records
- Creates detailed completion logs
- Includes timestamps and results
- Stored in Done folder

### ✅ Dashboard Updates
- Real-time task counts
- Financial metrics from Odoo
- Automatic refresh after each task

---

## 🔧 Dependencies

### Required
```bash
pip install python-dotenv
```

### Optional (for Claude API)
```bash
pip install anthropic
```

### Odoo Client
Already included in `.claude/skills/odoo-mcp/scripts/odoo_client.py`

---

## 📝 Logs

### Location
```
AI_Employee_Vault/Logs/orchestrator.log
```

### Log Levels
- **INFO:** Normal operations
- **WARNING:** Non-critical issues
- **ERROR:** Failed operations

### Example Log
```
2026-05-11 14:30:00 - Orchestrator - INFO - 🤖 AI Employee Orchestrator initialized
2026-05-11 14:30:00 - Orchestrator - INFO - 📁 Monitoring: AI_Employee_Vault/Needs_Action
2026-05-11 14:30:00 - Orchestrator - INFO - ✅ Odoo connected: True
2026-05-11 14:30:00 - Orchestrator - INFO - 🧠 Claude available: True
2026-05-11 14:30:10 - Orchestrator - INFO - 📋 Found 1 task(s) to process
2026-05-11 14:30:10 - Orchestrator - INFO - 📄 Processing: demo_invoice.txt
2026-05-11 14:30:10 - Orchestrator - INFO - 🔍 Task type: invoice_request
2026-05-11 14:30:10 - Orchestrator - INFO - 💰 Handling invoice request
2026-05-11 14:30:12 - Orchestrator - INFO - ✅ Invoice created in Odoo: ID 123
2026-05-11 14:30:12 - Orchestrator - INFO - ✅ Moved to Done: demo_invoice.txt
2026-05-11 14:30:12 - Orchestrator - INFO - 📊 Dashboard updated
```

---

## 🎯 Use Cases

### 1. Automated Invoice Creation
Drop invoice request in Needs_Action → Orchestrator creates in Odoo → Task moved to Done

### 2. Email Processing
Email watcher creates task → Orchestrator extracts invoice details → Creates in Odoo

### 3. General Task Processing
Complex task in Needs_Action → Orchestrator calls Claude → Task completed and moved

### 4. Batch Processing
Multiple tasks in folder → Orchestrator processes all → Dashboard updated

---

## 🔍 Troubleshooting

### Orchestrator Not Starting
```bash
# Check Python version
python3 --version  # Should be 3.13+

# Check dependencies
pip install python-dotenv anthropic

# Check Odoo credentials
cat .claude/skills/odoo-mcp/scripts/.env
```

### Tasks Not Processing
```bash
# Check folder exists
ls -la AI_Employee_Vault/Needs_Action/

# Check permissions
chmod 755 AI_Employee_Vault/Needs_Action/

# Check logs
tail -f AI_Employee_Vault/Logs/orchestrator.log
```

### Odoo Connection Failed
```bash
# Check Odoo is running
curl http://127.0.0.1:8069/odoo/discuss

# Test Odoo connection
cd .claude/skills/odoo-mcp/scripts
python3 test_odoo_connection.py
```

### Claude API Not Working
```bash
# Check CCR API is running
curl http://127.0.0.1:3456

# Install anthropic library
pip install anthropic

# Check logs for errors
grep "Claude" AI_Employee_Vault/Logs/orchestrator.log
```

---

## 💡 Tips

### 1. Run in Background
```bash
# Using nohup
nohup python3 watchers/orchestrator.py > orchestrator.out 2>&1 &

# Using screen
screen -S orchestrator
python3 watchers/orchestrator.py
# Press Ctrl+A then D to detach
```

### 2. Auto-Start on Boot
```bash
# Add to crontab
crontab -e

# Add line:
@reboot cd /path/to/project && python3 watchers/orchestrator.py
```

### 3. Monitor Performance
```bash
# Watch logs in real-time
tail -f AI_Employee_Vault/Logs/orchestrator.log

# Count processed tasks
ls -1 AI_Employee_Vault/Done/ | wc -l

# Check dashboard
cat AI_Employee_Vault/Dashboard.md
```

---

## 🚀 Advanced Usage

### Custom Task Handlers
Extend the orchestrator by adding new task types:

```python
def _handle_custom_task(self, file_path: Path, content: str, metadata: Dict):
    """Handle custom task type"""
    logger.info("🎯 Handling custom task")
    # Your custom logic here
    self._move_to_done(file_path)
    self._update_dashboard()
```

### Integration with Other Services
Add new integrations:

```python
def _init_custom_service(self):
    """Initialize custom service"""
    # Your initialization code
    pass
```

---

## 📚 Related Documentation

- **Odoo Integration:** `.claude/skills/odoo-mcp/SKILL.md`
- **CEO Briefing:** `.claude/skills/ceo-briefing-skill/SKILL.md`
- **Ralph Loop:** `.claude/hooks/ralph-wiggum/README.md`

---

*AI Employee Watchers Documentation*  
*Last Updated: May 11, 2026*
