# Ralph Loop Status Command
# Usage: .\ralph-status.ps1

# Configuration
$StateDir = Join-Path $PSScriptRoot ".." "state"
$StateFile = Join-Path $StateDir "ralph-state.json"

# Check if loop exists
if (-not (Test-Path $StateFile)) {
    Write-Host ""
    Write-Host "ℹ️  No Ralph loop found" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "To start a loop:" -ForegroundColor Yellow
    Write-Host '   .\ralph-loop.ps1 -Prompt "Your task" -CompletionPromise "DONE" -MaxIterations 20' -ForegroundColor White
    Write-Host ""
    exit 0
}

# Read state
try {
    $state = Get-Content $StateFile -Raw | ConvertFrom-Json
} catch {
    Write-Host "❌ Error reading state file" -ForegroundColor Red
    exit 1
}

# Display status
Write-Host ""
Write-Host "📊 Ralph Loop Status" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""

if ($state.active) {
    Write-Host "🟢 Status: ACTIVE" -ForegroundColor Green
} else {
    Write-Host "🔴 Status: INACTIVE" -ForegroundColor Red
}

Write-Host ""
Write-Host "📋 Task:" -ForegroundColor Yellow
Write-Host "   $($state.prompt)" -ForegroundColor White
Write-Host ""
Write-Host "🎯 Completion Promise:" -ForegroundColor Yellow
Write-Host "   $($state.completion_promise)" -ForegroundColor White
Write-Host ""
Write-Host "🔢 Iterations:" -ForegroundColor Yellow
Write-Host "   Current: $($state.current_iteration)" -ForegroundColor White
Write-Host "   Maximum: $($state.max_iterations)" -ForegroundColor White
Write-Host "   Progress: $([math]::Round(($state.current_iteration / $state.max_iterations) * 100, 1))%" -ForegroundColor White
Write-Host ""
Write-Host "⏰ Timing:" -ForegroundColor Yellow
Write-Host "   Started: $($state.started_at)" -ForegroundColor White
if ($state.last_check) {
    Write-Host "   Last Check: $($state.last_check)" -ForegroundColor White
}
if ($state.completed_at) {
    Write-Host "   Completed: $($state.completed_at)" -ForegroundColor Green
}
if ($state.cancelled_at) {
    Write-Host "   Cancelled: $($state.cancelled_at)" -ForegroundColor Red
}
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""

if ($state.active) {
    Write-Host "🛑 To cancel: .\cancel-ralph.ps1" -ForegroundColor Yellow
    Write-Host ""
}
