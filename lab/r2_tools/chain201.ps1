# R4 cycle 40 (lab/R4_PLAN.md 11-13 23:50, pre-registered). Waits for chain200's select + sdk_ex + IC step
# (r4final_sel.done), then under the lab mutex:
#   1 vbroad4 x vb4c0_16 (league --fast) for c23_dl2dn / c36_tdo / c40_tdv -> lab/results/vbroad4.jsonl
#   2 sdk_ex x sx8 for c40_tdv
#   3 r4final.py tdv (adopt c40 in the B role / B replication; no change after go-time) -> lab/results/r4c40.log
#   4 sdk_ex + IC-panel rows for the (possibly new) primary / fallback ; marker lab/results/r4c40.done
# Every step is skipped once go-time (2026-11-16 17:00 or lab/results/r4final.go) has passed.
Set-Location "D:\ai-combat-sdk2"
while (-not (Test-Path lab/results/r4final_sel.done)) { Start-Sleep -Seconds 60 }
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "8"
$p = { param($n) "my_agents/_sweep/r4/$n.yaml" }
$late = { ((Get-Date) -ge [datetime]"2026-11-16 17:00") -or (Test-Path lab/results/r4final.go) }
$log = "lab/results/r4c40.log"
"start $(Get-Date)" | Out-File -Encoding ascii $log
if (-not (& $late)) {
    $c = "c23_dl2dn", "c36_tdo", "c40_tdv" | ForEach-Object { & $p $_ }
    & $py lab/league.py --fast --out lab/results/vbroad4.jsonl --opps lab/archetypes/vbroad4.txt --seeds lab/_chk/vb4c0_16.txt @bb @c *> lab/results/r4c40_vb4.log
}
if (-not (& $late)) {
    & $py lab/league.py --out lab/results/sdk_ex.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/sx8.txt @bb (& $p "c40_tdv") *> lab/results/r4c40_sx.log
    & $py lab/r2_tools/r4final.py tdv *>> $log
}
if (-not (& $late)) {
    $prim = (& $py lab/r2_tools/r4final.py get primary).Trim()
    $fb = (& $py lab/r2_tools/r4final.py get fallback).Trim()
    $c = @("c23_dl2dn", $prim, $fb) | Select-Object -Unique | ForEach-Object { & $p $_ }
    & $py lab/league.py --out lab/results/sdk_ex.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/sx8.txt @bb @c *>> lab/results/r4c40_sx.log
    & $py lab/league.py --both --out lab/results/icx.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/icx16.txt @bb @c *>> lab/results/r4c40_icx.log
}
"done $(Get-Date)" | Add-Content $log
$labLock.ReleaseMutex()
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c40.done
# 11-14 05:45 re-plan: go-time = end of cycle 40 (test 2 ~1.5 days before the freeze)
"go after cycle 40 $(Get-Date)" | Out-File -Encoding ascii lab/results/r4final.go
