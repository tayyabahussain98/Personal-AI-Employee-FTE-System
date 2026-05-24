---
name: odoo-mcp
description: MCP server for Odoo ERP integration providing accounting and business operations including invoice management, customer data, financial reports, and transaction tracking. Use when working with invoices, payments, customers, financial reports, or when user mentions Odoo, accounting, ERP, or business finances.
---

# Odoo MCP Integration

Integrate with Odoo Community Edition for accounting and business management.

## Prerequisites

1. **Odoo Community Edition** - Installed and running at localhost:8069
2. **Odoo Database** - Created with accounting module installed
3. **Odoo User** - Admin or user with accounting permissions
4. **Python 3.13+**
5. **Node.js 24+** (for MCP protocol)

## Setup

### Step 1: Install Odoo Community Edition

#### Option A: Docker (Recommended for Development)

```bash
# Create docker-compose.yml
docker-compose up -d

# Access Odoo at http://localhost:8069
# Create database and install Accounting module
```

#### Option B: Local Installation

Follow official guide: https://www.odoo.com/documentation/19.0/administration/install.html

### Step 2: Configure Odoo Connection

Create `.env` file in project root (if not exists) and add:

```bash
# Odoo Configuration
ODOO_URL=http://localhost:8069
ODOO_DB=ai_employee_db
ODOO_USERNAME=admin
ODOO_PASSWORD=admin
```

**Security Note:** Never commit `.env` file to git. Already in `.gitignore`.

### Step 3: Install Python Dependencies

```bash
pip install requests python-dotenv
```

### Step 4: Test Odoo Connection

```bash
cd .claude/skills/odoo-mcp/scripts
python test_odoo_connection.py
```

Expected output:
```
✓ Connected to Odoo successfully
✓ User ID: 2
✓ Database: ai_employee_db
✓ Odoo Version: 19.0
```

### Step 5: Start MCP Server

```bash
# Start the MCP server
python odoo_mcp_server.py

# Or with PM2 for 24/7 operation
pm2 start odoo_mcp_pm2.json
```

## Available Tools

The Odoo MCP server exposes these tools to Claude Code:

### 1. `odoo_get_invoices`
Get list of customer invoices with filtering.

**Parameters:**
- `state` (optional): Filter by state (draft, posted, paid, cancel)
- `partner_name` (optional): Filter by customer name
- `limit` (optional): Number of records (default: 10)

**Example:**
```json
{
  "state": "posted",
  "limit": 5
}
```

### 2. `odoo_create_invoice`
Create a draft invoice (requires approval before posting).

**Parameters:**
- `partner_name`: Customer name
- `invoice_lines`: Array of line items
  - `product_name`: Product/service name
  - `quantity`: Quantity
  - `price_unit`: Unit price

**Example:**
```json
{
  "partner_name": "Client ABC",
  "invoice_lines": [
    {
      "product_name": "Consulting Services",
      "quantity": 10,
      "price_unit": 150.00
    }
  ]
}
```

### 3. `odoo_get_customers`
Get list of customers/partners.

**Parameters:**
- `search_term` (optional): Search by name
- `limit` (optional): Number of records (default: 10)

### 4. `odoo_get_payments`
Get list of payments received/made.

**Parameters:**
- `payment_type` (optional): inbound or outbound
- `state` (optional): draft, posted, reconciled
- `limit` (optional): Number of records (default: 10)

### 5. `odoo_get_financial_summary`
Get financial summary for a period.

**Parameters:**
- `period` (optional): this_month, last_month, this_quarter, this_year

**Returns:**
- Total revenue
- Total expenses
- Net profit
- Outstanding receivables
- Outstanding payables

### 6. `odoo_post_invoice`
Post a draft invoice (make it official).

**Parameters:**
- `invoice_id`: ID of the draft invoice

**Note:** This is a sensitive action and should require approval.

## Usage with AI Employee

### Automatic Invoice Creation

When a client requests an invoice via email or WhatsApp:

1. Gmail/WhatsApp watcher detects request
2. Creates action file in `Needs_Action/`
3. Claude Code reads the request
4. Calls `odoo_create_invoice` to create draft
5. Creates approval request in `Pending_Approval/`
6. Human approves
7. Claude calls `odoo_post_invoice` to finalize

### Weekly CEO Briefing Integration

The CEO Briefing Generator can now pull real financial data:

```python
# In ceo_briefing_generator.py
financial_summary = odoo_mcp.get_financial_summary(period='this_week')

briefing += f"""
## Financial Summary
- Revenue: ${financial_summary['revenue']:,.2f}
- Expenses: ${financial_summary['expenses']:,.2f}
- Net Profit: ${financial_summary['profit']:,.2f}
"""
```

### Human-in-the-Loop Workflow

For sensitive operations (posting invoices, creating payments):

