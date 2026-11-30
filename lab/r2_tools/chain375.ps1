# chain375 = OSB2 daemon (lab/FINALS_PLAN.md 11-28 OSB2): wait for OSP (chain373) to finish, then osb2.py run + gate.
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
$env:PYTHONIOENCODING = "utf-8"
$st = "lab/results/osb2_status.txt"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
Log "OSB2 waiting for OSP"
while (-not (Select-String -Path "lab/results/osp_status.txt" -Pattern 'daemon done' -Quiet)) { Start-Sleep 60 }
Log "OSB2 run start"
& $py lab/r2_tools/osb2.py run *>> "lab/results/osb2_run.log"
Log "run exit $LASTEXITCODE, winner $(Get-Content lab/results/osb2_winner.txt -ErrorAction SilentlyContinue)"
& $py lab/r2_tools/osb2.py gate *>> "lab/results/osb2_run.log"
Log "gate exit $LASTEXITCODE"
Log "daemon done"
