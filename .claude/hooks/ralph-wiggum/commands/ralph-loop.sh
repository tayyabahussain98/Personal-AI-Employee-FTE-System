#!/bin/bash
# Ralph Loop Command - Start autonomous task loop
# Usage: ./ralph-loop.sh "Your task" "COMPLETION_PROMISE" MAX_ITERATIONS

PROMPT="${1:-}"
COMPLETION_PROMISE="${2:-TASK_COMPLETE}"
MAX_ITERATIONS="${3:-50}"

if [ -z "$PROMPT" ]; then
    echo "Usage: ./ralph-loop.sh \"Your task description\" \"COMPLETION_PROMISE\" MAX_ITERATIONS"
    echo "Example: ./ralph-loop.sh \"Process all files\" \"DONE\" 20"
    exit 1
fi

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
    echo "$timestamp - RalphLoop - $message" | tee -a "$LOG_FILE"
}

# Check if loop already active
if [ -f "$STATE_FILE" ]; then
    if grep -q '"active"[[:space:]]*:[[:space:]]*true' "$STATE_FILE" 2>/dev/null; then
        echo "❌ Ralph loop already active!"
        echo "   Use ./cancel-ralph.sh to stop it first"
        exit 1
    fi
fi

# Create state
cat > "$STATE_FILE" << EOF
{
  "active": true,
  "prompt": "$PROMPT",
  "completion_promise": "$COMPLETION_PROMISE",
  "max_iterations": $MAX_ITERATIONS,
  "current_iteration": 0,
  "started_at": "$(date -Iseconds)",
  "last_check": null,
  "completed_at": null
}
EOF

echo ""
echo "🚀 Ralph Wiggum Loop Started!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📋 Task:"
echo "   $PROMPT"
echo ""
echo "🎯 Completion Promise:"
echo "   $COMPLETION_PROMISE"
echo ""
echo "🔢 Max Iterations:"
echo "   $MAX_ITERATIONS"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "ℹ️  Claude will now work autonomously until:"
echo "   • Task is complete (completion promise found)"
echo "   • Needs_Action folder is empty"
echo "   • Max iterations reached"
echo "   • You run ./cancel-ralph.sh"
echo ""
echo "📊 Monitor progress in:"
echo "   $LOG_FILE"
echo ""
echo "🛑 To cancel: ./cancel-ralph.sh"
echo ""

log_message "Ralph loop started: $PROMPT"
log_message "Completion promise: $COMPLETION_PROMISE"
log_message "Max iterations: $MAX_ITERATIONS"

# Display the prompt for Claude
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📝 Prompt for Claude:"
echo ""
echo "$PROMPT"
echo ""
echo "When complete, output: <promise>$COMPLETION_PROMISE</promise>"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