```markdown
# /Pending_Approval/ODOO_POST_INVOICE_123.md
---
action: odoo_post_invoice
invoice_id: 123
customer: Client ABC
amount: $1,500.00
---

## Invoice Details
- Customer: Client ABC
- Amount: $1,500.00
- Description: Consulting Services - January 2026

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

## Configuration

### odoo_mcp_config.json

```json
{
  "server": {
    "name": "odoo-mcp",
    "version": "1.0.0"
  },
  "odoo": {
    "url": "${ODOO_URL}",
    "database": "${ODOO_DB}",
    "username": "${ODOO_USERNAME}",
    "password": "${ODOO_PASSWORD}"
  },
  "security": {
    "require_approval_for": [
      "odoo_post_invoice",
      "odoo_create_payment",
      "odoo_delete_invoice"
    ],
    "approval_threshold": {
      "invoice_amount": 500.00
    }
  },
  "logging": {
    "level": "INFO",
    "file": "../../AI_Employee_Vault/Logs/odoo_mcp.log"
  }
}
```

## Claude Code MCP Configuration

Add to your Claude Code MCP settings:

```json
{
  "mcpServers": {
    "odoo": {
      "command": "python",
      "args": [
        "/path/to/.claude/skills/odoo-mcp/scripts/odoo_mcp_server.py"
      ],
      "env": {
        "ODOO_URL": "http://localhost:8069",
        "ODOO_DB": "ai_employee_db",
        "ODOO_USERNAME": "admin",
        "ODOO_PASSWORD": "admin"
      }
    }
  }
}
```

## Security Best Practices

1. **Never commit credentials** - Use `.env` file
2. **Require approval for financial actions** - Use HITL workflow
3. **Audit all operations** - Log to `AI_Employee_Vault/Logs/`
4. **Use read-only user for queries** - Create separate Odoo user
5. **Validate amounts** - Check thresholds before posting
6. **Backup regularly** - Odoo database backups

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Connection refused | Check Odoo is running at localhost:8069 |
| Authentication failed | Verify credentials in .env |
| Module not found | Install: `pip install requests` |
| Permission denied | Check Odoo user has accounting permissions |
| Invalid database | Verify database name in .env |

## Testing

### Test Invoice Creation

```bash
# Create test invoice
python scripts/test_invoice_creation.py

# Expected: Draft invoice created in Odoo
# Check: http://localhost:8069/web#action=account.action_move_out_invoice_type
```

### Test Financial Summary

```bash
# Get financial summary
python scripts/test_financial_summary.py

# Expected: Revenue, expenses, profit displayed
```

## Integration with CEO Briefing

Update `watchers/ceo_briefing_generator.py`:

```python
from odoo_mcp_client import OdooMCPClient

odoo = OdooMCPClient()
financial_data = odoo.get_financial_summary(period='this_week')

# Use in briefing generation
```

## Files

```
odoo-mcp/
├── SKILL.md                      # This file
├── scripts/
│   ├── odoo_mcp_server.py        # Main MCP server
│   ├── odoo_client.py            # Odoo JSON-RPC client
│   ├── test_odoo_connection.py   # Connection test
│   ├── test_invoice_creation.py  # Invoice test
│   ├── odoo_mcp_config.json      # Configuration
│   ├── odoo_mcp_pm2.json         # PM2 config
│   └── requirements.txt          # Dependencies
└── references/
    ├── odoo-api-guide.md         # API documentation
    └── mcp-protocol.md           # MCP protocol reference
```

## Example Workflow

### Scenario: Client Requests Invoice

1. **Email arrives:** "Please send invoice for January consulting"
2. **Gmail Watcher** creates `EMAIL_client_invoice_request.md`
3. **Claude Code** reads the email and calls:
   ```
   odoo_create_invoice({
     partner_name: "Client ABC",
     invoice_lines: [{
       product_name: "Consulting Services - January",
       quantity: 1,
       price_unit: 1500.00
     }]
   })
   ```
4. **Odoo MCP** creates draft invoice #INV/2026/0001
5. **Claude** creates approval request in `Pending_Approval/`
6. **Human** reviews and moves to `Approved/`
7. **Claude** calls `odoo_post_invoice(invoice_id: 123)`
8. **Odoo MCP** posts the invoice
9. **Claude** sends email with invoice PDF to client
10. **Task** moved to `Done/`

## Logs

All operations logged to:
```
AI_Employee_Vault/Logs/odoo_mcp_YYYY-MM-DD.log
```

Example log entry:
```
2026-04-30 19:30:00 - OdooMCP - INFO - Created draft invoice #INV/2026/0001 for Client ABC ($1,500.00)
2026-04-30 19:35:00 - OdooMCP - INFO - Posted invoice #INV/2026/0001 after approval
```

## Stop MCP Server

```bash
# If running directly: Ctrl+C

# If running with PM2
pm2 stop odoo-mcp
pm2 delete odoo-mcp
```

---

*Odoo MCP Server v1.0 - Gold Tier Feature*
