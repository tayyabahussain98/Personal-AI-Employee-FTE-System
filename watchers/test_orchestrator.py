#!/usr/bin/env python3
"""
Test script for AI Employee Orchestrator
Creates sample tasks and tests orchestrator functionality
"""

import os
import sys
from pathlib import Path
from datetime import datetime

# Test task templates
INVOICE_TASK = """---
type: invoice_request
client: Test Corporation
amount: $5,000
description: Consulting services - Test
---

Create invoice for Test Corporation
Amount: $5,000
Description: Consulting services - Test
Due Date: June 30, 2026
Contact: test@testcorp.com
"""

EMAIL_INVOICE_TASK = """---
item_type: email
from: client@example.com
subject: Invoice Request
---

Hi,

Please send invoice for consulting services.
Amount: $3,500
Client: ABC Company
Description: Web development services

Thanks!
"""

GENERAL_TASK = """---
type: task
---

Generate a summary report of completed tasks for this week.
Include task counts, completion times, and any issues encountered.
"""


def create_test_tasks(vault_path: str = "AI_Employee_Vault"):
    """Create test tasks in Needs_Action folder"""
    needs_action = Path(vault_path) / "Needs_Action"
    
    if not needs_action.exists():
        print(f"❌ Needs_Action folder not found: {needs_action}")
        return False
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # Create invoice task
    invoice_file = needs_action / f"test_invoice_{timestamp}.txt"
    invoice_file.write_text(INVOICE_TASK, encoding='utf-8')
    print(f"✅ Created: {invoice_file.name}")
    
    # Create email invoice task
    email_file = needs_action / f"test_email_invoice_{timestamp}.md"
    email_file.write_text(EMAIL_INVOICE_TASK, encoding='utf-8')
    print(f"✅ Created: {email_file.name}")
    
    # Create general task
    task_file = needs_action / f"test_task_{timestamp}.txt"
    task_file.write_text(GENERAL_TASK, encoding='utf-8')
    print(f"✅ Created: {task_file.name}")
    
    print(f"\n📋 Created 3 test tasks in {needs_action}")
    print(f"\n💡 Now run: python3 watchers/orchestrator.py")
    print(f"   The orchestrator will process these tasks automatically")
    
    return True


def clean_test_tasks(vault_path: str = "AI_Employee_Vault"):
    """Clean up test tasks from Needs_Action and Done folders"""
    needs_action = Path(vault_path) / "Needs_Action"
    done = Path(vault_path) / "Done"
    
    count = 0
    
    # Clean Needs_Action
    if needs_action.exists():
        for file in needs_action.glob('test_*'):
            file.unlink()
            count += 1
            print(f"🗑️  Removed: {file.name}")
    
    # Clean Done
    if done.exists():
        for file in done.glob('test_*'):
            file.unlink()
            count += 1
            print(f"🗑️  Removed: {file.name}")
        
        for file in done.glob('COMPLETED_test_*'):
            file.unlink()
            count += 1
            print(f"🗑️  Removed: {file.name}")
    
    print(f"\n✅ Cleaned {count} test file(s)")
    
    return True


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Test AI Employee Orchestrator')
    parser.add_argument('action', choices=['create', 'clean'],
                       help='Action to perform: create test tasks or clean them up')
    parser.add_argument('--vault', default='AI_Employee_Vault',
                       help='Path to AI Employee Vault (default: AI_Employee_Vault)')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("🧪 AI Employee Orchestrator - Test Script")
    print("=" * 60)
    print()
    
    if args.action == 'create':
        create_test_tasks(args.vault)
    elif args.action == 'clean':
        clean_test_tasks(args.vault)


if __name__ == '__main__':
    main()
