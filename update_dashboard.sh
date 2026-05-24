#!/bin/bash
# Update Dashboard - Quick command to update Dashboard.md

python3 watchers/update_dashboard.py AI_Employee_Vault

if [ $? -eq 0 ]; then
    echo "✅ Dashboard updated successfully!"
else
    echo "❌ Dashboard update failed"
    exit 1
fi
