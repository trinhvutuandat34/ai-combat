# chain373 = OSP daemon (lab/FINALS_PLAN.md 11-28 OSP): wait for OSB (chain372) to finish, then osp.py run + gate.
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
$env:PYTHONIOENCODING = "utf-8"
$st = "lab/results/osp_status.txt"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
Log "OSP waiting for OSB"
while (-not (Select-String -Path "lab/results/osb_status.txt" -Pattern 'daemon done' -Quiet)) { Start-Sleep 60 }
Log "OSP run start"
& $py lab/r2_tools/osp.py run *>> "lab/results/osp_run.log"
Log "run exit $LASTEXITCODE, winner $(Get-Content lab/results/osp_winner.txt -ErrorAction SilentlyContinue)"
& $py lab/r2_tools/osp.py gate *>> "lab/results/osp_run.log"
Log "gate exit $LASTEXITCODE"
Log "daemon done"
