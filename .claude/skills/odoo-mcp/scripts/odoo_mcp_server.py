#!/usr/bin/env python3
"""
Odoo MCP Server
Model Context Protocol server for Odoo ERP integration
"""

import os
import sys
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from odoo_client import OdooClient


class OdooMCPServer:
    """MCP Server for Odoo integration"""

    def __init__(self):
        """Initialize MCP server"""
        # Load environment variables
        load_dotenv()

        # Setup logging
        self._setup_logging()

        # Initialize Odoo client
        self.odoo = OdooClient(
            url=os.getenv('ODOO_URL', 'http://localhost:8069'),
            database=os.getenv('ODOO_DB', 'ai_employee_db'),
            username=os.getenv('ODOO_USERNAME', 'admin'),
            password=os.getenv('ODOO_PASSWORD', 'admin')
        )

        # Authenticate
        try:
            self.odoo.authenticate()
            self.logger.info('Odoo MCP Server initialized successfully')
        except Exception as e:
            self.logger.error(f'Failed to authenticate with Odoo: {e}')
            raise

        # Define available tools
        self.tools = {
            'odoo_get_invoices': self.get_invoices,
            'odoo_create_invoice': self.create_invoice,
            'odoo_get_customers': self.get_customers,
            'odoo_get_payments': self.get_payments,
            'odoo_get_financial_summary': self.get_financial_summary,
            'odoo_post_invoice': self.post_invoice
        }

    def _setup_logging(self):
        """Configure logging"""
        log_dir = Path(__file__).parent.parent.parent.parent / 'AI_Employee_Vault' / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / f'odoo_mcp_{datetime.now().strftime("%Y-%m-%d")}.log'

        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('OdooMCP')

    def get_invoices(self, params: Dict) -> Dict:
        """
        Get list of customer invoices.

        Args:
            params: {
                state: Optional[str] - Filter by state (draft, posted, paid, cancel)
                partner_name: Optional[str] - Filter by customer name
                limit: Optional[int] - Number of records (default: 10)
            }

        Returns:
            List of invoices
        """
        try:
            state = params.get('state')
            partner_name = params.get('partner_name')
            limit = params.get('limit', 10)

            invoices = self.odoo.get_invoices(state, partner_name, limit)

            self.logger.info(f'Retrieved {len(invoices)} invoices')

            return {
                'success': True,
                'invoices': invoices,
                'count': len(invoices)
            }

        except Exception as e:
            self.logger.error(f'Error getting invoices: {e}')
            return {
                'success': False,
                'error': str(e)
            }

    def create_invoice(self, params: Dict) -> Dict:
        """
        Create a draft customer invoice.

        Args:
            params: {
                partner_name: str - Customer name
                invoice_lines: List[Dict] - Invoice line items
                    - product_name: str
                    - quantity: float
                    - price_unit: float
            }

        Returns:
            Invoice ID and details
        """
        try:
            partner_name = params.get('partner_name')
            invoice_lines = params.get('invoice_lines', [])

            if not partner_name:
                raise ValueError('partner_name is required')

            if not invoice_lines:
                raise ValueError('invoice_lines is required')

            invoice_id = self.odoo.create_invoice(partner_name, invoice_lines)

            # Calculate total
            total = sum(line['quantity'] * line['price_unit'] for line in invoice_lines)

            self.logger.info(f'Created draft invoice {invoice_id} for {partner_name} (${total:.2f})')

            # Create approval request if amount exceeds threshold
            if total > 500.00:
                self._create_approval_request(invoice_id, partner_name, total)

            return {
                'success': True,
                'invoice_id': invoice_id,
                'partner_name': partner_name,
                'total': total,
                'status': 'draft',
                'requires_approval': total > 500.00
            }

        except Exception as e:
            self.logger.error(f'Error creating invoice: {e}')
            return {
                'success': False,
                'error': str(e)
            }

    def get_customers(self, params: Dict) -> Dict:
        """
        Get list of customers.

        Args:
            params: {
                search_term: Optional[str] - Search by name
                limit: Optional[int] - Number of records (default: 10)
            }

        Returns:
            List of customers
        """
        try:
            search_term = params.get('search_term')
            limit = params.get('limit', 10)

            customers = self.odoo.get_customers(search_term, limit)

            self.logger.info(f'Retrieved {len(customers)} customers')

            return {
                'success': True,
                'customers': customers,
                'count': len(customers)
            }

        except Exception as e:
            self.logger.error(f'Error getting customers: {e}')
            return {
                'success': False,
                'error': str(e)
            }

    def get_payments(self, params: Dict) -> Dict:
        """
        Get list of payments.

        Args:
            params: {
                payment_type: Optional[str] - inbound or outbound
                state: Optional[str] - draft, posted, reconciled
                limit: Optional[int] - Number of records (default: 10)
            }

        Returns:
            List of payments
        """
        try:
            payment_type = params.get('payment_type')
            state = params.get('state')
            limit = params.get('limit', 10)

            payments = self.odoo.get_payments(payment_type, state, limit)

            self.logger.info(f'Retrieved {len(payments)} payments')

            return {
                'success': True,
                'payments': payments,
                'count': len(payments)
            }

        except Exception as e:
            self.logger.error(f'Error getting payments: {e}')
            return {
                'success': False,
                'error': str(e)
            }

    def get_financial_summary(self, params: Dict) -> Dict:
        """
        Get financial summary for a period.

        Args:
            params: {
                period: Optional[str] - this_month, last_month, this_quarter, this_year
            }

        Returns:
            Financial summary
        """
        try:
            period = params.get('period', 'this_month')

            summary = self.odoo.get_financial_summary(period)

            self.logger.info(f'Retrieved financial summary for {period}')

            return {
                'success': True,
                **summary
            }

        except Exception as e:
            self.logger.error(f'Error getting financial summary: {e}')
            return {
                'success': False,
                'error': str(e)
            }

    def post_invoice(self, params: Dict) -> Dict:
        """
        Post (validate) a draft invoice.

        Args:
            params: {
                invoice_id: int - Invoice ID
            }

        Returns:
            Success status
        """
        try:
            invoice_id = params.get('invoice_id')

            if not invoice_id:
                raise ValueError('invoice_id is required')

            # This is a sensitive action - should be approved first
            self.odoo.post_invoice(invoice_id)

            self.logger.info(f'Posted invoice {invoice_id}')

            return {
                'success': True,
                'invoice_id': invoice_id,
                'status': 'posted'
            }

        except Exception as e:
            self.logger.error(f'Error posting invoice: {e}')
            return {
                'success': False,
                'error': str(e)
            }

    def _create_approval_request(self, invoice_id: int, partner_name: str, amount: float):
        """
        Create approval request file for high-value invoices.

        Args:
            invoice_id: Invoice ID
            partner_name: Customer name
            amount: Invoice amount
        """
        try:
            vault_path = Path(__file__).parent.parent.parent.parent / 'AI_Employee_Vault'
            approval_dir = vault_path / 'Pending_Approval'
            approval_dir.mkdir(parents=True, exist_ok=True)

            filename = f'ODOO_POST_INVOICE_{invoice_id}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'
            filepath = approval_dir / filename

            content = f"""---
type: approval_request
action: odoo_post_invoice
invoice_id: {invoice_id}
customer: {partner_name}
amount: ${amount:.2f}
created: {datetime.now().isoformat()}
status: pending
---

## Invoice Approval Required

A draft invoice has been created and requires your approval before posting.

### Invoice Details
- **Invoice ID:** {invoice_id}
- **Customer:** {partner_name}
- **Amount:** ${amount:,.2f}
- **Status:** Draft (not yet posted)

### What Happens When Approved
- Invoice will be posted (validated) in Odoo
- Invoice number will be assigned
- Customer will be able to see the invoice
- Invoice will appear in financial reports

### To Approve
Move this file to `/Approved` folder.

### To Reject
Move this file to `/Rejected` folder.

---
*Created by Odoo MCP Server*
"""

            filepath.write_text(content)
            self.logger.info(f'Created approval request: {filename}')

        except Exception as e:
            self.logger.error(f'Error creating approval request: {e}')

    def handle_request(self, request: Dict) -> Dict:
        """
        Handle MCP tool request.

        Args:
            request: MCP request with tool name and parameters

        Returns:
            Tool result
        """
        tool_name = request.get('tool')
        params = request.get('params', {})

        if tool_name not in self.tools:
            return {
                'success': False,
                'error': f'Unknown tool: {tool_name}'
            }

        return self.tools[tool_name](params)

    def run(self):
        """Run MCP server (stdio mode)"""
        self.logger.info('Odoo MCP Server started (stdio mode)')

        try:
            for line in sys.stdin:
                try:
                    request = json.loads(line.strip())
                    result = self.handle_request(request)
                    print(json.dumps(result), flush=True)
                except json.JSONDecodeError as e:
                    error_result = {
                        'success': False,
                        'error': f'Invalid JSON: {e}'
                    }
                    print(json.dumps(error_result), flush=True)
                except Exception as e:
                    error_result = {
                        'success': False,
                        'error': str(e)
                    }
                    print(json.dumps(error_result), flush=True)

        except KeyboardInterrupt:
            self.logger.info('Odoo MCP Server stopped')


def main():
    """Main entry point"""
    try:
        server = OdooMCPServer()
        server.run()
    except Exception as e:
        logging.error(f'Failed to start Odoo MCP Server: {e}')
        sys.exit(1)


if __name__ == '__main__':
    main()
