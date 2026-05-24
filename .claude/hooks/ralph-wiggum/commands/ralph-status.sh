#!/bin/bash
# Ralph Loop Status Command
# Usage: ./ralph-status.sh

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STATE_DIR="$SCRIPT_DIR/../state"
STATE_FILE="$STATE_DIR/ralph-state.json"

# Check if loop exists
if [ ! -f "$STATE_FILE" ]; then
    echo ""
    echo "ℹ️  No Ralph loop found"
    echo ""
    echo "To start a loop:"
    echo '   ./ralph-loop.sh "Your task" "DONE" 20'
    echo ""
    exit 0
fi

# Read state
if ! state=$(cat "$STATE_FILE" 2>/dev/null); then
    echo "❌ Error reading state file"
    exit 1
fi

# Parse state
active=$(echo "$state" | grep -o '"active"[[:space:]]*:[[:space:]]*true' || echo "")
prompt=$(echo "$state" | grep -o '"prompt"[[:space:]]*:[[:space:]]*"[^"]*"' | sed 's/.*"\([^"]*\)".*/\1/')
completion_promise=$(echo "$state" | grep -o '"completion_promise"[[:space:]]*:[[:space:]]*"[^"]*"' | sed 's/.*"\([^"]*\)".*/\1/')
current_iteration=$(echo "$state" | grep -o '"current_iteration"[[:space:]]*:[[:space:]]*[0-9]*' | grep -o '[0-9]*$')
max_iterations=$(echo "$state" | grep -o '"max_iterations"[[:space:]]*:[[:space:]]*[0-9]*' | grep -o '[0-9]*$')
started_at=$(echo "$state" | grep -o '"started_at"[[:space:]]*:[[:space:]]*"[^"]*"' | sed 's/.*"\([^"]*\)".*/\1/')
last_check=$(echo "$state" | grep -o '"last_check"[[:space:]]*:[[:space:]]*"[^"]*"' | sed 's/.*"\([^"]*\)".*/\1/')
completed_at=$(echo "$state" | grep -o '"completed_at"[[:space:]]*:[[:space:]]*"[^"]*"' | sed 's/.*"\([^"]*\)".*/\1/')
cancelled_at=$(echo "$state" | grep -o '"cancelled_at"[[:space:]]*:[[:space:]]*"[^"]*"' | sed 's/.*"\([^"]*\)".*/\1/')

# Calculate progress
if [ -n "$max_iterations" ] && [ "$max_iterations" -gt 0 ]; then
    progress=$(awk "BEGIN {printf \"%.1f\", ($current_iteration / $max_iterations) * 100}")
else
    progress="0.0"
fi

# Display status
echo ""
echo "📊 Ralph Loop Status"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

if [ -n "$active" ]; then
    echo "🟢 Status: ACTIVE"
else
    echo "🔴 Status: INACTIVE"
fi

echo ""
echo "📋 Task:"
echo "   $prompt"
echo ""
echo "🎯 Completion Promise:"
echo "   $completion_promise"
echo ""
echo "🔢 Iterations:"
echo "   Current: $current_iteration"
echo "   Maximum: $max_iterations"
echo "   Progress: ${progress}%"
echo ""
echo "⏰ Timing:"
echo "   Started: $started_at"
if [ -n "$last_check" ] && [ "$last_check" != "null" ]; then
    echo "   Last Check: $last_check"
fi
if [ -n "$completed_at" ] && [ "$completed_at" != "null" ]; then
    echo "   Completed: $completed_at"
fi
if [ -n "$cancelled_at" ] && [ "$cancelled_at" != "null" ]; then
    echo "   Cancelled: $cancelled_at"
fi
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

if [ -n "$active" ]; then
    echo "🛑 To cancel: ./cancel-ralph.sh"
    echo ""
fi
