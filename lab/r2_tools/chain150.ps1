# R4 loop cycle 2 (lab/R4_PLAN.md 6): cell-adaptive c2_mix + latch null c2_null on tt_dev x b2b_dev4 (fast, alternating).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "c2_mix", "c2_null" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
& $py lab/league.py --fast --out lab/results/tt_dev.jsonl --opps lab/archetypes/tt_dev.txt --seeds lab/seeds/b2b_dev4.txt --scenario back_to_back --workers 8 @c *> lab/results/r4c2_tt.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c2_tt.done
