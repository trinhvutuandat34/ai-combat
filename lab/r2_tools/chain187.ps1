# R4 TEST 2 base rows, BLIND (lab/R4_PLAN.md, 11-08; user schedule: improve until 11-16 21:00, then 3 h for final
#   validation / packaging / submission). Pre-plays the fallback c23_dl2dn on lab/archetypes/test2 x lab/_chk/t2s8.txt
#   (one side) so the 11-16 final only plays the named candidate (~1,344 g instead of 2,688). Rows are NOT scored or
#   read until the final candidate is named (pre-registered rule unchanged). Waits for chain186, then the lab mutex.
while (-not (Test-Path "D:\ai-combat-sdk2\lab\results\r4sx.done")) { Start-Sleep 60 }  # runs after chain186 (mutex is not FIFO)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/r4_test2.jsonl --opps lab/archetypes/test2.txt --seeds lab/_chk/t2s8.txt @bb my_agents/_sweep/r4/c23_dl2dn.yaml *> lab/results/r4t2_base.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4t2_base.done
