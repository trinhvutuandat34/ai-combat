# chain305 = LO gate (a) candidate rows (resume lodg_broad_c; FINALS_PLAN 11-24 LO gate (a)). 3 workers. Marker lab/results/lodg_broad_c.done
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
& $py lab/league.py --out lab/results/lodg_broad_c.jsonl --opps lab/archetypes/vbroad7.txt --seeds lab/_chk/lo_gate_broad4.txt --fast --workers 3 my_agents/_sweep/finals/lo/lo_a5.yaml *> lab/results/lodg_broad_c3.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/lodg_broad_c.done
