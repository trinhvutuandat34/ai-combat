# chain326 = P3 / P4 FINAL bf part (lab/FINALS_PLAN.md 11-24 19:53 "FINAL part", second look at fin.txt): the gate-
# passed lead (arg, tree name under my_agents/_sweep/finals/p2/) on fin.txt x fin_bf_seeds, butterfly, sides
# alternate (= the FINAL bf cells) -> lab/results/fin_bf_p3.jsonl; then finread.py with --part bf=LEAD:
# vs cmb1_a5rl7 (decision: paired bf dpts >= 0) and vs os1f_xp19 (report) -> lab/results/fin_read_p3.txt. 8 workers.
param([Parameter(Mandatory)][string]$lead)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$c = "my_agents/_sweep/finals/p2/$lead.yaml"
& $py lab/league.py --out lab/results/fin_bf_p3.jsonl --opps lab/archetypes/fin.txt --seeds lab/_chk/fin_bf_seeds.txt --scenario butterfly --fast --workers 8 $c *> lab/results/fin_bf_p3.log
"rows exit $LASTEXITCODE $c" | Out-File -Encoding ascii lab/results/fin_bf_p3.done
cmd /c "$py lab/results/finals_scratch/finread.py cmb1_a5rl7 cmb1_a5rl7 --part bf=$lead --rows fin_bf_p3 > lab\results\fin_read_p3.txt 2>&1"
cmd /c "$py lab/results/finals_scratch/finread.py cmb1_a5rl7 os1f_xp19 --part bf=$lead --rows fin_bf_p3 >> lab\results\fin_read_p3.txt 2>&1"
"read exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/fin_bf_p3.done
