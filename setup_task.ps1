# setup_task.ps1
# รัน script นี้ครั้งเดียว เพื่อตั้ง Windows Task Scheduler
# ให้ portfolio อัพเดทอัตโนมัติทุกครั้งที่เปิดเครื่อง
#
# วิธีใช้: คลิกขวา > Run with PowerShell

$scriptDir  = Split-Path -Parent $MyInvocation.MyCommand.Definition
$pythonPath = (python -c "import sys; print(sys.executable)" 2>$null)

if (-not $pythonPath) {
    Write-Host "ERROR: ไม่พบ Python กรุณาติดตั้ง Python ก่อน" -ForegroundColor Red
    pause
    exit 1
}

$batFile = Join-Path $scriptDir "run_update.bat"

$action   = New-ScheduledTaskAction -Execute $batFile
$trigger  = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$settings = New-ScheduledTaskSettingsSet `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 5) `
    -StartWhenAvailable

Register-ScheduledTask `
    -TaskName   "PortfolioUpdate" `
    -TaskPath   "\MyTasks\" `
    -Action     $action `
    -Trigger    $trigger `
    -Settings   $settings `
    -Description "Portfolio auto-updater — runs at login" `
    -Force | Out-Null

Write-Host "✅ Task Scheduler ตั้งค่าเรียบร้อย!" -ForegroundColor Green
Write-Host "   ทุกครั้งที่เปิดเครื่อง script จะรันอัตโนมัติ" -ForegroundColor Cyan
pause
