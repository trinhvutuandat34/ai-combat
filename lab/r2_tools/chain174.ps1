# R4 loop cycle 19 (lab/R4_PLAN.md, 11-07): pass-1 head-on precision, doctrine only (mk_r4.py --r4c19) vs c14_s45fb10.
#   mx2b (mx2 mx_01-12, band-family mutants, the selection panel) x c0f8 --both; then all-cell regression:
#   mx1h x dev4e --both, tt_evo3 x b2b_dev8, hx2 x dev4d --both. Base rows reused by hash. Waits on the lab mutex.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "c14_s45fb10", "c19_gm13", "c19_sh47", "c19_sh48", "c19_sh47gm13", "c19_ip8" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/mx2.jsonl --opps lab/archetypes/mx2b.txt --seeds lab/_chk/c0f8.txt @bb @c *> lab/results/r4c19_mx2b.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File -Encoding ascii lab/results/r4c19_mx2b.done
& $py lab/league.py --out lab/results/mx1h.jsonl --opps lab/archetypes/mx1h.txt --seeds lab/_chk/dev4e.txt --both @bb @c *> lab/results/r4c19_mx1h.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File -Encoding ascii lab/results/r4c19_mx1h.done
& $py lab/league.py --out lab/results/tt_evo3.jsonl --opps lab/archetypes/tt_evo3.txt --seeds lab/seeds/b2b_dev8.txt @bb @c *> lab/results/r4c19_evo3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/hx2.jsonl --opps lab/archetypes/hx2.txt --seeds lab/_chk/dev4d.txt --both @bb @c *> lab/results/r4c19_hx2.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c19.done
