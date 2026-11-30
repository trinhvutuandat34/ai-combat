# chain297 = SA1 discovery: bf_hs10 vs the 64 EVO1 children on the evo1_bf cells (lab/FINALS_PLAN.md 11-23 03:35 "SA1";
# read rule registered before any game). Candidate rows only; base = rc3_b2b9 rows of lab/results/evo1_bf.jsonl.
# Log lab/results/sa1.log ; marker lab/results/sa1.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
"sa1 (chain297) start $(Get-Date)" | Add-Content lab/results/sa1.log
& $py lab/league.py --scenario butterfly --workers $Workers --fast --opps lab/archetypes/evo1.txt --seeds lab/_chk/evo1_bf_seeds.txt --out lab/results/sa1_bf.jsonl my_agents/_sweep/finals/bfhs/bf_hs10.yaml *> lab/results/sa1_bf.log
$rc = $LASTEXITCODE
"sa1 done $(Get-Date) exit $rc" | Add-Content lab/results/sa1.log
"exit $rc" | Out-File -Encoding ascii lab/results/sa1.done
