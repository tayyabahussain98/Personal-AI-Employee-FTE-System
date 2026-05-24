# Ralph Wiggum Stop Hook - PowerShell Version for Windows
# This hook intercepts Claude's exit and checks if task is complete

param(
    [string]$SessionId,
    [string]$ExitCode = "0"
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
    $logMessage = "$timestamp - RalphHook - $Message"
    Add-Content -Path $LogFile -Value $logMessage
    Write-Host $logMessage
}

# Check if Ralph loop is active
if (-not (Test-Path $StateFile)) {
    Write-Log "No active Ralph loop - allowing exit"
    exit 0  # Allow exit
}

# Read state
try {
    $state = Get-Content $StateFile -Raw | ConvertFrom-Json
} catch {
    Write-Log "Error reading state file - allowing exit"
    exit 0
}

# Check if loop is active
if (-not $state.active) {
    Write-Log "Ralph loop not active - allowing exit"
    exit 0
}

# Increment iteration counter
$state.current_iteration++
Write-Log "Ralph iteration $($state.current_iteration) of $($state.max_iterations)"

# Check max iterations
if ($state.current_iteration -ge $state.max_iterations) {
    Write-Log "Max iterations ($($state.max_iterations)) reached - allowing exit"
    $state.active = $false
    $state | ConvertTo-Json | Set-Content $StateFile
    exit 0
}

# Check for completion promise in recent output
$vaultPath = Join-Path $PSScriptRoot ".." ".." ".." "AI_Employee_Vault"
$needsActionPath = Join-Path $vaultPath "Needs_Action"
$donePath = Join-Path $vaultPath "Done"

# Strategy 1: Check for completion promise in Done folder files
if ($state.completion_promise) {
    $recentFiles = Get-ChildItem -Path $donePath -Filter "*.md" -ErrorAction SilentlyContinue | 
                   Sort-Object LastWriteTime -Descending | 
                   Select-Object -First 5
    
    foreach ($file in $recentFiles) {
        $content = Get-Content $file.FullName -Raw -ErrorAction SilentlyContinue
        if ($content -match [regex]::Escape($state.completion_promise)) {
            Write-Log "Completion promise '$($state.completion_promise)' found in $($file.Name) - allowing exit"
            $state.active = $false
            $state.completed_at = Get-Date -Format "o"
            $state | ConvertTo-Json | Set-Content $StateFile
            exit 0
        }
    }
}

# Strategy 2: Check if Needs_Action folder is empty
$pendingFiles = Get-ChildItem -Path $needsActionPath -Filter "*.md" -ErrorAction SilentlyContinue
if ($pendingFiles.Count -eq 0) {
    Write-Log "Needs_Action folder is empty - task complete - allowing exit"
    $state.active = $false
    $state.completed_at = Get-Date -Format "o"
    $state | ConvertTo-Json | Set-Content $StateFile
    exit 0
}

# Task not complete - continue loop
Write-Log "Task not complete - $($pendingFiles.Count) files remaining in Needs_Action"
Write-Log "Blocking exit and continuing Ralph loop..."

# Update state
$state.last_check = Get-Date -Format "o"
$state | ConvertTo-Json | Set-Content $StateFile

# Block exit - return non-zero to prevent Claude from exiting
exit 1
