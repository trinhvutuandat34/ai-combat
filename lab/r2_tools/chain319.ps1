# chain319 = P2B GATE base rows (FINALS_PLAN 11-24 13:14 gate (a) / (b)): os1f_xp19 only, started before the P2B DEV
# verdict on idle CPU (base rows are needed whatever the lead; no candidate row is played or read here).
# (a) -> lab/results/p2bg_val.jsonl, (b) -> lab/results/p2bg_sa2.jsonl. chain316 writes the LEAD rows to the *_c files
# (one writer per file). 3 workers. Status lab/results/p2bg_base_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
$b = "my_agents/_sweep/finals/os1/os1f_xp19.yaml"
& $py lab/league.py --out lab/results/p2bg_val.jsonl --opps lab/archetypes/p2val.txt --seeds lab/_chk/p2b_gate_seeds.txt --scenario back_to_back --fast --workers 3 $b *> lab/results/p2bg_val.log
"Ba exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p2bg_base_status.txt
& $py lab/league.py --out lab/results/p2bg_sa2.jsonl --opps lab/_chk/p2_sa2_opps.txt --seeds lab/_chk/p2b_gate_sa2_seeds.txt --scenario back_to_back --both --fast --workers 3 $b *> lab/results/p2bg_sa2.log
"Bb exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p2bg_base_status.txt
