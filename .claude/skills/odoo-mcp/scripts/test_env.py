#!/usr/bin/env python3
"""
Test if .env file is loading correctly
"""

import os
from dotenv import load_dotenv
from pathlib import Path

print("🔍 Testing .env file loading...")
print("=" * 60)

# Check if .env file exists
env_file = Path(__file__).parent / '.env'
print(f"\n📁 Looking for .env at: {env_file}")
print(f"   Exists: {env_file.exists()}")

if env_file.exists():
    print(f"   Size: {env_file.stat().st_size} bytes")

# Load .env
print("\n📥 Loading .env file...")
load_dotenv()

# Check environment variables
print("\n🔑 Environment Variables:")
print("-" * 60)

odoo_url = os.getenv('ODOO_URL')
odoo_db = os.getenv('ODOO_DB')
odoo_username = os.getenv('ODOO_USERNAME')
odoo_password = os.getenv('ODOO_PASSWORD')

print(f"ODOO_URL:      {odoo_url if odoo_url else '❌ NOT SET'}")
print(f"ODOO_DB:       {odoo_db if odoo_db else '❌ NOT SET'}")
print(f"ODOO_USERNAME: {odoo_username if odoo_username else '❌ NOT SET'}")
print(f"ODOO_PASSWORD: {'✅ SET (hidden)' if odoo_password else '❌ NOT SET'}")

if odoo_password:
    print(f"   Length: {len(odoo_password)} characters")
    print(f"   First char: {odoo_password[0] if odoo_password else 'N/A'}")
    print(f"   Last char: {odoo_password[-1] if odoo_password else 'N/A'}")

print("\n" + "=" * 60)

# Check if all required variables are set
if all([odoo_url, odoo_db, odoo_username, odoo_password]):
    print("✅ All environment variables are set!")
else:
    print("❌ Some environment variables are missing!")
    print("\n💡 Make sure .env file contains:")
    print("   ODOO_URL=http://localhost:8069")
    print("   ODOO_DB=odoo_ai_employee")
    print("   ODOO_USERNAME=your_email@gmail.com")
    print("   ODOO_PASSWORD=your_password")
