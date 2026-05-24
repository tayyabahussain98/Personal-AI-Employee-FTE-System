#!/usr/bin/env python3
"""
Odoo JSON-RPC Client
Handles authentication and API calls to Odoo Community Edition
"""

import json
import requests
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging


class OdooClient:
    """Client for Odoo JSON-RPC API"""

    def __init__(self, url: str, database: str, username: str, password: str):
        """
        Initialize Odoo client.

        Args:
            url: Odoo server URL (e.g., http://localhost:8069)
            database: Database name
            username: Odoo username
            password: Odoo password
        """
        self.url = url.rstrip('/')
        self.database = database
        self.username = username
        self.password = password
        self.uid = None
        self.logger = logging.getLogger('OdooClient')
        self.session = requests.Session()  # Maintain session cookies

    def authenticate(self) -> int:
        """
        Authenticate with Odoo and get user ID.

        Returns:
            User ID

        Raises:
            Exception if authentication fails
        """
        try:
            response = self._call('/web/session/authenticate', {
                'db': self.database,
                'login': self.username,
                'password': self.password
            })

            if 'result' in response and 'uid' in response['result']:
                self.uid = response['result']['uid']
                self.logger.info(f'Authenticated as user {self.username} (UID: {self.uid})')
                return self.uid
            else:
                raise Exception('Authentication failed: Invalid credentials')

        except Exception as e:
            self.logger.error(f'Authentication error: {e}')
            raise

    def _call(self, endpoint: str, params: Dict) -> Dict:
        """
        Make JSON-RPC call to Odoo.

        Args:
            endpoint: API endpoint
            params: Request parameters

        Returns:
            Response data
        """
        url = f'{self.url}{endpoint}'
        headers = {'Content-Type': 'application/json'}

        payload = {
            'jsonrpc': '2.0',
            'method': 'call',
            'params': params,
            'id': 1
        }

        try:
            response = self.session.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f'API call failed: {e}')
            raise

    def execute_kw(self, model: str, method: str, args: List = None, kwargs: Dict = None) -> Any:
        """
        Execute Odoo model method.

        Args:
            model: Odoo model name (e.g., 'account.move')
            method: Method name (e.g., 'search_read')
            args: Positional arguments
            kwargs: Keyword arguments

        Returns:
            Method result
        """
        if not self.uid:
            self.authenticate()

        args = args or []
        kwargs = kwargs or {}

        response = self._call('/web/dataset/call_kw', {
            'model': model,
            'method': method,
            'args': args,
            'kwargs': kwargs
        })

        if 'result' in response:
            return response['result']
        elif 'error' in response:
            error_msg = response['error'].get('data', {}).get('message', 'Unknown error')
            raise Exception(f'Odoo error: {error_msg}')
        else:
            raise Exception('Unexpected response format')

    def search_read(self, model: str, domain: List = None, fields: List = None,
                    limit: int = 10, offset: int = 0) -> List[Dict]:
        """
        Search and read records.

        Args:
            model: Odoo model name
            domain: Search domain (filters)
            fields: Fields to retrieve
            limit: Maximum number of records
            offset: Number of records to skip

        Returns:
            List of records
        """
        domain = domain or []
        fields = fields or []

        return self.execute_kw(
            model,
            'search_read',
            args=[domain],
            kwargs={
                'fields': fields,
                'limit': limit,
                'offset': offset
            }
        )

    def create(self, model: str, values: Dict) -> int:
        """
        Create a new record.

        Args:
            model: Odoo model name
            values: Field values

        Returns:
            ID of created record
        """
        return self.execute_kw(model, 'create', args=[values])

    def write(self, model: str, record_ids: List[int], values: Dict) -> bool:
        """
        Update existing records.

        Args:
            model: Odoo model name
            record_ids: List of record IDs to update
            values: Field values to update

        Returns:
            True if successful
        """
        return self.execute_kw(model, 'write', args=[record_ids, values])

    def unlink(self, model: str, record_ids: List[int]) -> bool:
        """
        Delete records.

        Args:
            model: Odoo model name
            record_ids: List of record IDs to delete

        Returns:
            True if successful
        """
        return self.execute_kw(model, 'unlink', args=[record_ids])

    # High-level business methods

    def get_invoices(self, state: Optional[str] = None, partner_name: Optional[str] = None,
                     limit: int = 10) -> List[Dict]:
        """
        Get customer invoices.

        Args:
            state: Filter by state (draft, posted, paid, cancel)
            partner_name: Filter by customer name
            limit: Maximum number of records

        Returns:
            List of invoices
        """
        domain = [('move_type', '=', 'out_invoice')]

        if state:
            domain.append(('state', '=', state))

        if partner_name:
            domain.append(('partner_id', 'ilike', partner_name))

        fields = ['name', 'partner_id', 'invoice_date', 'amount_total',
                  'amount_residual', 'state', 'payment_state']

        return self.search_read('account.move', domain, fields, limit)

    def create_invoice(self, partner_name: str, invoice_lines: List[Dict]) -> int:
        """
        Create a draft customer invoice.

        Args:
            partner_name: Customer name
            invoice_lines: List of invoice line items
                - product_name: Product/service name
                - quantity: Quantity
                - price_unit: Unit price

        Returns:
            Invoice ID
        """
        # Find partner by name
        partners = self.search_read('res.partner', [('name', '=', partner_name)], ['id'], limit=1)

        if not partners:
            raise Exception(f'Customer not found: {partner_name}')

        partner_id = partners[0]['id']

        # Prepare invoice lines
        lines = []
        for line in invoice_lines:
            lines.append((0, 0, {
                'name': line['product_name'],
                'quantity': line['quantity'],
                'price_unit': line['price_unit']
            }))

        # Create invoice
        invoice_values = {
            'partner_id': partner_id,
            'move_type': 'out_invoice',
            'invoice_date': datetime.now().strftime('%Y-%m-%d'),
            'invoice_line_ids': lines
        }

        invoice_id = self.create('account.move', invoice_values)
        self.logger.info(f'Created draft invoice {invoice_id} for {partner_name}')

        return invoice_id

    def post_invoice(self, invoice_id: int) -> bool:
        """
        Post (validate) a draft invoice.

        Args:
            invoice_id: Invoice ID

        Returns:
            True if successful
        """
        result = self.execute_kw('account.move', 'action_post', args=[[invoice_id]])
        self.logger.info(f'Posted invoice {invoice_id}')
        return True

    def get_customers(self, search_term: Optional[str] = None, limit: int = 10) -> List[Dict]:
        """
        Get list of customers.

        Args:
            search_term: Search by name
            limit: Maximum number of records

        Returns:
            List of customers
        """
        domain = [('customer_rank', '>', 0)]

        if search_term:
            domain.append(('name', 'ilike', search_term))

        fields = ['name', 'email', 'phone', 'city', 'country_id']

        return self.search_read('res.partner', domain, fields, limit)

    def get_payments(self, payment_type: Optional[str] = None, state: Optional[str] = None,
                     limit: int = 10) -> List[Dict]:
        """
        Get list of payments.

        Args:
            payment_type: inbound or outbound
            state: draft, posted, reconciled
            limit: Maximum number of records

        Returns:
            List of payments
        """
        domain = []

        if payment_type:
            domain.append(('payment_type', '=', payment_type))

        if state:
            domain.append(('state', '=', state))

        fields = ['name', 'partner_id', 'amount', 'payment_date', 'state', 'payment_type']

        return self.search_read('account.payment', domain, fields, limit)

    def get_financial_summary(self, period: str = 'this_month') -> Dict:
        """
        Get financial summary for a period.

        Args:
            period: this_month, last_month, this_quarter, this_year

        Returns:
            Financial summary with revenue, expenses, profit
        """
        # Calculate date range based on period
        from datetime import datetime, timedelta
        from dateutil.relativedelta import relativedelta

        today = datetime.now()

        if period == 'this_month':
            start_date = today.replace(day=1)
            end_date = today
        elif period == 'last_month':
            start_date = (today.replace(day=1) - timedelta(days=1)).replace(day=1)
            end_date = today.replace(day=1) - timedelta(days=1)
        elif period == 'this_quarter':
            quarter = (today.month - 1) // 3
            start_date = datetime(today.year, quarter * 3 + 1, 1)
            end_date = today
        elif period == 'this_year':
            start_date = datetime(today.year, 1, 1)
            end_date = today
        else:
            start_date = today.replace(day=1)
            end_date = today

        # Get revenue (posted customer invoices)
        revenue_domain = [
            ('move_type', '=', 'out_invoice'),
            ('state', '=', 'posted'),
            ('invoice_date', '>=', start_date.strftime('%Y-%m-%d')),
            ('invoice_date', '<=', end_date.strftime('%Y-%m-%d'))
        ]
        revenue_invoices = self.search_read('account.move', revenue_domain, ['amount_total'])
        revenue = sum(inv['amount_total'] for inv in revenue_invoices)

        # Get expenses (posted vendor bills)
        expense_domain = [
            ('move_type', '=', 'in_invoice'),
            ('state', '=', 'posted'),
            ('invoice_date', '>=', start_date.strftime('%Y-%m-%d')),
            ('invoice_date', '<=', end_date.strftime('%Y-%m-%d'))
        ]
        expense_invoices = self.search_read('account.move', expense_domain, ['amount_total'])
        expenses = sum(inv['amount_total'] for inv in expense_invoices)

        # Get outstanding receivables
        receivable_domain = [
            ('move_type', '=', 'out_invoice'),
            ('state', '=', 'posted'),
            ('payment_state', 'in', ['not_paid', 'partial'])
        ]
        receivables = self.search_read('account.move', receivable_domain, ['amount_residual'])
        outstanding_receivables = sum(inv['amount_residual'] for inv in receivables)

        # Get outstanding payables
        payable_domain = [
            ('move_type', '=', 'in_invoice'),
            ('state', '=', 'posted'),
            ('payment_state', 'in', ['not_paid', 'partial'])
        ]
        payables = self.search_read('account.move', payable_domain, ['amount_residual'])
        outstanding_payables = sum(inv['amount_residual'] for inv in payables)

        return {
            'period': period,
            'start_date': start_date.strftime('%Y-%m-%d'),
            'end_date': end_date.strftime('%Y-%m-%d'),
            'revenue': revenue,
            'expenses': expenses,
            'profit': revenue - expenses,
            'outstanding_receivables': outstanding_receivables,
            'outstanding_payables': outstanding_payables
        }
