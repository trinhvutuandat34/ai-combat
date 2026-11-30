# chain312 = PD2 design probe (FINALS_PLAN 11-24 PD2): pd_pa10fa + pd_pa5 on lab/_chk/pd_probe_cells.txt (56 cells);
# base rows = os1f_xp19 rows of lab/results/pdp_probe.jsonl. Starts after the LO gate (a) runner ends. 3 workers.
# Marker lab/results/pdp2_probe.done
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
while (-not (Test-Path lab/results/lodg_broad_c.done)) { Start-Sleep -Seconds 30 }
& $py lab/league.py --out lab/results/pdp2_probe.jsonl --cells lab/_chk/pd_probe_cells.txt --fast --workers 3 my_agents/_sweep/finals/pd/pd_pa10fa.yaml my_agents/_sweep/finals/pd/pd_pa5.yaml *> lab/results/pdp2_probe.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/pdp2_probe.done
