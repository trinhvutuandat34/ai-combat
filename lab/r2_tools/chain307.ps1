# chain307 = P2 gate candidate chain p2_regld7 (resume): (a) p2g_val_c -> (c) p2g_id_c -> (d) battery. 3 workers. Status lab/results/p2g_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
& $py lab/league.py --out lab/results/p2g_val_c.jsonl --opps lab/archetypes/p2val.txt --seeds lab/_chk/p2_gate_seeds.txt --scenario butterfly --both --fast --workers 3 my_agents/_sweep/finals/p2/p2_regld7.yaml *> lab/results/p2g_val_c2.log
"Ga exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p2g_status.txt
& $py lab/league.py --out lab/results/p2g_id_c.jsonl --cells lab/_chk/p2_id_cells.txt --fast --workers 3 my_agents/_sweep/finals/p2/p2_regld7.yaml *> lab/results/p2g_id_c.log
"Gc exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p2g_status.txt
& $py lab/r2_tools/battery.py my_agents/_sweep/finals/p2/p2_regld7.yaml batt_p2_regld7 --workers 3 *> lab/results/batt_p2_regld7.log
"Gd exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p2g_status.txt
