#!/usr/bin/env python3
"""
Test Odoo Connection
Verify that Odoo is accessible and credentials are correct
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from odoo_client import OdooClient


def test_connection():
    """Test Odoo connection and authentication"""

    # Load environment variables
    load_dotenv()

    print("Testing Odoo Connection...")
    print("-" * 50)

    # Get configuration
    url = os.getenv('ODOO_URL', 'http://localhost:8069')
    database = os.getenv('ODOO_DB', 'ai_employee_db')
    username = os.getenv('ODOO_USERNAME', 'admin')
    password = os.getenv('ODOO_PASSWORD', 'admin')

    print(f"URL: {url}")
    print(f"Database: {database}")
    print(f"Username: {username}")
    print("-" * 50)

    try:
        # Create client
        client = OdooClient(url, database, username, password)

        # Authenticate
        uid = client.authenticate()

        print("[OK] Connected to Odoo successfully")
        print(f"[OK] User ID: {uid}")
        print(f"[OK] Database: {database}")

        # Test a simple query
        partners = client.search_read('res.partner', [], ['name'], limit=1)

        if partners:
            print("[OK] Query test successful")
            print(f"[OK] Sample partner: {partners[0]['name']}")

        # Get Odoo version info
        try:
            version_info = client.execute_kw('ir.module.module', 'search_read',
                                            args=[[('name', '=', 'base')]],
                                            kwargs={'fields': ['latest_version'], 'limit': 1})
            if version_info:
                print(f"[OK] Odoo Version: {version_info[0].get('latest_version', 'Unknown')}")
        except:
            print("[OK] Odoo Version: Unable to determine")

        print("-" * 50)
        print("[OK] All tests passed!")
        print("\nYou can now use the Odoo MCP server.")

        return True

    except Exception as e:
        print(f"\n[ERROR] Connection failed: {e}")
        print("\nTroubleshooting:")
        print("1. Check that Odoo is running at", url)
        print("2. Verify database name is correct")
        print("3. Check username and password")
        print("4. Ensure Odoo is accessible (try opening in browser)")

        return False


if __name__ == '__main__':
    success = test_connection()
    sys.exit(0 if success else 1)
