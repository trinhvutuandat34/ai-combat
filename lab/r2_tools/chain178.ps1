# R4 FINAL TEST, baseline half (lab/R4_PLAN.md 11-07 20:30 frozen rule): c14_s45fb10 alone on the unseen test pools,
#   one side: b2b_gate (168) + tt_test (24) x lab/seeds/b2b_test8.txt, mx1u (27) x lab/_chk/tx8.txt. Rows only - NOT
#   scored until the single validation winner is named and its rows exist (then one paired score, one shot).
#   Out: lab/results/r4_test.jsonl. Waits on the lab mutex (after chain177).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "my_agents/_sweep/r4/c14_s45fb10.yaml"
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/r4_test.jsonl --opps lab/archetypes/b2b_gate.txt --seeds lab/seeds/b2b_test8.txt @bb $c *> lab/results/r4test_base_gate.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/r4_test.jsonl --opps lab/archetypes/tt_test.txt --seeds lab/seeds/b2b_test8.txt @bb $c *> lab/results/r4test_base_tt.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/r4_test.jsonl --opps lab/archetypes/mx1u.txt --seeds lab/_chk/tx8.txt @bb $c *> lab/results/r4test_base_mx1u.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4test_base.done
