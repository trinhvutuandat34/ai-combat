# chain294 = HARD1 STRESS BASE: rc3_b2b9 vs lab/_chk/hard1.txt (16) on fresh seeds (lab/FINALS_PLAN.md 11-23 02:25;
# discovery, not a gate; registered before any game). 10 games / opponent = 160. --fast, rc3_b2b9 only.
# Read: lab/results/p1a_study/hard1read.py. Log lab/results/hard1s.log ; marker lab/results/hard1s.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$k = "lab/_chk"
$c = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"
$o = "--workers", "$Workers", "--fast", "--opps", "$k/hard1.txt"
"hard1s (chain294) start $(Get-Date)" | Add-Content lab/results/hard1s.log
$rc = 0
& $py lab/league.py --scenario neutral_duel @o --seeds $k/hard1_neu_seeds.txt --out lab/results/hard1s_neu.jsonl $c *> lab/results/hard1s_neu.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario butterfly @o --seeds $k/hard1_bf_seeds.txt --out lab/results/hard1s_bf.jsonl $c *> lab/results/hard1s_bf.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --seeds $k/hard1_b2b_seeds.txt --out lab/results/hard1s_b2b.jsonl $c *> lab/results/hard1s_b2b.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side blue @o --seeds $k/hard1_pp_seeds.txt --out lab/results/hard1s_patt.jsonl $c *> lab/results/hard1s_patt.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side red @o --seeds $k/hard1_pp_seeds.txt --out lab/results/hard1s_pdef.jsonl $c *> lab/results/hard1s_pdef.log; $rc += $LASTEXITCODE
"hard1s done $(Get-Date) exit sum $rc" | Add-Content lab/results/hard1s.log
"exit $rc" | Out-File -Encoding ascii lab/results/hard1s.done
