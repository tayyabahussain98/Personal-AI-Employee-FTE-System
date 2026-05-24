#!/usr/bin/env python3
"""
Dashboard Updater
Automatically updates Dashboard.md with latest system status
"""

import os
import sys
from pathlib import Path
from datetime import datetime
import json

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import Odoo client
try:
    from watchers.odoo_client import OdooClient
    ODOO_AVAILABLE = True
except ImportError:
    ODOO_AVAILABLE = False


def count_files_in_folder(folder_path):
    """Count files in a folder."""
    try:
        return len([f for f in Path(folder_path).iterdir() if f.is_file()])
    except Exception:
        return 0


def get_recent_files(folder_path, limit=5):
    """Get recent files from a folder."""
    try:
        files = sorted(
            [f for f in Path(folder_path).iterdir() if f.is_file()],
            key=lambda x: x.stat().st_mtime,
            reverse=True
        )
        return [f.name for f in files[:limit]]
    except Exception:
        return []


def get_odoo_data():
    """Fetch data from Odoo."""
    if not ODOO_AVAILABLE:
        return None
    
    try:
        client = OdooClient()
        if not client.connect():
            return None
        
        # Get invoices
        invoices = client.search_read('account.move', [
            ('move_type', '=', 'out_invoice')
        ], ['amount_total', 'state'])
        
        # Get bills
        bills = client.search_read('account.move', [
            ('move_type', '=', 'in_invoice')
        ], ['amount_total', 'state'])
        
        # Calculate totals
        total_revenue = sum(inv.get('amount_total', 0) for inv in invoices)
        total_expenses = sum(bill.get('amount_total', 0) for bill in bills)
        profit = total_revenue - total_expenses
        profit_margin = (profit / total_revenue * 100) if total_revenue > 0 else 0
        
        return {
            'revenue': total_revenue,
            'expenses': total_expenses,
            'profit': profit,
            'profit_margin': profit_margin,
            'invoice_count': len(invoices),
            'bill_count': len(bills)
        }
    except Exception as e:
        print(f"Error fetching Odoo data: {e}")
        return None


def update_dashboard(vault_path):
    """Update Dashboard.md with latest data."""
    vault = Path(vault_path)
    dashboard_path = vault / 'Dashboard.md'
    
    # Count files in folders
    needs_action_count = count_files_in_folder(vault / 'Needs_Action')
    done_count = count_files_in_folder(vault / 'Done')
    approved_count = count_files_in_folder(vault / 'Approved')
    inbox_count = count_files_in_folder(vault / 'Inbox')
    
    # Get recent files
    recent_done = get_recent_files(vault / 'Done', 5)
    recent_needs_action = get_recent_files(vault / 'Needs_Action', 5)
    
    # Get Odoo data
    odoo_data = get_odoo_data()
    
    # Determine status
    if needs_action_count > 0:
        status = "🟡 Processing"
    elif done_count > 0:
        status = "🟢 Active"
    else:
        status = "🟢 Ready"
    
    # Build dashboard content
    content = f"""# 📊 AI Employee Dashboard

**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 🎯 System Status

- **Status:** {status}
- **Odoo Connection:** {'🟢 Connected' if odoo_data else '🔴 Not Connected'}
- **Tasks Pending:** {needs_action_count}
- **Tasks Completed:** {done_count}
- **Inbox Items:** {inbox_count}

---

## 📈 Financial Overview

"""
    
    if odoo_data:
        content += f"""- **Total Revenue:** ${odoo_data['revenue']:,.2f}
- **Total Expenses:** ${odoo_data['expenses']:,.2f}
- **Profit:** ${odoo_data['profit']:,.2f}
- **Profit Margin:** {odoo_data['profit_margin']:.1f}%
- **Invoices:** {odoo_data['invoice_count']}
- **Bills:** {odoo_data['bill_count']}
"""
    else:
        content += """- **Total Revenue:** $0
- **Total Expenses:** $0
- **Profit:** $0
- **Profit Margin:** 0%
- **Invoices:** 0
- **Bills:** 0
"""
    
    content += """
---

## 📋 Task Summary

### Pending Tasks (Needs_Action)
"""
    
    if recent_needs_action:
        for file in recent_needs_action:
            content += f"- {file}\n"
    else:
        content += "- No pending tasks\n"
    
    content += """
### Completed Tasks (Done)
"""
    
    if recent_done:
        for file in recent_done[:5]:
            content += f"- ✅ {file}\n"
    else:
        content += "- No completed tasks\n"
    
    content += f"""
### Approved Items
- {approved_count} items approved

---

## 📊 Recent Activity

"""
    
    # Get latest activity
    all_recent = []
    
    # Check Done folder
    for file in recent_done[:3]:
        all_recent.append(f"✅ Completed: {file}")
    
    # Check Needs_Action folder
    for file in recent_needs_action[:2]:
        all_recent.append(f"⏳ Pending: {file}")
    
    if all_recent:
        for activity in all_recent:
            content += f"- {activity}\n"
    else:
        content += "- No recent activity\n"
    
    content += """
---

## 🔔 Latest Updates

"""
    
    # Add latest updates
    updates = []
    
    if needs_action_count > 0:
        updates.append(f"- {needs_action_count} task(s) waiting to be processed")
    
    if done_count > 0:
        updates.append(f"- {done_count} task(s) completed successfully")
    
    if odoo_data:
        updates.append(f"- Financial data synced from Odoo")
        if odoo_data['revenue'] > 0:
            updates.append(f"- Revenue: ${odoo_data['revenue']:,.2f}")
    
    if not updates:
        updates.append("- System ready for new tasks")
    
    for update in updates:
        content += f"{update}\n"
    
    content += """
---

*Dashboard updates automatically after each task*
"""
    
    # Write dashboard
    try:
        dashboard_path.write_text(content)
        print(f"✅ Dashboard updated: {dashboard_path}")
        return True
    except Exception as e:
        print(f"❌ Error updating dashboard: {e}")
        return False


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python3 update_dashboard.py <vault_path>")
        sys.exit(1)
    
    vault_path = sys.argv[1]
    
    if not Path(vault_path).exists():
        print(f"Error: Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    success = update_dashboard(vault_path)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
