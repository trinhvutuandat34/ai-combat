# R4 held-out gauntlet (lab/R4_PLAN.md, 11-06, cycle 14 candidate): one shot, fail-closed, c14fb (c14_s45fb10) scrim bytes vs ApexV23
#   b2b_vlad x b2b_val8, then b2b_gate x b2b_test8, then tt_test x b2b_test8 --both (lab/r2_tools/r4_heldout.py)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/r2_tools/r4_heldout.py my_agents/scrim_r4/r4_c14fb.yaml *> lab/results/r4h.log
"exit $LASTEXITCODE" | Out-File lab/results/r4h.done
