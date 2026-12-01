# R4 plateau audit, cycle 20 (lab/R4_PLAN.md, 11-07): is c14's doctrine dominated? Evolved mx2 killer doctrines on the
#   c14_s45fb10 tree (mk_r4.py --r4c20, doctrine only) vs the fixed c14 baseline on the broad pools (not the selection
#   panel): mx1h x dev4e --both, hx2 x dev4d --both, tt_evo3 x b2b_dev8, tt_hard3 x dev4c_eval (one side: sides are
#   91 % same outcome). Base rows reused by hash. Then chain174 (cycle 19 single genes) runs.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "c14_s45fb10", "c20_k03", "c20_k04", "c20_k08", "c20_k12" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/mx1h.jsonl --opps lab/archetypes/mx1h.txt --seeds lab/_chk/dev4e.txt --both @bb @c *> lab/results/r4c20_mx1h.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File -Encoding ascii lab/results/r4c20_mx1h.done
& $py lab/league.py --out lab/results/hx2.jsonl --opps lab/archetypes/hx2.txt --seeds lab/_chk/dev4d.txt --both @bb @c *> lab/results/r4c20_hx2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/tt_evo3.jsonl --opps lab/archetypes/tt_evo3.txt --seeds lab/seeds/b2b_dev8.txt @bb @c *> lab/results/r4c20_evo3.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/tt_hard3.jsonl --opps lab/archetypes/tt_hard3.txt --seeds lab/_chk/dev4c_eval.txt @bb @c *> lab/results/r4c20_hard3.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c20.done
$labLock.ReleaseMutex()
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File D:\ai-combat-sdk2\lab\r2_tools\chain174.ps1
