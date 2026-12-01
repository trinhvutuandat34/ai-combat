# R4 loop cycle 27 (lab/R4_PLAN.md, 11-08; user answers): c27_otp / slc / gdl / sus on c23_dl2dn
#   on the cycle-24 pools (base rows reused by hash): mx3h x mx3e16, mx1t x v24s8, tt_evo3 x v24s8. One side.
#   Waits on the lab mutex (after chain183; chain181 wrote lab/archetypes/mx3h.txt).
while (-not (Test-Path "D:\ai-combat-sdk2\lab\results\r4c26.done")) { Start-Sleep 60 }  # runs after chain183 (mutex is not FIFO)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
if (-not (Test-Path lab/archetypes/mx3h.txt)) { exit 3 }
& $py lab/r2_tools/mk_r4.py --r4c27 *> lab/results/r4c27_gen.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$c = "c23_dl2dn", "c27_otp", "c27_slc", "c27_gdl", "c27_sus" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/mx3h.jsonl --opps lab/archetypes/mx3h.txt --seeds lab/_chk/mx3e16.txt @bb @c *> lab/results/r4c27_mx3h.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/mx1t.jsonl --opps lab/archetypes/mx1t.txt --seeds lab/_chk/v24s8.txt @bb @c *> lab/results/r4c27_mx1t.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/tt_evo3.jsonl --opps lab/archetypes/tt_evo3.txt --seeds lab/_chk/v24s8.txt @bb @c *> lab/results/r4c27_evo3.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c27.done
