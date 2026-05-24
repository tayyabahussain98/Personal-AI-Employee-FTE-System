# Model Context Protocol (MCP) Reference

## Overview

The Model Context Protocol (MCP) is a standard for connecting AI assistants to external tools and data sources. This guide covers MCP implementation for the Odoo integration.

## MCP Server Architecture

```
┌─────────────────┐
│  Claude Code    │
│  (AI Assistant) │
└────────┬────────┘
         │ MCP Protocol
         │ (stdio/JSON-RPC)
         ▼
┌─────────────────┐
│   MCP Server    │
│  (odoo_mcp)     │
└────────┬────────┘
         │ JSON-RPC API
         ▼
┌─────────────────┐
│   Odoo ERP      │
│  (localhost)    │
└─────────────────┘
```

## Communication Protocol

### Request Format

```json
{
  "tool": "odoo_get_invoices",
  "params": {
    "state": "posted",
    "limit": 10
  }
}
```

### Response Format

```json
{
  "success": true,
  "invoices": [...],
  "count": 10
}
```

### Error Response

```json
{
  "success": false,
  "error": "Connection refused: Odoo not running"
}
```

## Tool Definition

Each MCP tool must define:

1. **Name** - Unique identifier
2. **Description** - What the tool does
3. **Parameters** - Input schema
4. **Returns** - Output schema

Example:

```python
{
    "name": "odoo_get_invoices",
    "description": "Get list of customer invoices with filtering",
    "parameters": {
        "state": {
            "type": "string",
            "enum": ["draft", "posted", "paid", "cancel"],
            "optional": true
        },
        "limit": {
            "type": "integer",
            "default": 10,
            "optional": true
        }
    },
    "returns": {
        "success": "boolean",
        "invoices": "array",
        "count": "integer"
    }
}
```

## Server Implementation

### Stdio Mode

MCP servers communicate via stdin/stdout:

```python
def run(self):
    for line in sys.stdin:
        request = json.loads(line)
        result = self.handle_request(request)
        print(json.dumps(result), flush=True)
```

### Request Handler

```python
def handle_request(self, request: Dict) -> Dict:
    tool_name = request.get('tool')
    params = request.get('params', {})
    
    if tool_name not in self.tools:
        return {'success': False, 'error': 'Unknown tool'}
    
    return self.tools[tool_name](params)
```

## Claude Code Configuration

Add to Claude Code MCP settings:

```json
{
  "mcpServers": {
    "odoo": {
      "command": "python",
      "args": ["/path/to/odoo_mcp_server.py"],
      "env": {
        "ODOO_URL": "http://localhost:8069",
        "ODOO_DB": "ai_employee_db",
        "ODOO_USERNAME": "admin",
        "ODOO_PASSWORD": "admin"
      }
    }
  }
}
```

## Tool Usage in Claude

Claude can invoke tools naturally:

```
User: "Show me unpaid invoices"

Claude: I'll check Odoo for unpaid invoices.
[Calls: odoo_get_invoices(state="posted", payment_state="not_paid")]

Result: Found 3 unpaid invoices:
- INV/2026/0001: Client ABC - $1,500.00
- INV/2026/0002: Client XYZ - $2,300.00
- INV/2026/0003: Client DEF - $890.00
```

## Security Best Practices

1. **Validate all inputs** - Check parameters before processing
2. **Sanitize outputs** - Remove sensitive data from responses
3. **Rate limiting** - Prevent abuse
4. **Audit logging** - Log all tool invocations
5. **Error handling** - Never expose internal errors to Claude

## Error Handling

```python
try:
    result = self.odoo.get_invoices(state, partner_name, limit)
    return {'success': True, 'invoices': result}
except ConnectionError as e:
    return {'success': False, 'error': 'Odoo not accessible'}
except AuthenticationError as e:
    return {'success': False, 'error': 'Invalid credentials'}
except Exception as e:
    self.logger.error(f'Unexpected error: {e}')
    return {'success': False, 'error': 'Internal server error'}
```

## Logging

All operations should be logged:

```python
self.logger.info(f'Tool invoked: {tool_name}')
self.logger.info(f'Parameters: {params}')
self.logger.info(f'Result: {result["success"]}')
```

## Testing

### Manual Testing

```bash
# Send request via stdin
echo '{"tool":"odoo_get_invoices","params":{"limit":5}}' | python odoo_mcp_server.py
```

### Automated Testing

```python
def test_get_invoices():
    server = OdooMCPServer()
    request = {
        'tool': 'odoo_get_invoices',
        'params': {'limit': 5}
    }
    result = server.handle_request(request)
    assert result['success'] == True
    assert 'invoices' in result
```

## Performance Considerations

1. **Connection pooling** - Reuse Odoo connections
2. **Caching** - Cache frequently accessed data
3. **Batch operations** - Group multiple operations
4. **Async operations** - For long-running tasks
5. **Timeout handling** - Set reasonable timeouts

## Resources

- MCP Specification: https://modelcontextprotocol.io/
- Claude Code MCP Guide: https://docs.anthropic.com/claude/docs/mcp
- Example MCP Servers: https://github.com/anthropics/mcp-servers

---

*MCP Protocol Reference for AI Employee Project*
