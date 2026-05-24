#!/usr/bin/env python3
"""
Enhanced CEO Briefing Generator
Generates comprehensive Monday Morning CEO Briefing with:
- Odoo financial data
- Social media metrics
- Task completion tracking
- Proactive suggestions
- Error recovery and retry mechanisms
"""

import os
import sys
from pathlib import Path
from datetime import datetime, timedelta
from dotenv import load_dotenv
import json
import logging
import time
from typing import Optional, Dict, Any

# Add odoo-mcp to path
odoo_mcp_path = Path(__file__).parent.parent / '.claude' / 'skills' / 'odoo-mcp' / 'scripts'
sys.path.insert(0, str(odoo_mcp_path))

# Load environment variables from odoo-mcp scripts folder
env_path = odoo_mcp_path / '.env'
load_dotenv(env_path)

# Setup logging
log_folder = Path(__file__).parent.parent / '.claude' / 'AI_Employee_Vault' / 'Logs'
log_folder.mkdir(parents=True, exist_ok=True)
log_file = log_folder / f'ceo_briefing_{datetime.now().strftime("%Y-%m-%d")}.log'

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('CEOBriefing')

try:
    from odoo_client import OdooClient
    ODOO_AVAILABLE = True
except ImportError:
    ODOO_AVAILABLE = False
    print("⚠️  Odoo client not available - financial data will be skipped")


