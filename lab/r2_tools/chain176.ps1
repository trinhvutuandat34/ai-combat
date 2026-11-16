# R4 loop cycle 19b (lab/R4_PLAN.md, 11-07): the cycle-19 single genes that won mx2b x c0f8 (sh47 / sh48 / sh47gm13 /
#   ip8, +0.95..+1.30) on the two validation panels chain174 does not cover: mx2k (the 6 mx2 c0 killers) x kx16 (fresh,
#   4 / cell) and tt_hard3 x dev4c_eval, one side each, vs c14_s45fb10 (base rows reused by hash). Waits on the lab
#   mutex (runs after chain174).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "c14_s45fb10", "c19_sh47", "c19_sh48", "c19_sh47gm13", "c19_ip8" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/mx2k.jsonl --opps lab/archetypes/mx2k.txt --seeds lab/_chk/kx16.txt @bb @c *> lab/results/r4c19b_mx2k.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/tt_hard3.jsonl --opps lab/archetypes/tt_hard3.txt --seeds lab/_chk/dev4c_eval.txt @bb @c *> lab/results/r4c19b_hard3.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c19b.done
