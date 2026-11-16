# S3 (follow-down in a vertical split) lab tests: mechanism (split_dev) for V23 branch / c4_once / S3 x2, regression on
# funnel (S3 x2) and hard ladder (c4_once, S3 x2). Funnel seeds. Then restart the evolution watchdog.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$s = "my_agents/_sweep/r4"
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/split_dev.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 "$s/bfc_oc_lo_hs.yaml" "$s/c4_once.yaml" "$s/sc_s3_fd3000.yaml" "$s/sc_s3_fd1500.yaml" *> lab/results/sc_s3_split.log
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 "$s/sc_s3_fd3000.yaml" "$s/sc_s3_fd1500.yaml" *> lab/results/sc_s3_fun.log
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_hard5.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 "$s/c4_once.yaml" "$s/sc_s3_fd3000.yaml" "$s/sc_s3_fd1500.yaml" *> lab/results/sc_s3_hard.log
"done" | Out-File lab/results/sc_s3.done
$labLock.ReleaseMutex()
Remove-Item lab/evo/STOP -ErrorAction SilentlyContinue
Start-Process powershell -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','D:\ai-combat-sdk2\lab\r2_tools\evo_watchdog.ps1' -WindowStyle Hidden
