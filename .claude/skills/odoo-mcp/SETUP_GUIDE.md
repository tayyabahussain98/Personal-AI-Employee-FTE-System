# Odoo MCP Server Setup Guide

## Quick Start

This guide will help you set up the Odoo MCP server for your AI Employee project.

## Prerequisites

- Docker and Docker Compose installed
- Python 3.13+ with pip
- PM2 installed (already done)

## Step 1: Start Odoo with Docker

```bash
# Start Odoo and PostgreSQL
docker-compose up -d

# Check containers are running
docker ps

# Expected output:
# - odoo_app (port 8069)
# - odoo_postgres (port 5432)
```

## Step 2: Initial Odoo Setup

1. Open browser: http://localhost:8069
2. Create database:
   - Database Name: `ai_employee_db`
   - Email: `admin@example.com`
   - Password: `admin`
   - Language: English
   - Country: Your country
3. Install Accounting module:
   - Go to Apps
   - Search for "Accounting"
   - Click Install

## Step 3: Configure Environment Variables

Your `.env` file should already have Odoo configuration:

```bash
ODOO_URL=http://localhost:8069
ODOO_DB=ai_employee_db
ODOO_USERNAME=admin
ODOO_PASSWORD=admin
```

## Step 4: Install Python Dependencies

```bash
cd .claude/skills/odoo-mcp/scripts
pip install -r requirements.txt
```

## Step 5: Test Connection

```bash
python test_odoo_connection.py
```

Expected output:
```
✓ Connected to Odoo successfully
✓ User ID: 2
✓ Database: ai_employee_db
✓ Odoo Version: 19.0
```

## Step 6: Test Invoice Creation

```bash
python test_invoice_creation.py
```

This will:
- Create a test customer
- Create a draft invoice
- Verify the invoice in Odoo

## Step 7: Start MCP Server

### Option A: Direct Run (for testing)

```bash
python odoo_mcp_server.py
```

### Option B: PM2 (for 24/7 operation)

```bash
pm2 start odoo_mcp_pm2.json
pm2 status
pm2 logs odoo-mcp
```

## Step 8: Verify Integration

Check that the MCP server is logging to:
```
AI_Employee_Vault/Logs/odoo_mcp_YYYY-MM-DD.log
```

## Usage Examples

### Get Invoices

```bash
echo '{"tool":"odoo_get_invoices","params":{"state":"posted","limit":5}}' | python odoo_mcp_server.py
```

### Create Invoice

```bash
echo '{
  "tool":"odoo_create_invoice",
  "params":{
    "partner_name":"Test Customer AI Employee",
    "invoice_lines":[
      {"product_name":"Consulting","quantity":1,"price_unit":500.00}
    ]
  }
}' | python odoo_mcp_server.py
```

### Get Financial Summary

```bash
echo '{"tool":"odoo_get_financial_summary","params":{"period":"this_month"}}' | python odoo_mcp_server.py
```

## Integration with CEO Briefing

Update `watchers/ceo_briefing_generator.py` to use Odoo data:

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / '.claude/skills/odoo-mcp/scripts'))

from odoo_client import OdooClient
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize Odoo client
odoo = OdooClient(
    url=os.getenv('ODOO_URL'),
    database=os.getenv('ODOO_DB'),
    username=os.getenv('ODOO_USERNAME'),
    password=os.getenv('ODOO_PASSWORD')
)
odoo.authenticate()

# Get financial summary
summary = odoo.get_financial_summary(period='this_week')

# Use in briefing
briefing = f"""
## Financial Summary (This Week)
- **Revenue:** ${summary['revenue']:,.2f}
- **Expenses:** ${summary['expenses']:,.2f}
- **Net Profit:** ${summary['profit']:,.2f}
- **Outstanding Receivables:** ${summary['outstanding_receivables']:,.2f}
"""
```

## Troubleshooting

### Odoo Not Starting

```bash
# Check Docker logs
docker logs odoo_app

# Restart containers
docker-compose restart
```

### Connection Refused

```bash
# Verify Odoo is running
curl http://localhost:8069/web/database/selector

# Check firewall settings
```

### Authentication Failed

```bash
# Verify credentials in .env
cat .env | grep ODOO

# Try logging in via browser
# http://localhost:8069
```

### Module Not Found

```bash
# Install missing dependencies
pip install requests python-dotenv python-dateutil
```

## Security Notes

1. **Change default password** - Use strong password in production
2. **Use environment variables** - Never commit credentials
3. **Enable HTTPS** - For production deployments
4. **Backup database** - Regular backups of PostgreSQL
5. **Limit API access** - Create read-only user for queries

## Stopping Services

```bash
# Stop PM2 process
pm2 stop odoo-mcp
pm2 delete odoo-mcp

# Stop Docker containers
docker-compose down

# Stop and remove volumes (WARNING: deletes data)
docker-compose down -v
```

## Next Steps

1. Create sample customers in Odoo
2. Create sample invoices
3. Test the full workflow with Claude Code
4. Integrate with CEO Briefing Generator
5. Set up automated backups

## Resources

- Odoo Documentation: https://www.odoo.com/documentation/19.0/
- Docker Compose Guide: https://docs.docker.com/compose/
- MCP Protocol: https://modelcontextprotocol.io/

---

*Odoo MCP Server Setup Guide - AI Employee Project*
