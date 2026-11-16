# R4 FINAL TEST, candidate half (lab/R4_PLAN.md 11-07 20:30 frozen rule): c23_dl2dn, the validation winner named
#   11-08 09:55, on the unseen test pools, one side: b2b_gate (168) + tt_test (24) x lab/seeds/b2b_test8.txt, mx1u (27)
#   x lab/_chk/tx8.txt (= chain178's c14 rows). Then ONE paired score with the frozen rule (no runner-up retries).
#   Out: lab/results/r4_test.jsonl. Waits on the lab mutex.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "my_agents/_sweep/r4/c23_dl2dn.yaml"
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/r4_test.jsonl --opps lab/archetypes/b2b_gate.txt --seeds lab/seeds/b2b_test8.txt @bb $c *> lab/results/r4test_cand_gate.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/r4_test.jsonl --opps lab/archetypes/tt_test.txt --seeds lab/seeds/b2b_test8.txt @bb $c *> lab/results/r4test_cand_tt.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/r4_test.jsonl --opps lab/archetypes/mx1u.txt --seeds lab/_chk/tx8.txt @bb $c *> lab/results/r4test_cand_mx1u.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4test_cand.done
