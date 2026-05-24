#!/usr/bin/env python3
"""
Test Invoice Creation
Test creating a draft invoice in Odoo
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from odoo_client import OdooClient


def test_invoice_creation():
    """Test creating a draft invoice"""

    # Load environment variables
    load_dotenv()

    print("Testing Invoice Creation...")
    print("-" * 50)

    try:
        # Create client
        client = OdooClient(
            url=os.getenv('ODOO_URL', 'http://localhost:8069'),
            database=os.getenv('ODOO_DB', 'ai_employee_db'),
            username=os.getenv('ODOO_USERNAME', 'admin'),
            password=os.getenv('ODOO_PASSWORD', 'admin')
        )

        # Authenticate
        client.authenticate()
        print("[OK] Authenticated with Odoo")

        # Check if test customer exists, create if not
        print("\nChecking for test customer...")
        customers = client.search_read('res.partner',
                                      [('name', '=', 'Test Customer AI Employee')],
                                      ['id'], limit=1)

        if not customers:
            print("Creating test customer...")
            customer_id = client.create('res.partner', {
                'name': 'Test Customer AI Employee',
                'email': 'test@aiemployee.com'
            })
            print(f"[OK] Created test customer (ID: {customer_id})")
        else:
            print(f"[OK] Test customer exists (ID: {customers[0]['id']})")

        # Create test invoice
        print("\nCreating test invoice...")
        invoice_lines = [
            {
                'product_name': 'AI Employee Setup Service',
                'quantity': 1,
                'price_unit': 500.00
            },
            {
                'product_name': 'Monthly Subscription',
                'quantity': 1,
                'price_unit': 99.00
            }
        ]

        invoice_id = client.create_invoice('Test Customer AI Employee', invoice_lines)

        print(f"[OK] Created draft invoice (ID: {invoice_id})")

        # Retrieve the invoice to verify
        print("\nVerifying invoice...")
        invoices = client.get_invoices(limit=1)

        if invoices:
            invoice = invoices[0]
            print(f"[OK] Invoice Number: {invoice.get('name', 'Draft')}")
            print(f"[OK] Customer: {invoice['partner_id'][1] if isinstance(invoice['partner_id'], list) else 'Unknown'}")
            print(f"[OK] Amount: ${invoice['amount_total']:.2f}")
            print(f"[OK] State: {invoice['state']}")

        print("-" * 50)
        print("[OK] Invoice creation test passed!")
        print(f"\nView invoice in Odoo:")
        print(f"{os.getenv('ODOO_URL')}/web#id={invoice_id}&model=account.move&view_type=form")

        return True

    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = test_invoice_creation()
    sys.exit(0 if success else 1)
