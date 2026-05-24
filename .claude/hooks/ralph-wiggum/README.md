# Ralph Wiggum Plugin - AI Employee Edition

Implementation of the Ralph Wiggum technique for autonomous task completion in Claude Code.

## What is Ralph Wiggum?

Ralph Wiggum is a **Stop Hook** that creates a self-referential feedback loop, allowing Claude to work autonomously until tasks are complete.

### The Problem It Solves

**Without Ralph:**
```
User: "Process all 10 invoices"
Claude: Processes 3 invoices → Exits
User: "Continue processing" (Manual)
Claude: Processes 3 more → Exits
User: "Continue processing" (Manual again!)
...
```

**With Ralph:**
```
User: "Process all 10 invoices"
Claude: Processes 3 → Tries to exit
Ralph Hook: "Not done! Keep working!" → Blocks exit
Claude: Processes 3 more → Tries to exit
Ralph Hook: "Not done! Keep working!" → Blocks exit
Claude: Processes 4 more → All done! → Exits
```

## How It Works

1. **You start a Ralph loop** with a task
2. **Claude works** on the task
3. **Claude tries to exit**
4. **Stop hook intercepts** the exit
5. **Hook checks**: Is task complete?
   - ❌ No → Feed prompt back, continue working
   - ✅ Yes → Allow exit
6. **Loop repeats** until completion

## Quick Start

### Start a Ralph Loop

```bash
/ralph-loop "Process all files in Needs_Action folder. Move each to Done when complete. Output <promise>TASK_COMPLETE</promise> when all files processed." --completion-promise "TASK_COMPLETE" --max-iterations 20
```

### Cancel a Ralph Loop

```bash
/cancel-ralph
```

## Commands

### `/ralph-loop`

Start an autonomous task loop.

**Syntax:**
```bash
/ralph-loop "<task_description>" --completion-promise "<completion_text>" --max-iterations <number>
```

**Parameters:**
- `task_description` - Clear description of what to accomplish
- `--completion-promise` - Text that signals completion (e.g., "TASK_COMPLETE")
- `--max-iterations` - Maximum iterations before stopping (safety limit)

**Example:**
```bash
/ralph-loop "Create invoices for all clients in spreadsheet. Output <promise>DONE</promise> when complete." --completion-promise "DONE" --max-iterations 30
```

### `/cancel-ralph`

Stop the current Ralph loop immediately.

## Completion Strategies

### Strategy 1: Promise-Based (Simple)

Claude outputs a special tag when done:

```markdown
<promise>TASK_COMPLETE</promise>
```

Hook detects this and allows exit.

**Example:**
```bash
/ralph-loop "Process all emails. Output <promise>COMPLETE</promise> when done." --completion-promise "COMPLETE"
```

### Strategy 2: File Movement (Advanced)

Hook checks if task files moved to `/Done` folder:

```python
# Hook checks:
if files_in_needs_action == 0:
    return "ALLOW_EXIT"  # All files processed
else:
    return "CONTINUE"    # Keep working
```

**Example:**
```bash
/ralph-loop "Process all files in Needs_Action. Move to Done when complete." --check-folder "Needs_Action"
```

## Best Practices

### 1. Clear Completion Criteria

❌ **Bad:**
```bash
/ralph-loop "Process some invoices"
```

✅ **Good:**
```bash
/ralph-loop "Process ALL invoices in Needs_Action folder. For each invoice: 1) Create in Odoo, 2) Move to Done, 3) Log action. Output <promise>ALL_INVOICES_DONE</promise> when Needs_Action is empty."
```

### 2. Set Max Iterations

Always set a safety limit:

```bash
/ralph-loop "Complex task..." --max-iterations 50
```

### 3. Include Self-Correction

```bash
/ralph-loop "Process files. If error occurs: 1) Log error, 2) Skip file, 3) Continue with next. Output <promise>DONE</promise> when all processed or max errors reached."
```

### 4. Incremental Goals

```bash
/ralph-loop "Phase 1: Process invoices. Phase 2: Send emails. Phase 3: Update dashboard. Output <promise>COMPLETE</promise> after each phase."
```

## Use Cases for AI Employee

### Use Case 1: Batch Invoice Processing

```bash
/ralph-loop "Process all invoice requests in Needs_Action:
1. Read each invoice_request.md file
2. Create invoice in Odoo using odoo-mcp skill
3. Move file to Done with status: completed
4. Update Dashboard.md
5. Output <promise>ALL_INVOICES_PROCESSED</promise> when Needs_Action is empty" --completion-promise "ALL_INVOICES_PROCESSED" --max-iterations 30
```

### Use Case 2: Email Processing

```bash
/ralph-loop "Process all emails in Needs_Action:
1. Read each EMAIL_*.md file
2. Draft appropriate reply
3. Create approval request in Pending_Approval
4. Move to Done
5. Output <promise>ALL_EMAILS_PROCESSED</promise> when done" --completion-promise "ALL_EMAILS_PROCESSED" --max-iterations 20
```

### Use Case 3: Multi-Step Workflow

```bash
/ralph-loop "Complete client onboarding workflow:
1. Create customer in Odoo
2. Generate welcome email
3. Create first invoice
4. Schedule follow-up task
5. Update Dashboard
6. Output <promise>ONBOARDING_COMPLETE</promise> when all steps done" --completion-promise "ONBOARDING_COMPLETE" --max-iterations 15
```

## Configuration

### State File Location

Ralph loop state is stored in:
```
.claude/hooks/ralph-wiggum/state/ralph-state.json
```

### State File Format

```json
{
  "active": true,
  "prompt": "Your task description",
  "completion_promise": "TASK_COMPLETE",
  "max_iterations": 20,
  "current_iteration": 5,
  "started_at": "2026-05-01T10:30:00Z",
  "last_output": "Processed 5 files..."
}
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Loop doesn't start | Check hook is installed in `.claude/hooks/` |
| Loop runs forever | Set `--max-iterations` lower |
| Exits too early | Check completion promise matches exactly |
| Hook not triggering | Verify stop-hook script has execute permissions |

## Safety Features

1. **Max Iterations** - Prevents infinite loops
2. **State Persistence** - Survives crashes/restarts
3. **Manual Cancel** - `/cancel-ralph` command
4. **Iteration Logging** - Track progress in logs

## Philosophy

Ralph embodies:

1. **Iteration > Perfection** - Let the loop refine the work
2. **Failures Are Data** - Use errors to improve
3. **Persistence Wins** - Keep trying until success
4. **Autonomous Operation** - Set and forget

## When to Use Ralph

✅ **Good for:**
- Batch processing tasks
- Multi-step workflows
- Tasks with clear completion criteria
- Repetitive operations

❌ **Not good for:**
- Tasks requiring human judgment
- One-shot operations
- Unclear success criteria
- Real-time interactions

## Real-World Results

From original Ralph technique:
- ✅ Generated 6 repositories overnight
- ✅ $50k contract for $297 in API costs
- ✅ Created entire programming language over 3 months

## Learn More

- Original technique: https://ghuntley.com/ralph/
- Claude Code plugin: https://github.com/anthropics/claude-code/tree/main/plugins/ralph-wiggum

---

*Ralph Wiggum Plugin v1.0 - Gold Tier Feature*
*"I'm helping! I'm helping!"*
