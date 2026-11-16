# R4 cycle 30 (lab/R4_PLAN.md 11-09): slice validation of c30_c2lo (no c2 extend-first delay below 6,500 ft start
#   altitude = the dl2dn hard-deck suicide fix). Outside the slice the tree is identical by construction (verified:
#   56 / 56 identical games), so only the slice is played: c23_dl2dn and c30_c2lo on lab/archetypes/vbroad.txt (150)
#   x lab/_chk/c2lo12.txt (12 fresh c2 seeds < 6,500 ft) -> lab/results/c2lo.jsonl. Waits for chain189, then the mutex.
while (-not (Test-Path "D:\ai-combat-sdk2\lab\results\r4c29.done")) { Start-Sleep 60 }  # runs after chain189 (mutex is not FIFO)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/r2_tools/mk_r4.py --r4c30 *> lab/results/r4c30_gen.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$c = "c23_dl2dn", "c30_c2lo" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/c2lo.jsonl --opps lab/archetypes/vbroad.txt --seeds lab/_chk/c2lo12.txt @bb @c *> lab/results/r4c30_slice.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c30.done
