# R4 FINAL pipeline, mechanical (lab/R4_PLAN.md 11-13 20:40). Waits for chain198 (r4c36.done), then:
#   1 r4final.py select -> primary / mode / fallback (lab/results/r4final_state.json)
#   2 sdk_ex x sx8 + IC-extremes panel (sdk_ex x icx16 --both) for dl2dn, primary, fallback
#   3 waits until 2026-11-16 17:00 KST or lab/results/r4final.go exists (development continues meanwhile)
#   4 test 2 (one shot): mode full -> rulev2.py test2; ni -> r4final.py test2ni; identical -> no run; none -> dl2dn
#   5 pick = primary if IC + test 2 pass, else fallback (c30_c2lo if A, IC-checked) else dl2dn
#     -> my_agents/SUBMIT_r4_final.yaml ; log lab/results/r4final.log ; marker lab/results/r4final.done
Set-Location "D:\ai-combat-sdk2"
while (-not (Test-Path lab/results/r4c36.done)) { Start-Sleep -Seconds 60 }
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "8"
$p = { param($n) "my_agents/_sweep/r4/$n.yaml" }
$log = "lab/results/r4final.log"
& $py lab/r2_tools/r4final.py select *> $log
$prim = (& $py lab/r2_tools/r4final.py get primary).Trim()
$mode = (& $py lab/r2_tools/r4final.py get mode).Trim()
$fb = (& $py lab/r2_tools/r4final.py get fallback).Trim()
$c = @("c23_dl2dn", $prim, $fb) | Select-Object -Unique | ForEach-Object { & $p $_ }
& $py lab/league.py --out lab/results/sdk_ex.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/sx8.txt @bb @c *> lab/results/r4final_sx.log
& $py lab/league.py --both --out lab/results/icx.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/icx16.txt @bb @c *> lab/results/r4icx.log
$labLock.ReleaseMutex()
$go = [datetime]"2026-11-16 17:00"
while (((Get-Date) -lt $go) -and -not (Test-Path lab/results/r4final.go)) { Start-Sleep -Seconds 60 }
# no lab mutex from here: the final run must not queue behind a development chain
"--- go $(Get-Date)" | Add-Content $log
& $py lab/r2_tools/r4final.py ic $prim *>> $log
$ok = ($LASTEXITCODE -eq 0)
if ($ok -and ($mode -eq "full" -or $mode -eq "ni")) {
    & $py lab/league.py --fast --out lab/results/r4_test2.jsonl --opps lab/archetypes/test2.txt --seeds lab/_chk/t2s8.txt @bb (& $p $prim) *> lab/results/r4t2_cand.log
    if ($mode -eq "full") { & $py lab/r2_tools/rulev2.py test2 $prim *>> $log } else { & $py lab/r2_tools/r4final.py test2ni $prim *>> $log }
    $ok = ($LASTEXITCODE -eq 0)
}
$pick = $prim
if ($mode -eq "none") { $pick = "c23_dl2dn" }
elseif (-not $ok) {
    $pick = $fb
    if ($fb -ne "c23_dl2dn") { & $py lab/r2_tools/r4final.py ic $fb *>> $log; if ($LASTEXITCODE -ne 0) { $pick = "c23_dl2dn" } }
}
"--- pick $pick (primary $prim mode $mode ok $ok fallback $fb)" | Add-Content $log
& $py lab/r2_tools/r4final.py finalize $pick *>> $log
"exit $LASTEXITCODE pick $pick" | Out-File -Encoding ascii lab/results/r4final.done
