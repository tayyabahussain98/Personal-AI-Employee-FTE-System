# Ralph Loop Command - Start autonomous task loop
# Usage: .\ralph-loop.ps1 -Prompt "Your task" -CompletionPromise "DONE" -MaxIterations 20

param(
    [Parameter(Mandatory=$true)]
    [string]$Prompt,
    
    [Parameter(Mandatory=$false)]
    [string]$CompletionPromise = "TASK_COMPLETE",
    
    [Parameter(Mandatory=$false)]
    [int]$MaxIterations = 50
)

# Configuration
$StateDir = Join-Path $PSScriptRoot ".." "state"
$StateFile = Join-Path $StateDir "ralph-state.json"
$LogDir = Join-Path $PSScriptRoot ".." ".." ".." "AI_Employee_Vault" "Logs"
$LogFile = Join-Path $LogDir "ralph_loop_$(Get-Date -Format 'yyyy-MM-dd').log"

# Ensure directories exist
if (-not (Test-Path $StateDir)) {
    New-Item -ItemType Directory -Path $StateDir -Force | Out-Null
}
if (-not (Test-Path $LogDir)) {
    New-Item -ItemType Directory -Path $LogDir -Force | Out-Null
}

# Logging function
function Write-Log {
    param([string]$Message)
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logMessage = "$timestamp - RalphLoop - $Message"
    Add-Content -Path $LogFile -Value $logMessage
    Write-Host $logMessage -ForegroundColor Cyan
}

# Check if loop already active
if (Test-Path $StateFile) {
    $existingState = Get-Content $StateFile -Raw | ConvertFrom-Json
    if ($existingState.active) {
        Write-Host "❌ Ralph loop already active!" -ForegroundColor Red
        Write-Host "   Use .\cancel-ralph.ps1 to stop it first" -ForegroundColor Yellow
        exit 1
    }
}

# Create state
$state = @{
    active = $true
    prompt = $Prompt
    completion_promise = $CompletionPromise
    max_iterations = $MaxIterations
    current_iteration = 0
    started_at = Get-Date -Format "o"
    last_check = $null
    completed_at = $null
}

# Save state
$state | ConvertTo-Json | Set-Content $StateFile

Write-Host ""
Write-Host "🚀 Ralph Wiggum Loop Started!" -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""
Write-Host "📋 Task:" -ForegroundColor Yellow
Write-Host "   $Prompt" -ForegroundColor White
Write-Host ""
Write-Host "🎯 Completion Promise:" -ForegroundColor Yellow
Write-Host "   $CompletionPromise" -ForegroundColor White
Write-Host ""
Write-Host "🔢 Max Iterations:" -ForegroundColor Yellow
Write-Host "   $MaxIterations" -ForegroundColor White
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""
Write-Host "ℹ️  Claude will now work autonomously until:" -ForegroundColor Cyan
Write-Host "   • Task is complete (completion promise found)" -ForegroundColor White
Write-Host "   • Needs_Action folder is empty" -ForegroundColor White
Write-Host "   • Max iterations reached" -ForegroundColor White
Write-Host "   • You run .\cancel-ralph.ps1" -ForegroundColor White
Write-Host ""
Write-Host "📊 Monitor progress in:" -ForegroundColor Cyan
Write-Host "   $LogFile" -ForegroundColor White
Write-Host ""
Write-Host "🛑 To cancel: .\cancel-ralph.ps1" -ForegroundColor Yellow
Write-Host ""

Write-Log "Ralph loop started: $Prompt"
Write-Log "Completion promise: $CompletionPromise"
Write-Log "Max iterations: $MaxIterations"

# Display the prompt for Claude
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "📝 Prompt for Claude:" -ForegroundColor Green
Write-Host ""
Write-Host $Prompt -ForegroundColor White
Write-Host ""
Write-Host "When complete, output: <promise>$CompletionPromise</promise>" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""
