---
name: orchestrator-skill
description: AI Employee orchestrator that monitors Needs_Action folder for tasks, automatically triggers processing, routes tasks by type (invoices to Odoo, emails to handlers, general tasks to Claude), and updates Dashboard. Use when managing task workflow, processing pending actions, or when user mentions task orchestration or workflow automation.
---

# AI Employee Orchestrator

Automatically monitor and process tasks from the Needs_Action folder.

## What It Does

The orchestrator is the central controller that:
1. Monitors `/Needs_Action` folder for new tasks
2. Routes tasks by type:
   - **Invoice requests** → Odoo MCP
   - **Email tasks** → Email handler
   - **General tasks** → Claude API
3. Processes approved actions from `/Approved` folder
4. Updates Dashboard.md with current status
5. Moves completed tasks to `/Done` folder

## How to Use

```bash
python watchers/orchestrator.py ./AI_Employee_Vault
```

## Task Routing

Tasks are routed based on `type:` field:

```markdown
---
type: invoice_request  # → Odoo MCP
type: email           # → Email handler
type: task            # → Claude API
---
```

## Requirements

- Python 3.13+
- Anthropic SDK
- Odoo client
- CCR endpoint at http://127.0.0.1:3456

---

*Orchestrator Skill v1.0*
