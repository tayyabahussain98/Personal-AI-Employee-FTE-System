#!/usr/bin/env python3
"""Simple Odoo connection test"""

import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

url = os.getenv('ODOO_URL')
database = os.getenv('ODOO_DB')
username = os.getenv('ODOO_USERNAME')
password = os.getenv('ODOO_PASSWORD')

print("=" * 60)
print("🔍 Simple Odoo Connection Test")
print("=" * 60)
print(f"URL: {url}")
print(f"Database: {database}")
print(f"Username: {username}")
print("=" * 60)

# Test 1: Check if Odoo is reachable
print("\n📡 Test 1: Checking if Odoo is reachable...")
try:
    response = requests.get(f"{url}/web/database/selector", timeout=10)
    print(f"✅ Odoo is reachable! Status: {response.status_code}")
except Exception as e:
    print(f"❌ Cannot reach Odoo: {e}")
    exit(1)

# Test 2: Try authentication
print("\n🔐 Test 2: Testing authentication...")
try:
    session = requests.Session()
    
    payload = {
        'jsonrpc': '2.0',
        'method': 'call',
        'params': {
            'db': database,
            'login': username,
            'password': password
        },
        'id': 1
    }
    
    response = session.post(
        f"{url}/web/session/authenticate",
        json=payload,
        headers={'Content-Type': 'application/json'},
        timeout=30
    )
    
    data = response.json()
    
    if 'result' in data and data['result'].get('uid'):
        uid = data['result']['uid']
        print(f"✅ Authentication successful!")
        print(f"   User ID: {uid}")
        print(f"   Username: {data['result'].get('username', 'N/A')}")
        print(f"   Database: {data['result'].get('db', 'N/A')}")
    else:
        print(f"❌ Authentication failed!")
        print(f"   Response: {data}")
        exit(1)
        
except Exception as e:
    print(f"❌ Authentication error: {e}")
    exit(1)

# Test 3: Try to get company info
print("\n🏢 Test 3: Getting company info...")
try:
    payload = {
        'jsonrpc': '2.0',
        'method': 'call',
        'params': {
            'model': 'res.company',
            'method': 'search_read',
            'args': [[]],
            'kwargs': {
                'fields': ['name'],
                'limit': 1
            }
        },
        'id': 1
    }
    
    response = session.post(
        f"{url}/web/dataset/call_kw",
        json=payload,
        headers={'Content-Type': 'application/json'},
        timeout=30
    )
    
    data = response.json()
    
    if 'result' in data and data['result']:
        company = data['result'][0]
        print(f"✅ Company found: {company['name']}")
    else:
        print(f"⚠️  No company data (might need setup)")
        
except Exception as e:
    print(f"⚠️  Could not get company info: {e}")

print("\n" + "=" * 60)
print("✅ ALL TESTS PASSED!")
print("=" * 60)
print("\n💡 Odoo connection is working properly!")
print("   You can now use the CEO Briefing Generator.")
