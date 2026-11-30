# chain323 = P3 / P4 GATE (lab/FINALS_PLAN.md 11-24 19:53) on the DEV lead (arg, tree name under
# my_agents/_sweep/finals/p2/). (b) selection first: p2_regld7 S1 rows on lab/_chk/sa3_s1.txt (labwin, 25 s) ->
# lab/results/p3g_sa3_s1.jsonl, sa3_sel.py s1 -> lab/_chk/sa3_pool.txt + sa3_gate_pool.txt (no candidate game on sa3
# before this). Then (a) base + lead on p3_gate_a -> p3g_a.jsonl, (b) base + lead on sa3_gate_pool -> p3g_sa3.jsonl,
# (c) lead on p2_id_cells -> p3g_id.jsonl, (d) battery -> batt_<lead>.json; verdict p3score.py gate -> p3g_verdict.txt.
# 8 workers. Status lab/results/p3g_status.txt
param([Parameter(Mandatory)][string]$lead)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONUNBUFFERED = "1"
$b = "my_agents/_sweep/finals/p2/p2_regld7.yaml"
$c = "my_agents/_sweep/finals/p2/$lead.yaml"
"start $lead $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii lab/results/p3g_status.txt
$env:PYTHONPATH = "D:/ai-combat-sdk2"
& $py lab/results/finals_scratch/labwin.py $b lab/_chk/sa3_s1.txt lab/results/p3g_sa3_s1.jsonl 8 25 *> lab/results/p3g_sa3_s1.log
"S1 exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p3g_status.txt
cmd /c "$py -I lab/results/finals_scratch/sa3_sel.py s1 lab/results/p3g_sa3_s1.jsonl > lab\results\p3g_sa3_sel.txt 2>&1"
"SEL exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p3g_status.txt
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
& $py lab/league.py --out lab/results/p3g_a.jsonl --cells lab/_chk/p3_gate_a.txt --fast --workers 8 $b $c *> lab/results/p3g_a.log
"Ga exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p3g_status.txt
& $py lab/league.py --out lab/results/p3g_sa3.jsonl --cells lab/_chk/sa3_gate_pool.txt --fast --workers 8 $b $c *> lab/results/p3g_sa3.log
"Gb exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p3g_status.txt
& $py lab/league.py --out lab/results/p3g_id.jsonl --cells lab/_chk/p2_id_cells.txt --fast --workers 8 $c *> lab/results/p3g_id.log
"Gc exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p3g_status.txt
& $py lab/r2_tools/battery.py $c "batt_$lead" --workers 8 *> "lab/results/batt_$lead.log"
"Gd exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p3g_status.txt
cmd /c "$py lab/results/finals_scratch/p3score.py gate $lead > lab\results\p3g_verdict.txt 2>&1"
"verdict exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p3g_status.txt