class CEOBriefingGenerator:
    """Generate comprehensive CEO briefings with error recovery"""
    
    # Retry configuration
    MAX_RETRIES = 3
    RETRY_DELAY = 2  # seconds
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.briefings_folder = self.vault_path / 'Briefings'
        self.done_folder = self.vault_path / 'Done'
        self.logs_folder = self.vault_path / 'Logs'
        
        # Create briefings folder if not exists
        self.briefings_folder.mkdir(exist_ok=True)
        
        logger.info(f"Initializing CEO Briefing Generator")
        logger.info(f"Vault path: {self.vault_path}")
        
        # Initialize Odoo client if available
        self.odoo_client = None
        if ODOO_AVAILABLE:
            self.odoo_client = self._connect_odoo_with_retry()
    
    def _connect_odoo_with_retry(self) -> Optional[Any]:
        """Connect to Odoo with retry mechanism"""
        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                logger.info(f"Attempting Odoo connection (attempt {attempt}/{self.MAX_RETRIES})")
                client = OdooClient(
                    url=os.getenv('ODOO_URL', 'http://localhost:8069'),
                    database=os.getenv('ODOO_DB', 'odoo_ai_employee'),
                    username=os.getenv('ODOO_USERNAME', 'admin'),
                    password=os.getenv('ODOO_PASSWORD', 'admin')
                )
                client.authenticate()
                logger.info("✅ Connected to Odoo successfully")
                print("✅ Connected to Odoo")
                return client
            except Exception as e:
                logger.warning(f"Odoo connection attempt {attempt} failed: {e}")
                if attempt < self.MAX_RETRIES:
                    logger.info(f"Retrying in {self.RETRY_DELAY} seconds...")
                    time.sleep(self.RETRY_DELAY)
                else:
                    logger.error(f"Failed to connect to Odoo after {self.MAX_RETRIES} attempts")
                    print(f"⚠️  Could not connect to Odoo: {e}")
        return None
    
    def get_date_range(self, days=7):
        """Get date range for last N days"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        return start_date, end_date
    
    def get_financial_data(self) -> Optional[Dict[str, Any]]:
        """Get financial data from Odoo with error recovery"""
        if not self.odoo_client:
            logger.warning("Odoo client not available, skipping financial data")
            return None
        
        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                logger.info(f"Fetching financial data (attempt {attempt}/{self.MAX_RETRIES})")
                start_date, end_date = self.get_date_range(7)
                start_str = start_date.strftime('%Y-%m-%d')
                end_str = end_date.strftime('%Y-%m-%d')
                
                # Get invoices
                invoices = self.odoo_client.search_read(
                    'account.move',
                    [
                        ('move_type', '=', 'out_invoice'),
                        ('invoice_date', '>=', start_str),
                        ('invoice_date', '<=', end_str)
                    ],
                    ['name', 'partner_id', 'amount_total', 'state', 'invoice_date']
                )
                
                # Calculate revenue
                total_revenue = sum(inv['amount_total'] for inv in invoices if inv['state'] == 'posted')
                pending_revenue = sum(inv['amount_total'] for inv in invoices if inv['state'] == 'draft')
                
                # Get bills (expenses)
                bills = self.odoo_client.search_read(
                    'account.move',
                    [
                        ('move_type', '=', 'in_invoice'),
                        ('invoice_date', '>=', start_str),
                        ('invoice_date', '<=', end_str)
                    ],
                    ['name', 'partner_id', 'amount_total', 'state']
                )
                
                total_expenses = sum(bill['amount_total'] for bill in bills if bill['state'] == 'posted')
                
                financial_data = {
                    'revenue': total_revenue,
                    'pending_revenue': pending_revenue,
                    'expenses': total_expenses,
                    'profit': total_revenue - total_expenses,
                    'invoices_count': len(invoices),
                    'bills_count': len(bills)
                }
                
                logger.info(f"Financial data retrieved successfully: Revenue=${total_revenue:,.2f}")
                return financial_data
                
            except Exception as e:
                logger.warning(f"Financial data fetch attempt {attempt} failed: {e}")
                if attempt < self.MAX_RETRIES:
                    logger.info(f"Retrying in {self.RETRY_DELAY} seconds...")
                    time.sleep(self.RETRY_DELAY)
                else:
                    logger.error(f"Failed to get financial data after {self.MAX_RETRIES} attempts")
                    print(f"⚠️  Error getting financial data: {e}")
        
        return None
    
    def get_completed_tasks(self):
        """Get completed tasks from Done folder with error handling"""
        if not self.done_folder.exists():
            logger.warning(f"Done folder not found: {self.done_folder}")
            return []
        
        try:
            start_date, end_date = self.get_date_range(7)
            tasks = []
            
            for file in self.done_folder.glob('*.md'):
                try:
                    # Check file modification time
                    mtime = datetime.fromtimestamp(file.stat().st_mtime)
                    if start_date <= mtime <= end_date:
                        tasks.append({
                            'name': file.stem,
                            'completed': mtime.strftime('%Y-%m-%d %H:%M')
                        })
                except Exception as e:
                    logger.warning(f"Error processing task file {file}: {e}")
                    continue
            
            logger.info(f"Found {len(tasks)} completed tasks")
            return tasks
            
        except Exception as e:
            logger.error(f"Error getting completed tasks: {e}")
            return []
    
    def get_social_media_metrics(self):
        """Get social media metrics from logs with error handling"""
        metrics = {
            'linkedin': {'posts': 0, 'engagement': 0},
            'twitter': {'posts': 0, 'engagement': 0}
        }
        
        if not self.logs_folder.exists():
            logger.warning(f"Logs folder not found: {self.logs_folder}")
            return metrics
        
        try:
            start_date, end_date = self.get_date_range(7)
            
            # Check LinkedIn logs
            for file in self.logs_folder.glob('*LinkedIn*.md'):
                try:
                    mtime = datetime.fromtimestamp(file.stat().st_mtime)
                    if start_date <= mtime <= end_date:
                        metrics['linkedin']['posts'] += 1
                except Exception as e:
                    logger.warning(f"Error processing LinkedIn log {file}: {e}")
                    continue
            
            # Check Twitter logs
            for file in self.logs_folder.glob('TWITTER_POST_*.md'):
                try:
                    mtime = datetime.fromtimestamp(file.stat().st_mtime)
                    if start_date <= mtime <= end_date:
                        metrics['twitter']['posts'] += 1
                except Exception as e:
                    logger.warning(f"Error processing Twitter log {file}: {e}")
                    continue
            
            logger.info(f"Social media metrics: LinkedIn={metrics['linkedin']['posts']}, Twitter={metrics['twitter']['posts']}")
            return metrics
            
        except Exception as e:
            logger.error(f"Error getting social media metrics: {e}")
            return metrics
    
    def generate_proactive_suggestions(self, financial_data, tasks, social_metrics):
        """Generate proactive suggestions based on data"""
        suggestions = []
        
        # Financial suggestions
        if financial_data:
            if financial_data['profit'] < 0:
                suggestions.append("⚠️  **Negative profit this week** - Review expenses and increase revenue activities")
            
            if financial_data['pending_revenue'] > financial_data['revenue']:
                suggestions.append("💰 **High pending invoices** - Follow up with clients for payments")
            
            if financial_data['revenue'] == 0:
                suggestions.append("📊 **No revenue this week** - Focus on sales and client acquisition")
        
        # Task suggestions
        if len(tasks) < 5:
            suggestions.append("📋 **Low task completion** - Review workflow efficiency")
        
        # Social media suggestions
        if social_metrics['linkedin']['posts'] == 0:
            suggestions.append("📱 **No LinkedIn posts** - Increase social media presence for lead generation")
        
        if social_metrics['twitter']['posts'] == 0:
            suggestions.append("🐦 **No Twitter activity** - Consider scheduling regular tweets")
        
        if not suggestions:
            suggestions.append("✅ **All metrics healthy** - Continue current strategy")
        
        return suggestions
    
    def generate_briefing(self):
        """Generate comprehensive CEO briefing with error recovery"""
        try:
            logger.info("=" * 60)
            logger.info("Starting CEO Briefing generation")
            print("📊 Generating CEO Briefing...")
            print("=" * 60)
            
            # Get data with error handling
            financial_data = self.get_financial_data()
            tasks = self.get_completed_tasks()
            social_metrics = self.get_social_media_metrics()
            suggestions = self.generate_proactive_suggestions(financial_data, tasks, social_metrics)
            
            # Generate briefing
            today = datetime.now()
            start_date, end_date = self.get_date_range(7)
            
            briefing = f"""---
