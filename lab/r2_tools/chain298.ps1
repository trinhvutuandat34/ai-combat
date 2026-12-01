# chain298 = OS1 own-tree search (lab/FINALS_PLAN.md 11-23 06:46 "OS1"; rules, variants and cells registered before
# any OS1 game): butterfly racing + VAL, perch-defence racing + VAL, then the gate on any VAL winner.
# Log lab/results/os1.log (driver) + lab/results/os1_chain.log ; marker lab/results/os1.done
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
"os1 (chain298) start $(Get-Date)" | Add-Content lab/results/os1_chain.log
$rc = 0
& $py lab/r2_tools/os1.py run bf *> lab/results/os1_run_bf.log; $rc += $LASTEXITCODE
"bf done $(Get-Date) exit sum $rc" | Add-Content lab/results/os1_chain.log
& $py lab/r2_tools/os1.py run pd *> lab/results/os1_run_pd.log; $rc += $LASTEXITCODE
"pd done $(Get-Date) exit sum $rc" | Add-Content lab/results/os1_chain.log
& $py lab/r2_tools/os1.py gate *> lab/results/os1_gate.log; $rc += $LASTEXITCODE
"gate done $(Get-Date) exit sum $rc" | Add-Content lab/results/os1_chain.log
"exit $rc" | Out-File -Encoding ascii lab/results/os1.done
