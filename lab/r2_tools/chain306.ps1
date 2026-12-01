# chain306 = P2 gate (a) BASE rows (resume p2g_val, os1f_xp19; FINALS_PLAN 11-24 P2 gate). 2 workers. Marker lab/results/p2g_val.done
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
& $py lab/league.py --out lab/results/p2g_val.jsonl --opps lab/archetypes/p2val.txt --seeds lab/_chk/p2_gate_seeds.txt --scenario butterfly --both --fast --workers 2 my_agents/_sweep/finals/os1/os1f_xp19.yaml *> lab/results/p2g_val2.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/p2g_val.done
