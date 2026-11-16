# R4 (lab/R4_PLAN.md, 11-08; no back_to_back scrims available): report-only sanity check vs SDK sample agents +
#   battery stand-ins (proxy for teams built from the starter kit): c14_s45fb10 / c23_dl2dn on lab/archetypes/sdk_ex
#   x lab/_chk/sx8.txt (fresh, 2 / cell), one side. The final candidate is added later (rows resume by hash).
while (-not (Test-Path "D:\ai-combat-sdk2\lab\results\r4c28.done")) { Start-Sleep 60 }  # runs after chain185 (mutex is not FIFO)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "c14_s45fb10", "c23_dl2dn" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/sdk_ex.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/sx8.txt @bb @c *> lab/results/r4sx_sdk.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4sx.done
