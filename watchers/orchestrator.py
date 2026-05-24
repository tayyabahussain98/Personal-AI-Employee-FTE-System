#!/usr/bin/env python3
"""
AI Employee Orchestrator
Monitors Needs_Action folder and routes tasks to appropriate handlers
"""

import os
import sys
import time
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / '.claude/skills/odoo-mcp/scripts'))

from odoo_client import OdooClient

# Try to import anthropic for Claude API calls
try:
    from anthropic import Anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False
    print("⚠️  Warning: anthropic library not installed. Claude API calls will be skipped.")
    print("   Install with: pip install anthropic")

# Load environment variables
load_dotenv()
load_dotenv(Path(__file__).parent.parent / '.claude/skills/odoo-mcp/scripts/.env')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('AI_Employee_Vault/Logs/orchestrator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('Orchestrator')


class AIEmployeeOrchestrator:
    """Main orchestrator for AI Employee tasks"""
    
    def __init__(self, vault_path: str = "AI_Employee_Vault"):
        """
        Initialize orchestrator.
        
        Args:
            vault_path: Path to AI Employee Vault
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / "Needs_Action"
        self.done = self.vault_path / "Done"
        self.dashboard = self.vault_path / "Dashboard.md"
        
        # Initialize Odoo client
        self.odoo = self._init_odoo()
        
        # Initialize Claude client
        self.claude = self._init_claude()
        
        logger.info("🤖 AI Employee Orchestrator initialized")
        logger.info(f"📁 Monitoring: {self.needs_action}")
        logger.info(f"✅ Odoo connected: {self.odoo is not None}")
        logger.info(f"🧠 Claude available: {self.claude is not None}")
    
    def _init_odoo(self) -> Optional[OdooClient]:
        """Initialize Odoo client with credentials from .env"""
        try:
            url = os.getenv('ODOO_URL')
            database = os.getenv('ODOO_DB')
            username = os.getenv('ODOO_USERNAME')
            password = os.getenv('ODOO_PASSWORD')
            
            if not all([url, database, username, password]):
                logger.warning("⚠️  Odoo credentials not found in .env file")
                return None
            
            odoo = OdooClient(url, database, username, password)
            odoo.authenticate()
            logger.info(f"✅ Connected to Odoo: {database}")
            return odoo
            
        except Exception as e:
            logger.error(f"❌ Failed to connect to Odoo: {e}")
            return None
    
    def _init_claude(self) -> Optional[Anthropic]:
        """Initialize Claude client for CCR API"""
        if not ANTHROPIC_AVAILABLE:
            return None
        
        try:
            claude = Anthropic(
                base_url="http://127.0.0.1:3456",
                api_key="dummy"
            )
            logger.info("✅ Claude CCR API client initialized")
            return claude
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Claude client: {e}")
            return None
    
    def monitor(self, interval: int = 30):
        """
        Monitor Needs_Action folder and process tasks.
        
        Args:
            interval: Check interval in seconds (default: 30)
        """
        logger.info(f"👀 Starting monitoring (checking every {interval} seconds)")
        logger.info("Press Ctrl+C to stop")
        
        try:
            while True:
                self._check_and_process_tasks()
                time.sleep(interval)
                
        except KeyboardInterrupt:
            logger.info("\n🛑 Monitoring stopped by user")
        except Exception as e:
            logger.error(f"❌ Monitoring error: {e}")
    
    def process_once(self):
        """Process tasks once without looping (for demo)"""
        logger.info("🎬 Demo mode: Processing tasks once")
        self._check_and_process_tasks()
        logger.info("✅ Demo processing complete")
    
    def _check_and_process_tasks(self):
        """Check for new tasks and process them"""
        if not self.needs_action.exists():
            logger.warning(f"⚠️  Needs_Action folder not found: {self.needs_action}")
            return
        
        # Get all files in Needs_Action
        files = list(self.needs_action.glob('*'))
        
        if not files:
            return
        
        logger.info(f"📋 Found {len(files)} task(s) to process")
        
        for file_path in files:
            if file_path.is_file():
                self._process_task(file_path)
    
    def _process_task(self, file_path: Path):
        """
        Process a single task file.
        
        Args:
            file_path: Path to task file
        """
        # Check if file still exists (may have been processed already)
        if not file_path.exists():
            return
            
        logger.info(f"📄 Processing: {file_path.name}")
        
        try:
            # Read file content
            content = file_path.read_text(encoding='utf-8')
            
            # Parse frontmatter if exists
            metadata = self._parse_frontmatter(content)
            
            # Determine task type and route
            task_type = self._determine_task_type(file_path, content, metadata)
            
            logger.info(f"🔍 Task type: {task_type}")
            
            # Route to appropriate handler
            if task_type == 'invoice_request':
                self._handle_invoice_request(file_path, content, metadata)
            elif task_type == 'email_invoice':
                self._handle_email_invoice(file_path, content, metadata)
            elif task_type == 'task':
                self._handle_general_task(file_path, content, metadata)
            else:
                logger.warning(f"⚠️  Unknown task type: {task_type}")
                self._handle_general_task(file_path, content, metadata)
            
        except Exception as e:
            logger.error(f"❌ Error processing {file_path.name}: {e}")
    
    def _parse_frontmatter(self, content: str) -> Dict:
        """Parse YAML frontmatter from file content"""
        metadata = {}
        
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                frontmatter = parts[1].strip()
                for line in frontmatter.split('\n'):
                    if ':' in line:
                        key, value = line.split(':', 1)
                        metadata[key.strip()] = value.strip()
        
        return metadata
    
    def _determine_task_type(self, file_path: Path, content: str, metadata: Dict) -> str:
        """Determine task type from filename, content, and metadata"""
        
        # Check metadata first
        if 'type' in metadata:
            return metadata['type']
        
        if 'item_type' in metadata and metadata['item_type'] == 'email':
            # Check if email contains invoice keywords
            invoice_keywords = ['invoice', 'bill', 'payment', 'amount', 'due']
            content_lower = content.lower()
            if any(keyword in content_lower for keyword in invoice_keywords):
                return 'email_invoice'
        
        # Check filename
        filename_lower = file_path.name.lower()
        if 'invoice' in filename_lower:
            return 'invoice_request'
        
        # Default to general task
        return 'task'
    
    def _handle_invoice_request(self, file_path: Path, content: str, metadata: Dict):
        """Handle invoice creation request"""
        logger.info("💰 Handling invoice request")
        
        if not self.odoo:
            logger.error("❌ Odoo not connected - cannot create invoice")
            return
        
        try:
            # Extract invoice details from content
            invoice_data = self._extract_invoice_data(content, metadata)
            
            if not invoice_data:
                logger.error("❌ Could not extract invoice data")
                return
            
            logger.info(f"📊 Invoice data: {invoice_data}")
            
            # Create invoice in Odoo
            invoice_id = self.odoo.create_invoice(
                partner_name=invoice_data['client'],
                invoice_lines=[{
                    'product_name': invoice_data['description'],
                    'quantity': 1,
                    'price_unit': invoice_data['amount']
                }]
            )
            
            logger.info(f"✅ Invoice created in Odoo: ID {invoice_id}")
            
            # Move to Done FIRST
            self._move_to_done(file_path)
            
            # Create completion record AFTER moving
            self._create_completion_record(file_path, {
                'type': 'invoice_created',
                'invoice_id': invoice_id,
                'client': invoice_data['client'],
                'amount': invoice_data['amount'],
                'description': invoice_data['description']
            })
            
            # Update dashboard
            self._update_dashboard()
            
        except Exception as e:
            logger.error(f"❌ Failed to create invoice: {e}")
    
    def _handle_email_invoice(self, file_path: Path, content: str, metadata: Dict):
        """Handle email with invoice request"""
        logger.info("📧 Handling email invoice request")
        
        # Extract invoice details from email
        invoice_data = self._extract_invoice_from_email(content)
        
        if invoice_data and self.odoo:
            try:
                # Create invoice
                invoice_id = self.odoo.create_invoice(
                    partner_name=invoice_data['client'],
                    invoice_lines=[{
                        'product_name': invoice_data['description'],
                        'quantity': 1,
                        'price_unit': invoice_data['amount']
                    }]
                )
                
                logger.info(f"✅ Invoice created from email: ID {invoice_id}")
                
                # Create completion record
                self._create_completion_record(file_path, {
                    'type': 'email_invoice_created',
                    'invoice_id': invoice_id,
                    'client': invoice_data['client'],
                    'amount': invoice_data['amount']
                })
                
                # Move to Done
                self._move_to_done(file_path)
                
                # Update dashboard
                self._update_dashboard()
                
            except Exception as e:
                logger.error(f"❌ Failed to create invoice from email: {e}")
        else:
            # Fallback to general task handler
            self._handle_general_task(file_path, content, metadata)
    
    def _handle_general_task(self, file_path: Path, content: str, metadata: Dict):
        """Handle general task using Claude API"""
        logger.info("🧠 Handling general task with Claude")
        
        if not self.claude:
            logger.warning("⚠️  Claude not available - moving task to Done without processing")
            self._move_to_done(file_path)
            return
        
        try:
            # Call Claude API
            response = self.claude.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1024,
                messages=[{
                    "role": "user",
                    "content": f"Process this task:\n\n{content}"
                }]
            )
            
            result = response.content[0].text
            logger.info(f"✅ Claude processed task")
            
            # Move to Done FIRST
            self._move_to_done(file_path)
            
            # Create completion record AFTER moving
            self._create_completion_record(file_path, {
                'type': 'task_completed',
                'result': result[:500]  # First 500 chars
            })
            
            # Update dashboard
            self._update_dashboard()
            
        except Exception as e:
            logger.error(f"❌ Failed to process task with Claude: {e}")
            # Move to Done anyway
            self._move_to_done(file_path)
    
    def _extract_invoice_data(self, content: str, metadata: Dict) -> Optional[Dict]:
        """Extract invoice data from content"""
        data = {
            'client': None,
            'amount': 0.0,
            'description': 'Services rendered'
        }
        
        # Try to extract from metadata first
        if 'client' in metadata:
            data['client'] = metadata['client']
        if 'amount' in metadata:
            data['amount'] = float(metadata['amount'].replace('$', '').replace(',', ''))
        if 'description' in metadata:
            data['description'] = metadata['description']
        
        # Parse content for missing data
        lines = content.split('\n')
        for line in lines:
            line_lower = line.lower()
            
            # Extract client
            if not data['client'] and ('client' in line_lower or 'customer' in line_lower or 'company' in line_lower):
                parts = line.split(':', 1)
                if len(parts) == 2:
                    data['client'] = parts[1].strip()
            
            # Extract amount
            if data['amount'] == 0.0 and ('amount' in line_lower or '$' in line):
                import re
                amounts = re.findall(r'\$?[\d,]+\.?\d*', line)
                if amounts:
                    amount_str = amounts[0].replace('$', '').replace(',', '')
                    try:
                        data['amount'] = float(amount_str)
                    except ValueError:
                        pass
            
            # Extract description
            if data['description'] == 'Services rendered' and 'description' in line_lower:
                parts = line.split(':', 1)
                if len(parts) == 2:
                    data['description'] = parts[1].strip()
        
        # Validate required fields
        if not data['client'] or data['amount'] == 0.0:
            return None
        
        return data
    
    def _extract_invoice_from_email(self, content: str) -> Optional[Dict]:
        """Extract invoice details from email content"""
        # Similar to _extract_invoice_data but more email-specific
        return self._extract_invoice_data(content, {})
    
    def _create_completion_record(self, original_file: Path, result: Dict):
        """Create a completion record in Done folder"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        record_name = f"COMPLETED_{original_file.stem}_{timestamp}.md"
        record_path = self.done / record_name
        
        # Create markdown record
        record_content = f"""---
original_file: {original_file.name}
completed_at: {datetime.now().isoformat()}
type: {result.get('type', 'unknown')}
---

# Task Completion Record

**Original File:** {original_file.name}  
**Completed:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Type:** {result.get('type', 'unknown')}

## Result

"""
        
        # Add type-specific details
        if result.get('type') == 'invoice_created':
            record_content += f"""
**Invoice ID:** {result.get('invoice_id')}  
**Client:** {result.get('client')}  
**Amount:** ${result.get('amount', 0):.2f}  
**Description:** {result.get('description')}

✅ Invoice created successfully in Odoo
"""
        elif result.get('type') == 'task_completed':
            record_content += f"""
**Result:**
{result.get('result', 'Task completed')}

✅ Task processed by Claude AI
"""
        
        record_content += f"""

---
*Processed by AI Employee Orchestrator*
"""
        
        record_path.write_text(record_content, encoding='utf-8')
        logger.info(f"📝 Created completion record: {record_name}")
    
    def _move_to_done(self, file_path: Path):
        """Move file to Done folder"""
        try:
            dest = self.done / file_path.name
            file_path.rename(dest)
            logger.info(f"✅ Moved to Done: {file_path.name}")
        except Exception as e:
            logger.error(f"❌ Failed to move file: {e}")
    
    def _update_dashboard(self):
        """Update Dashboard.md with latest stats"""
        try:
            # Count files
            needs_action_count = len(list(self.needs_action.glob('*')))
            done_count = len(list(self.done.glob('*')))
            
            # Get Odoo stats if available
            odoo_stats = {}
            if self.odoo:
                try:
                    summary = self.odoo.get_financial_summary(period='this_month')
                    odoo_stats = {
                        'revenue': summary.get('revenue', 0),
                        'expenses': summary.get('expenses', 0),
                        'profit': summary.get('profit', 0)
                    }
                except:
                    pass
            
            # Update dashboard
            dashboard_content = f"""# 📊 AI Employee Dashboard

**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 🎯 System Status

- **Status:** 🟢 Active
- **Odoo Connection:** {'🟢 Connected' if self.odoo else '🔴 Not Connected'}
- **Tasks Pending:** {needs_action_count}
- **Tasks Completed:** {done_count}

---

## 📈 Financial Overview

- **Total Revenue:** ${odoo_stats.get('revenue', 0):,.2f}
- **Total Expenses:** ${odoo_stats.get('expenses', 0):,.2f}
- **Profit:** ${odoo_stats.get('profit', 0):,.2f}

---

## 📋 Task Summary

### Pending Tasks (Needs_Action)
{needs_action_count} task(s) pending

### Completed Tasks (Done)
{done_count} task(s) completed

---

## 🔔 Latest Updates

- Dashboard updated automatically by Orchestrator

---

*Dashboard updates automatically after each task*
"""
            
            self.dashboard.write_text(dashboard_content, encoding='utf-8')
            logger.info("📊 Dashboard updated")
            
        except Exception as e:
            logger.error(f"❌ Failed to update dashboard: {e}")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='AI Employee Orchestrator')
    parser.add_argument('vault_path', nargs='?', default='AI_Employee_Vault',
                       help='Path to AI Employee Vault (default: AI_Employee_Vault)')
    parser.add_argument('--interval', type=int, default=10,
                       help='Check interval in seconds (default: 10)')
    
    args = parser.parse_args()
    
    # Create orchestrator
    orchestrator = AIEmployeeOrchestrator(args.vault_path)
    
    # Start monitoring
    orchestrator.monitor(interval=args.interval)


if __name__ == '__main__':
    main()
