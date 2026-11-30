# chain288 = SCAN1 adversarial + stress scan of rc3_b2b9 (lab/FINALS_PLAN.md 11-22 23:30 "SCAN1"; discovery, not a gate).
# lab/archetypes/scan1.txt (120 fresh generic opponents) x all 4 league scenarios on fresh seeds, --fast, rc3_b2b9 only.
# Read: lab/results/p1a_study/scan1read.py. Log lab/results/scan1.log ; marker lab/results/scan1.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$k = "lab/_chk"
$c = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"
$p = "lab/archetypes/scan1.txt"
$o = "--workers", "$Workers", "--fast", "--opps", $p
"scan1 (chain288) start $(Get-Date)" | Add-Content lab/results/scan1.log
$rc = 0
& $py lab/league.py --scenario neutral_duel @o --seeds $k/scan1_neu_seeds.txt --out lab/results/scan1_neu.jsonl $c *> lab/results/scan1_neu.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario butterfly @o --seeds $k/scan1_bf_seeds.txt --out lab/results/scan1_bf.jsonl $c *> lab/results/scan1_bf.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --seeds $k/scan1_b2b_seeds.txt --out lab/results/scan1_b2b.jsonl $c *> lab/results/scan1_b2b.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side blue @o --seeds $k/scan1_pp_seeds.txt --out lab/results/scan1_patt.jsonl $c *> lab/results/scan1_patt.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side red @o --seeds $k/scan1_pp_seeds.txt --out lab/results/scan1_pdef.jsonl $c *> lab/results/scan1_pdef.log; $rc += $LASTEXITCODE
"scan1 done $(Get-Date) exit sum $rc" | Add-Content lab/results/scan1.log
"exit $rc" | Out-File -Encoding ascii lab/results/scan1.done
