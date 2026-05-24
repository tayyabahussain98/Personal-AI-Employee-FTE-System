#!/bin/bash
# Ralph Wiggum Stop Hook - Bash Version for Linux/WSL
# This hook intercepts Claude's exit and checks if task is complete

SESSION_ID="${1:-}"
EXIT_CODE="${2:-0}"

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STATE_DIR="$SCRIPT_DIR/../state"
STATE_FILE="$STATE_DIR/ralph-state.json"
LOG_DIR="$SCRIPT_DIR/../../../AI_Employee_Vault/Logs"
LOG_FILE="$LOG_DIR/ralph_loop_$(date +%Y-%m-%d).log"

# Ensure directories exist
mkdir -p "$STATE_DIR"
mkdir -p "$LOG_DIR"

# Logging function
log_message() {
    local message="$1"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo "$timestamp - RalphHook - $message" | tee -a "$LOG_FILE"
}

# Check if Ralph loop is active
if [ ! -f "$STATE_FILE" ]; then
    log_message "No active Ralph loop - allowing exit"
    exit 0  # Allow exit
fi

# Read state
if ! state=$(cat "$STATE_FILE" 2>/dev/null); then
    log_message "Error reading state file - allowing exit"
    exit 0
fi

# Parse JSON (simple parsing for active flag)
active=$(echo "$state" | grep -o '"active"[[:space:]]*:[[:space:]]*true' || echo "")
if [ -z "$active" ]; then
    log_message "Ralph loop not active - allowing exit"
    exit 0
fi

# Get current iteration and max iterations
current_iteration=$(echo "$state" | grep -o '"current_iteration"[[:space:]]*:[[:space:]]*[0-9]*' | grep -o '[0-9]*$')
max_iterations=$(echo "$state" | grep -o '"max_iterations"[[:space:]]*:[[:space:]]*[0-9]*' | grep -o '[0-9]*$')
completion_promise=$(echo "$state" | grep -o '"completion_promise"[[:space:]]*:[[:space:]]*"[^"]*"' | sed 's/.*"\([^"]*\)".*/\1/')

# Increment iteration counter
current_iteration=$((current_iteration + 1))
log_message "Ralph iteration $current_iteration of $max_iterations"

# Update state with new iteration count
temp_state=$(echo "$state" | sed "s/\"current_iteration\"[[:space:]]*:[[:space:]]*[0-9]*/\"current_iteration\": $current_iteration/")
echo "$temp_state" > "$STATE_FILE"

# Check max iterations
if [ "$current_iteration" -ge "$max_iterations" ]; then
    log_message "Max iterations ($max_iterations) reached - allowing exit"
    # Deactivate loop
    temp_state=$(echo "$temp_state" | sed 's/"active"[[:space:]]*:[[:space:]]*true/"active": false/')
    echo "$temp_state" > "$STATE_FILE"
    exit 0
fi

# Check for completion promise in recent Done files
VAULT_PATH="$SCRIPT_DIR/../../../AI_Employee_Vault"
NEEDS_ACTION_PATH="$VAULT_PATH/Needs_Action"
DONE_PATH="$VAULT_PATH/Done"

# Strategy 1: Check for completion promise in Done folder files
if [ -n "$completion_promise" ]; then
    recent_files=$(find "$DONE_PATH" -name "*.md" -type f -mmin -5 2>/dev/null | head -5)
    for file in $recent_files; do
        if grep -q "$completion_promise" "$file" 2>/dev/null; then
            log_message "Completion promise '$completion_promise' found in $(basename "$file") - allowing exit"
            # Deactivate loop
            temp_state=$(echo "$temp_state" | sed 's/"active"[[:space:]]*:[[:space:]]*true/"active": false/')
            completed_at=$(date -Iseconds)
            temp_state=$(echo "$temp_state" | sed "s/\"completed_at\"[[:space:]]*:[[:space:]]*null/\"completed_at\": \"$completed_at\"/")
            echo "$temp_state" > "$STATE_FILE"
            exit 0
        fi
    done
fi

# Strategy 2: Check if Needs_Action folder is empty
pending_count=$(find "$NEEDS_ACTION_PATH" -name "*.md" -type f 2>/dev/null | wc -l)
if [ "$pending_count" -eq 0 ]; then
    log_message "Needs_Action folder is empty - task complete - allowing exit"
    # Deactivate loop
    temp_state=$(echo "$temp_state" | sed 's/"active"[[:space:]]*:[[:space:]]*true/"active": false/')
    completed_at=$(date -Iseconds)
    temp_state=$(echo "$temp_state" | sed "s/\"completed_at\"[[:space:]]*:[[:space:]]*null/\"completed_at\": \"$completed_at\"/")
    echo "$temp_state" > "$STATE_FILE"
    exit 0
fi

# Task not complete - continue loop
log_message "Task not complete - $pending_count files remaining in Needs_Action"
log_message "Blocking exit and continuing Ralph loop..."

# Update last check time
last_check=$(date -Iseconds)
temp_state=$(echo "$temp_state" | sed "s/\"last_check\"[[:space:]]*:[[:space:]]*null/\"last_check\": \"$last_check\"/")
echo "$temp_state" > "$STATE_FILE"

# Block exit - return non-zero to prevent Claude from exiting
exit 1
