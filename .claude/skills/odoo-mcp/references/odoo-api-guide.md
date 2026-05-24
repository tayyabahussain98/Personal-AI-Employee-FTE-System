# Odoo API Guide

## Overview

Odoo provides a JSON-RPC API for external integrations. This guide covers the essential API patterns used in the AI Employee project.

## Authentication

### Method: `/web/session/authenticate`

```python
response = requests.post(
    'http://localhost:8069/web/session/authenticate',
    json={
        'jsonrpc': '2.0',
        'method': 'call',
        'params': {
            'db': 'database_name',
            'login': 'username',
            'password': 'password'
        }
    }
)

uid = response.json()['result']['uid']
```

## Model Operations

### Search and Read

```python
# Search for records matching domain
records = client.execute_kw(
    'account.move',  # model
    'search_read',   # method
    args=[[('state', '=', 'posted')]],  # domain (filters)
    kwargs={
        'fields': ['name', 'partner_id', 'amount_total'],
        'limit': 10
    }
)
```

### Create

```python
# Create new record
record_id = client.execute_kw(
    'account.move',
    'create',
    args=[{
        'partner_id': 123,
        'move_type': 'out_invoice',
        'invoice_line_ids': [(0, 0, {
            'name': 'Product',
            'quantity': 1,
            'price_unit': 100.00
        })]
    }]
)
```

### Update

```python
# Update existing records
client.execute_kw(
    'account.move',
    'write',
    args=[[record_id], {'state': 'posted'}]
)
```

### Delete

```python
# Delete records
client.execute_kw(
    'account.move',
    'unlink',
    args=[[record_id]]
)
```

## Key Models

### account.move (Invoices)

**Fields:**
- `name`: Invoice number
- `partner_id`: Customer (res.partner)
- `move_type`: 'out_invoice' (customer), 'in_invoice' (vendor)
- `invoice_date`: Invoice date
- `amount_total`: Total amount
- `amount_residual`: Remaining amount to pay
- `state`: draft, posted, cancel
- `payment_state`: not_paid, partial, paid
- `invoice_line_ids`: Invoice lines

**Methods:**
- `action_post`: Post (validate) draft invoice

### res.partner (Customers/Vendors)

**Fields:**
- `name`: Partner name
- `email`: Email address
- `phone`: Phone number
- `customer_rank`: > 0 if customer
- `supplier_rank`: > 0 if supplier

### account.payment (Payments)

**Fields:**
- `name`: Payment reference
- `partner_id`: Customer/vendor
- `amount`: Payment amount
- `payment_date`: Payment date
- `payment_type`: inbound, outbound
- `state`: draft, posted, reconciled

## Domain Filters

Domains use Polish notation:

```python
# Simple equality
[('state', '=', 'posted')]

# Multiple conditions (AND)
[('state', '=', 'posted'), ('amount_total', '>', 1000)]

# OR conditions
['|', ('state', '=', 'draft'), ('state', '=', 'posted')]

# NOT condition
['!', ('state', '=', 'cancel')]

# LIKE (case-insensitive)
[('name', 'ilike', 'invoice')]

# IN
[('state', 'in', ['draft', 'posted'])]

# Date comparisons
[('invoice_date', '>=', '2026-01-01')]
```

## Common Patterns

### Get Posted Invoices for a Customer

```python
invoices = client.search_read(
    'account.move',
    [
        ('move_type', '=', 'out_invoice'),
        ('state', '=', 'posted'),
        ('partner_id', '=', customer_id)
    ],
    ['name', 'invoice_date', 'amount_total']
)
```

### Calculate Revenue for Period

```python
invoices = client.search_read(
    'account.move',
    [
        ('move_type', '=', 'out_invoice'),
        ('state', '=', 'posted'),
        ('invoice_date', '>=', '2026-01-01'),
        ('invoice_date', '<=', '2026-01-31')
    ],
    ['amount_total']
)

revenue = sum(inv['amount_total'] for inv in invoices)
```

### Get Outstanding Receivables

```python
receivables = client.search_read(
    'account.move',
    [
        ('move_type', '=', 'out_invoice'),
        ('state', '=', 'posted'),
        ('payment_state', 'in', ['not_paid', 'partial'])
    ],
    ['partner_id', 'amount_residual']
)
```

## Error Handling

```python
try:
    result = client.execute_kw(model, method, args, kwargs)
except Exception as e:
    if 'AccessError' in str(e):
        # User doesn't have permission
        pass
    elif 'ValidationError' in str(e):
        # Data validation failed
        pass
    elif 'UserError' in str(e):
        # Business logic error
        pass
```

## Best Practices

1. **Always authenticate first** - Store UID for subsequent calls
2. **Use search_read when possible** - More efficient than search + read
3. **Limit results** - Always specify a limit to avoid large datasets
4. **Handle errors gracefully** - Odoo returns detailed error messages
5. **Use transactions** - Group related operations
6. **Cache partner lookups** - Avoid repeated searches for same customer
7. **Validate before create** - Check required fields and constraints

## Security Considerations

1. **Never expose credentials** - Use environment variables
2. **Use read-only user for queries** - Create separate user with limited permissions
3. **Validate all inputs** - Sanitize data before sending to Odoo
4. **Log all operations** - Audit trail for financial operations
5. **Require approval for sensitive actions** - Post invoices, create payments

## Resources

- Official API Documentation: https://www.odoo.com/documentation/19.0/developer/reference/external_api.html
- Odoo ORM Documentation: https://www.odoo.com/documentation/19.0/developer/reference/backend/orm.html
- Community Forum: https://www.odoo.com/forum

---

*Odoo API Guide for AI Employee Project*
