# R4 screen 2 (lab/R4_PLAN.md log 11-03): gen_bb2 post-turn-around energy / high-cell first-pass candidates on the
# funnel b2b_fun x b2b_dev4 (alternating sides). Waits for chain132 (lab mutex).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "bb_ef260", "bb_nc", "bb_pa05", "bb_oc05", "bb_hs9k", "bb_h120", "bb_gsho" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
& $py lab/league.py --fast --out lab/results/b2b_dev.jsonl --opps lab/archetypes/b2b_fun.txt --seeds lab/seeds/b2b_dev4.txt --scenario back_to_back --workers 8 @c *> lab/results/b2b_s2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/b2b_s2.done
