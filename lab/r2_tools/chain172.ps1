# R4 loop held-out stage (lab/R4_PLAN.md, 11-07): c14_s45fb10 vs cycle-16 yo6 / yo8 on the UNSEEN pools mx1t (mutate.py
#   seed 1108) and tt_evo4t (mk_ttfam seed 20261232) x lab/_chk/ho8f.txt (fresh seeds, random 20261108) --both.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "c14_s45fb10", "c16_yo6", "c16_yo8" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/mx1t.jsonl --opps lab/archetypes/mx1t.txt --seeds lab/_chk/ho8f.txt --both @bb @c *> lab/results/r4ho_mx1t.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File -Encoding ascii lab/results/r4ho_mx1t.done
& $py lab/league.py --out lab/results/tt_evo4t.jsonl --opps lab/archetypes/tt_evo4t.txt --seeds lab/_chk/ho8f.txt --both @bb @c *> lab/results/r4ho_evo4t.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4ho.done
