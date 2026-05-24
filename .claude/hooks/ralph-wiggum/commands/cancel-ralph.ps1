# Cancel Ralph Loop Command
# Usage: .\cancel-ralph.ps1

# Configuration
$StateDir = Join-Path $PSScriptRoot ".." "state"
$StateFile = Join-Path $StateDir "ralph-state.json"
$LogDir = Join-Path $PSScriptRoot ".." ".." ".." "AI_Employee_Vault" "Logs"
$LogFile = Join-Path $LogDir "ralph_loop_$(Get-Date -Format 'yyyy-MM-dd').log"

# Logging function
function Write-Log {
    param([string]$Message)
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logMessage = "$timestamp - RalphLoop - $Message"
    if (Test-Path $LogFile) {
        Add-Content -Path $LogFile -Value $logMessage
    }
    Write-Host $logMessage -ForegroundColor Yellow
}

# Check if loop is active
if (-not (Test-Path $StateFile)) {
    Write-Host "ℹ️  No active Ralph loop found" -ForegroundColor Cyan
    exit 0
}

# Read state
try {
    $state = Get-Content $StateFile -Raw | ConvertFrom-Json
} catch {
    Write-Host "❌ Error reading state file" -ForegroundColor Red
    exit 1
}

if (-not $state.active) {
    Write-Host "ℹ️  Ralph loop is not active" -ForegroundColor Cyan
    exit 0
}

# Cancel the loop
$state.active = $false
$state.cancelled_at = Get-Date -Format "o"
$state | ConvertTo-Json | Set-Content $StateFile

Write-Host ""
Write-Host "🛑 Ralph Loop Cancelled!" -ForegroundColor Red
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""
Write-Host "📊 Loop Statistics:" -ForegroundColor Yellow
Write-Host "   Started: $($state.started_at)" -ForegroundColor White
Write-Host "   Iterations: $($state.current_iteration) / $($state.max_iterations)" -ForegroundColor White
Write-Host "   Cancelled: $(Get-Date -Format 'o')" -ForegroundColor White
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""

Write-Log "Ralph loop cancelled after $($state.current_iteration) iterations"
