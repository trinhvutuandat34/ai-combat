# R4 loop cycle 4 (lab/R4_PLAN.md 6): turn-in aim-offset fix (mk_r4.py --r4c4) on bb_tim3k.
#   tt_hard1 x b2b_dev8 non-fast (same rows as cycle 3: paired vs V23 / tim3k / c3_*)
#   fresh turning-tracker pool tt_evo2 (mk_ttfam.py --seed 20261225, 32) x b2b_dev8 non-fast: V23, tim3k, c4_*
#   self-play pool b2b_self x b2b_dev8 --both for the c4 candidates (b2b_self.jsonl holds V23 / tim3k)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "c4_nf35", "c4_r8k", "c4_r9k", "c4_r9k_pre4", "c4_r9k_reg", "c4_r9k_reg40", "c4_r9k_reg40_pre5" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8", "--seeds", "lab/seeds/b2b_dev8.txt"
& $py lab/league.py --out lab/results/tt_hard1.jsonl --opps lab/archetypes/tt_hard1.txt @bb @c *> lab/results/r4c4_hard.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c4_hard.done
& $py lab/league.py --out lab/results/tt_evo2.jsonl --opps lab/archetypes/tt_evo2.txt @bb my_agents/SUBMIT_apex_v23.yaml my_agents/_sweep/r4/bb_tim3k.yaml @c *> lab/results/r4c4_evo2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c4_evo2.done
& $py lab/league.py --fast --out lab/results/b2b_self.jsonl --opps lab/archetypes/b2b_self.txt @bb --both @c *> lab/results/r4c4_self.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c4_self.done
