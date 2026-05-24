# Ralph Wiggum - Quick Start Guide

Get started with autonomous task completion in 5 minutes!

## 🚀 Quick Start

### Step 1: Navigate to Commands Folder

```powershell
cd .claude/hooks/ralph-wiggum/commands
```

### Step 2: Start Your First Ralph Loop

```powershell
.\ralph-loop.ps1 -Prompt "Process all files in Needs_Action folder. Move each to Done when complete. Output <promise>ALL_DONE</promise> when Needs_Action is empty." -CompletionPromise "ALL_DONE" -MaxIterations 20
```

### Step 3: Watch It Work!

Claude will now:
1. ✅ Process files from Needs_Action
2. ✅ Move completed files to Done
3. ✅ Try to exit
4. ✅ Ralph hook blocks exit
5. ✅ Continue until all files processed
6. ✅ Exit when complete

### Step 4: Check Status (Optional)

```powershell
.\ralph-status.ps1
```

### Step 5: Cancel If Needed

```powershell
.\cancel-ralph.ps1
```

---

## 📝 Example Tasks

### Example 1: Process All Invoices

```powershell
.\ralph-loop.ps1 `
  -Prompt "Process all invoice requests in Needs_Action:
1. Read each invoice_request.md file
2. Extract client, amount, service details
3. Create invoice in Odoo using odoo-mcp skill
4. Move file to Done with status: completed
5. Update Dashboard.md
6. Output <promise>INVOICES_COMPLETE</promise> when Needs_Action is empty" `
  -CompletionPromise "INVOICES_COMPLETE" `
  -MaxIterations 30
```

### Example 2: Process All Emails

```powershell
.\ralph-loop.ps1 `
  -Prompt "Process all emails in Needs_Action:
1. Read each EMAIL_*.md file
2. Analyze content and determine action needed
3. Draft appropriate reply
4. Create approval request in Pending_Approval if needed
5. Move to Done
6. Output <promise>EMAILS_DONE</promise> when complete" `
  -CompletionPromise "EMAILS_DONE" `
  -MaxIterations 25
```

### Example 3: Multi-Step Workflow

```powershell
.\ralph-loop.ps1 `
  -Prompt "Complete client onboarding:
Phase 1: Create customer in Odoo
Phase 2: Generate welcome email draft
Phase 3: Create first invoice
Phase 4: Schedule follow-up task
Phase 5: Update Dashboard
Output <promise>ONBOARDING_COMPLETE</promise> when all phases done" `
  -CompletionPromise "ONBOARDING_COMPLETE" `
  -MaxIterations 15
```

---

## 🎯 How to Write Good Prompts

### ✅ Good Prompt Structure

```
Task: [Clear description]

Steps:
1. [Specific action]
2. [Specific action]
3. [Specific action]

Completion:
- Output <promise>YOUR_PROMISE</promise> when [clear criteria]
```

### ❌ Bad Prompts

```powershell
# Too vague
.\ralph-loop.ps1 -Prompt "Do some work" -CompletionPromise "DONE"

# No completion criteria
.\ralph-loop.ps1 -Prompt "Process files" -CompletionPromise "MAYBE_DONE"

# No max iterations (dangerous!)
.\ralph-loop.ps1 -Prompt "Fix all bugs" -MaxIterations 999
```

### ✅ Good Prompts

```powershell
# Clear, specific, with completion criteria
.\ralph-loop.ps1 `
  -Prompt "Process all .pdf files in Inbox:
1. Move to Needs_Action
2. Create metadata .md file
3. Suggest actions based on content
4. Output <promise>PDF_PROCESSING_COMPLETE</promise> when Inbox is empty" `
  -CompletionPromise "PDF_PROCESSING_COMPLETE" `
  -MaxIterations 20
```

---

## 📊 Monitoring Progress

### Check Current Status

```powershell
.\ralph-status.ps1
```

**Output:**
```
📊 Ralph Loop Status
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🟢 Status: ACTIVE

📋 Task:
   Process all files in Needs_Action...

🎯 Completion Promise:
   ALL_DONE

🔢 Iterations:
   Current: 5
   Maximum: 20
   Progress: 25.0%

⏰ Timing:
   Started: 2026-05-01T10:30:00Z
   Last Check: 2026-05-01T10:35:00Z
```

### View Logs

```powershell
# View today's log
Get-Content "AI_Employee_Vault/Logs/ralph_loop_$(Get-Date -Format 'yyyy-MM-dd').log" -Tail 20
```

---

## 🛑 Stopping Ralph Loop

### Cancel Current Loop

```powershell
.\cancel-ralph.ps1
```

**Output:**
```
🛑 Ralph Loop Cancelled!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 Loop Statistics:
   Started: 2026-05-01T10:30:00Z
   Iterations: 5 / 20
   Cancelled: 2026-05-01T10:35:00Z
```

---

## 🔧 Troubleshooting

### Issue: Loop Doesn't Start

**Solution:**
```powershell
# Check if another loop is active
.\ralph-status.ps1

# Cancel existing loop
.\cancel-ralph.ps1

# Try again
.\ralph-loop.ps1 -Prompt "Your task" -CompletionPromise "DONE" -MaxIterations 20
```

### Issue: Loop Runs Forever

**Solution:**
- Set lower `MaxIterations`
- Check completion promise matches exactly
- Verify task is achievable

### Issue: Exits Too Early

**Solution:**
- Check completion promise spelling
- Verify Needs_Action folder path
- Review task completion criteria

---

## 💡 Pro Tips

### Tip 1: Start Small

Test with 1-2 files first:
```powershell
.\ralph-loop.ps1 -Prompt "Process 2 test files" -MaxIterations 5
```

### Tip 2: Use Descriptive Promises

```powershell
# ✅ Good
-CompletionPromise "ALL_INVOICES_PROCESSED"

# ❌ Bad
-CompletionPromise "DONE"
```

### Tip 3: Set Reasonable Limits

```powershell
# For 10 files
-MaxIterations 20  # 2x buffer

# For 50 files
-MaxIterations 100  # 2x buffer
```

### Tip 4: Include Error Handling

```powershell
-Prompt "Process files. If error: log it, skip file, continue. Output <promise>DONE</promise> when all processed or 5 errors reached."
```

---

## 📚 Next Steps

1. ✅ Try the examples above
2. ✅ Read [README.md](README.md) for detailed documentation
3. ✅ Check [../../../docs/](../../../docs/) for more examples
4. ✅ Integrate with your AI Employee workflows

---

## 🎉 Success Indicators

You'll know Ralph is working when:

✅ Claude processes multiple files without stopping  
✅ Tasks complete without manual intervention  
✅ Dashboard updates automatically  
✅ Logs show continuous progress  
✅ Needs_Action folder empties automatically

---

**Ready to go autonomous? Start your first Ralph loop now!** 🚀

```powershell
cd .claude/hooks/ralph-wiggum/commands
.\ralph-loop.ps1 -Prompt "Your task here" -CompletionPromise "DONE" -MaxIterations 20
```
