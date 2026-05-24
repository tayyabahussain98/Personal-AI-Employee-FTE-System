---
name: filesystem-watcher-skill
description: Monitors Inbox folder for dropped files and creates action files in Needs_Action folder with metadata and suggested actions. Use when monitoring file drops, processing uploaded files, or when user mentions file monitoring or inbox automation.
---

# File System Watcher

Automatically monitor the Inbox folder for new files and create action tasks.

## What It Does

Watches the `/Inbox` folder and when a file is dropped:
1. Detects the new file immediately
2. Copies file to `/Needs_Action` with `FILE_` prefix
3. Creates metadata `.md` file with file details
4. Suggests actions based on file type
5. Removes original from `/Inbox` (cleanup)

## How to Use

### Start the Watcher

```bash
python watchers/filesystem_watcher.py ./AI_Employee_Vault
```

### Drop a File

```bash
cp invoice.pdf AI_Employee_Vault/Inbox/
```

## Requirements

- Python 3.13+
- watchdog library

---

*FileSystem Watcher Skill v1.0*