generated: {today.isoformat()}
period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}
type: ceo_briefing
---

# Monday Morning CEO Briefing

**Period:** {start_date.strftime('%B %d')} - {end_date.strftime('%B %d, %Y')}  
**Generated:** {today.strftime('%B %d, %Y at %I:%M %p')}

---

## 📊 Executive Summary

"""
            
            # Financial summary
            if financial_data:
                profit_emoji = "📈" if financial_data['profit'] >= 0 else "📉"
                briefing += f"""
### Financial Performance

| Metric | Amount | Status |
|--------|--------|--------|
| **Revenue** | ${financial_data['revenue']:,.2f} | {"✅" if financial_data['revenue'] > 0 else "⚠️"} |
| **Expenses** | ${financial_data['expenses']:,.2f} | - |
| **Profit/Loss** | ${financial_data['profit']:,.2f} | {profit_emoji} |
| **Pending Revenue** | ${financial_data['pending_revenue']:,.2f} | {"⏳" if financial_data['pending_revenue'] > 0 else "-"} |

**Activity:**
- {financial_data['invoices_count']} invoices created
- {financial_data['bills_count']} bills processed

"""
            else:
                briefing += """
### Financial Performance

⚠️  *Financial data unavailable - Odoo not connected*

"""
            
            # Task completion
            briefing += f"""
---

## ✅ Task Completion

**Completed This Week:** {len(tasks)} tasks

"""
            
            if tasks:
                briefing += "| Task | Completed |\n|------|----------|\n"
                for task in tasks[:10]:  # Show top 10
                    briefing += f"| {task['name']} | {task['completed']} |\n"
                
                if len(tasks) > 10:
                    briefing += f"\n*...and {len(tasks) - 10} more tasks*\n"
            else:
                briefing += "*No tasks completed this week*\n"
            
            # Social media metrics
            briefing += f"""
---

## 📱 Social Media Activity

