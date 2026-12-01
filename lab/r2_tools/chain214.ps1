# R4 cycle 48 probe (lab/R4_PLAN.md 11-15 18:02; in-sample, no verdict): c48_tdvh70 + c48_tdvh100 on 240 stratified
# vbroad4 c0 keys -> lab/results/c48_probe.jsonl. Log lab/results/r4c48.log ; marker lab/results/r4c48p.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
"probe start $(Get-Date) workers $Workers" | Out-File -Encoding ascii lab/results/r4c48.log
& $py lab/league.py --fast --scenario back_to_back --workers $Workers --out lab/results/c48_probe.jsonl --cells lab/_chk/c48_probe_cells.txt my_agents/_sweep/r4/c48_tdvh70.yaml my_agents/_sweep/r4/c48_tdvh100.yaml *> lab/results/r4c48_p.log
"probe done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c48.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c48p.done
