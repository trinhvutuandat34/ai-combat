# R4 re-run on the competition engine SDK v3.13.0 (lab/R4_PLAN.md 11-14 05:45, pre-registered). Lab mutex held:
#   1 sdk_ex x sx8 for dl2dn / c30_c2lo / c36_tdo / c37_hj / c40_tdv              -> lab/results/sdk_ex.jsonl
#   2 B: vbroad3 x vb3c0_12 --fast for dl2dn / c36_tdo                              -> lab/results/vbroad3.jsonl
#   3 C: vbroad3 x vb3s16 --fast for dl2dn / c37_hj (dl2dn c0 rows resume)          -> lab/results/vbroad3.jsonl
#   4 A: vb3_40 x c2lo36 --fast for dl2dn / c30_c2lo                                -> lab/results/c2lo36.jsonl
#   5 lab battery c37_hj + c23_dl2dn (tag b340d_<agent>; battcheck checks the engine) -> lab/results/b340d_*.json
#   6 test-2 BASE rows, dl2dn only (blind)                                          -> lab/results/r4_test2.jsonl
# marker lab/results/r4v313_dev.done (chain200 waits for it)
Set-Location "D:\ai-combat-sdk2"
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "8"
$p = { param($n) "my_agents/_sweep/r4/$n.yaml" }
$log = "lab/results/r4v313.log"
"start $(Get-Date)" | Out-File -Encoding ascii $log
$c = "c23_dl2dn", "c30_c2lo", "c36_tdo", "c37_hj", "c40_tdv" | ForEach-Object { & $p $_ }
& $py lab/league.py --out lab/results/sdk_ex.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/sx8.txt @bb @c *> lab/results/r4v313_sx.log
"step1 exit $LASTEXITCODE $(Get-Date)" | Add-Content $log
$c = "c23_dl2dn", "c36_tdo" | ForEach-Object { & $p $_ }
& $py lab/league.py --fast --out lab/results/vbroad3.jsonl --opps lab/archetypes/vbroad3.txt --seeds lab/_chk/vb3c0_12.txt @bb @c *> lab/results/r4v313_B.log
"step2 exit $LASTEXITCODE $(Get-Date)" | Add-Content $log
$c = "c23_dl2dn", "c37_hj" | ForEach-Object { & $p $_ }
& $py lab/league.py --fast --out lab/results/vbroad3.jsonl --opps lab/archetypes/vbroad3.txt --seeds lab/_chk/vb3s16.txt @bb @c *> lab/results/r4v313_C.log
"step3 exit $LASTEXITCODE $(Get-Date)" | Add-Content $log
$c = "c23_dl2dn", "c30_c2lo" | ForEach-Object { & $p $_ }
& $py lab/league.py --fast --out lab/results/c2lo36.jsonl --opps lab/archetypes/vb3_40.txt --seeds lab/_chk/c2lo36.txt @bb @c *> lab/results/r4v313_A.log
"step4 exit $LASTEXITCODE $(Get-Date)" | Add-Content $log
foreach ($n in "c37_hj", "c23_dl2dn") {
    & $py lab/r2_tools/battery.py (& $p $n) "b340d_$n" --workers 8 *>> lab/results/r4v313_batt.log
    "step5 $n exit $LASTEXITCODE $(Get-Date)" | Add-Content $log
}
& $py lab/league.py --fast --out lab/results/r4_test2.jsonl --opps lab/archetypes/test2.txt --seeds lab/_chk/t2s8.txt @bb (& $p "c23_dl2dn") *> lab/results/r4v313_t2base.log
"step6 exit $LASTEXITCODE $(Get-Date)" | Add-Content $log
$labLock.ReleaseMutex()
"done $(Get-Date)" | Out-File -Encoding ascii lab/results/r4v313_dev.done
