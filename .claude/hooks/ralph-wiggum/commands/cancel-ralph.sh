#!/bin/bash
# Cancel Ralph Loop Command
# Usage: ./cancel-ralph.sh

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STATE_DIR="$SCRIPT_DIR/../state"
STATE_FILE="$STATE_DIR/ralph-state.json"
LOG_DIR="$SCRIPT_DIR/../../../AI_Employee_Vault/Logs"
LOG_FILE="$LOG_DIR/ralph_loop_$(date +%Y-%m-%d).log"

# Logging function
log_message() {
    local message="$1"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    if [ -f "$LOG_FILE" ]; then
        echo "$timestamp - RalphLoop - $message" | tee -a "$LOG_FILE"
    else
        echo "$timestamp - RalphLoop - $message"
    fi
}

# Check if loop is active
if [ ! -f "$STATE_FILE" ]; then
    echo "ℹ️  No active Ralph loop found"
    exit 0
fi

# Read state
if ! state=$(cat "$STATE_FILE" 2>/dev/null); then
    echo "❌ Error reading state file"
    exit 1
fi

# Check if active
if ! echo "$state" | grep -q '"active"[[:space:]]*:[[:space:]]*true'; then
    echo "ℹ️  Ralph loop is not active"
    exit 0
fi

# Get stats
current_iteration=$(echo "$state" | grep -o '"current_iteration"[[:space:]]*:[[:space:]]*[0-9]*' | grep -o '[0-9]*$')
max_iterations=$(echo "$state" | grep -o '"max_iterations"[[:space:]]*:[[:space:]]*[0-9]*' | grep -o '[0-9]*$')
started_at=$(echo "$state" | grep -o '"started_at"[[:space:]]*:[[:space:]]*"[^"]*"' | sed 's/.*"\([^"]*\)".*/\1/')

# Cancel the loop
temp_state=$(echo "$state" | sed 's/"active"[[:space:]]*:[[:space:]]*true/"active": false/')
cancelled_at=$(date -Iseconds)
temp_state=$(echo "$temp_state" | sed "s/\"cancelled_at\"[[:space:]]*:[[:space:]]*null/\"cancelled_at\": \"$cancelled_at\"/")
echo "$temp_state" > "$STATE_FILE"

echo ""
echo "🛑 Ralph Loop Cancelled!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📊 Loop Statistics:"
echo "   Started: $started_at"
echo "   Iterations: $current_iteration / $max_iterations"
echo "   Cancelled: $cancelled_at"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

log_message "Ralph loop cancelled after $current_iteration iterations"
