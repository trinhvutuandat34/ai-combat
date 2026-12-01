# R4 loop cycle 4/5 remainder (chain153 trimmed: c4_nf35 / c4_r9k dropped after tt_hard1, c5_c0reg added).
#   fresh pool tt_evo2 x b2b_dev8 non-fast: V23, tim3k, c4 survivors, c5_c0reg (per-cell identity check: c5 == tim3k
#   in c1-c3 and == c4_r9k_reg in c0, game for game)
#   self-play b2b_self x b2b_dev8 --both fast for the same candidates
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "c5_c0reg", "c4_r9k_reg", "c4_r9k_reg40_pre5", "c4_r9k_pre4", "c4_r8k", "c4_r9k_reg40" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8", "--seeds", "lab/seeds/b2b_dev8.txt"
& $py lab/league.py --out lab/results/tt_evo2.jsonl --opps lab/archetypes/tt_evo2.txt @bb my_agents/SUBMIT_apex_v23.yaml my_agents/_sweep/r4/bb_tim3k.yaml @c *> lab/results/r4c4_evo2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c4_evo2.done
& $py lab/league.py --fast --out lab/results/b2b_self.jsonl --opps lab/archetypes/b2b_self.txt @bb --both @c *> lab/results/r4c4_self.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c4_self.done