| Platform | Posts | Engagement |
|----------|-------|------------|
| **LinkedIn** | {social_metrics['linkedin']['posts']} | {"✅" if social_metrics['linkedin']['posts'] > 0 else "⚠️"} |
| **Twitter** | {social_metrics['twitter']['posts']} | {"✅" if social_metrics['twitter']['posts'] > 0 else "⚠️"} |

"""
            
            # Proactive suggestions
            briefing += """
---

## 💡 Proactive Suggestions

"""
            
            for suggestion in suggestions:
                briefing += f"{suggestion}\n\n"
            
            # Key metrics
            briefing += """
---

## 📈 Key Metrics

"""
            
            if financial_data:
                revenue_trend = "↗️ Growing" if financial_data['revenue'] > 0 else "→ Stable"
                briefing += f"""
- **Revenue Trend:** {revenue_trend}
- **Profit Margin:** {(financial_data['profit'] / financial_data['revenue'] * 100) if financial_data['revenue'] > 0 else 0:.1f}%
- **Task Completion Rate:** {len(tasks)} tasks/week
- **Social Media Activity:** {social_metrics['linkedin']['posts'] + social_metrics['twitter']['posts']} posts/week

"""
            
            # Footer
            briefing += """
---

## 🎯 Focus Areas for This Week

1. **Revenue Growth** - Follow up on pending invoices
2. **Task Efficiency** - Maintain high completion rate
3. **Social Media** - Consistent posting schedule
4. **Cost Management** - Review and optimize expenses

---

*Generated by AI Employee CEO Briefing Generator v2.0*  
*Enhanced with Odoo Financial Data & Social Media Metrics*
"""
            
            # Save briefing
            filename = f"Monday_Briefing_{today.strftime('%Y-%m-%d')}.md"
            filepath = self.briefings_folder / filename
            
            try:
                filepath.write_text(briefing, encoding='utf-8')
                logger.info(f"Briefing saved successfully: {filepath}")
                print(f"✅ Briefing generated: {filepath}")
                print("=" * 60)
                return filepath
            except Exception as e:
                logger.error(f"Failed to save briefing: {e}")
                # Try backup location
                backup_path = Path.home() / f"CEO_Briefing_Backup_{today.strftime('%Y%m%d_%H%M%S')}.md"
                try:
                    backup_path.write_text(briefing, encoding='utf-8')
                    logger.info(f"Briefing saved to backup location: {backup_path}")
                    print(f"⚠️  Saved to backup location: {backup_path}")
                    return backup_path
                except Exception as e2:
                    logger.error(f"Failed to save to backup location: {e2}")
                    raise Exception(f"Could not save briefing: {e}")
            
        except Exception as e:
            logger.error(f"Error generating briefing: {e}", exc_info=True)
            print(f"\n❌ Error generating briefing: {e}")
            raise


def main():
    """Main entry point with error recovery"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate CEO Briefing')
    parser.add_argument('vault_path', nargs='?', default='./AI_Employee_Vault',
                       help='Path to Obsidian vault')
    
    args = parser.parse_args()
    
    try:
        logger.info("CEO Briefing Generator started")
        logger.info(f"Vault path: {args.vault_path}")
        
        generator = CEOBriefingGenerator(args.vault_path)
        briefing_file = generator.generate_briefing()
        
        print(f"\n📄 Briefing saved to: {briefing_file}")
        print("\n✅ CEO Briefing generation complete!")
        logger.info("CEO Briefing generation completed successfully")
        
    except KeyboardInterrupt:
        logger.warning("CEO Briefing generation interrupted by user")
        print("\n⚠️  Generation interrupted by user")
        sys.exit(130)
    except Exception as e:
        logger.error(f"CEO Briefing generation failed: {e}", exc_info=True)
        print(f"\n❌ Error: {e}")
        print("\n💡 Troubleshooting:")
        print("1. Check that Odoo is running: curl http://localhost:8069")
        print("2. Verify credentials in .env file")
        print("3. Check logs: .claude/AI_Employee_Vault/Logs/ceo_briefing_*.log")
        print("4. Ensure vault path exists and is writable")
        sys.exit(1)


if __name__ == '__main__':
    main()
