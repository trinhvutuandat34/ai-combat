# R4 loop cycle 28 (lab/R4_PLAN.md, 11-08; mx3 audit + user answers): c28_rfx / rfx4 (pass-2 head-on refusal by
#   extend when >= 60 / 40 kt faster) and c28_ip6 (initial_pull_g 6) on c23_dl2dn, on the cycle-24 pools (base rows
#   reused by hash): mx3h x mx3e16, mx1t x v24s8, tt_evo3 x v24s8. One side. Waits for chain184, then the lab mutex.
while (-not (Test-Path "D:\ai-combat-sdk2\lab\results\r4c27.done")) { Start-Sleep 60 }  # runs after chain184 (mutex is not FIFO)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
if (-not (Test-Path lab/archetypes/mx3h.txt)) { exit 3 }
& $py lab/r2_tools/mk_r4.py --r4c28 *> lab/results/r4c28_gen.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$c = "c23_dl2dn", "c28_rfx", "c28_rfx4", "c28_ip6" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/mx3h.jsonl --opps lab/archetypes/mx3h.txt --seeds lab/_chk/mx3e16.txt @bb @c *> lab/results/r4c28_mx3h.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/mx1t.jsonl --opps lab/archetypes/mx1t.txt --seeds lab/_chk/v24s8.txt @bb @c *> lab/results/r4c28_mx1t.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/tt_evo3.jsonl --opps lab/archetypes/tt_evo3.txt --seeds lab/_chk/v24s8.txt @bb @c *> lab/results/r4c28_evo3.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c28.done
