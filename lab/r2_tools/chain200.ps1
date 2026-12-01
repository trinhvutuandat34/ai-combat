# R4 FINAL pipeline, mechanical (lab/R4_PLAN.md 11-13 20:40 + 23:50). Replaces chain199, which cached primary / mode
# at select time. Waits for chain198 (r4c36.done), then:
#   1 r4final.py select -> primary / mode / fallback (lab/results/r4final_state.json)
#   2 sdk_ex x sx8 + IC-extremes panel (sdk_ex x icx16 --both) for dl2dn, primary, fallback; marker r4final_sel.done
#   3 waits until 2026-11-16 17:00 KST or lab/results/r4final.go exists (development continues meanwhile; chain201
#     cycle 40 may change the primary through r4final.py tdv before go-time)
#   4 RE-READS the state; resumes sdk_ex / IC rows for the current primary / fallback (league skips rows it has)
#   5 test 2 (one shot): mode full -> rulev2.py test2; ni -> r4final.py test2ni; identical -> no run; none -> dl2dn
#   6 pick = primary if IC + test 2 pass, else fallback (IC-checked) else dl2dn
#     -> my_agents/SUBMIT_r4_final.yaml ; log lab/results/r4final.log ; marker lab/results/r4final.done
Set-Location "D:\ai-combat-sdk2"
# 11-14 05:45: waits for chain202 (v3.13.0 re-run) instead of chain198 (old engine, stopped)
while (-not (Test-Path lab/results/r4v313_dev.done)) { Start-Sleep -Seconds 60 }
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "8"
$p = { param($n) "my_agents/_sweep/r4/$n.yaml" }
$log = "lab/results/r4final.log"
$st = { $script:prim = (& $py lab/r2_tools/r4final.py get primary).Trim()
        $script:mode = (& $py lab/r2_tools/r4final.py get mode).Trim()
        $script:fb = (& $py lab/r2_tools/r4final.py get fallback).Trim()
        $script:fx = (& $py lab/r2_tools/r4final.py get fx).Trim()
        $script:c = @("c23_dl2dn", $script:prim, $script:fb, $script:fx) | Where-Object { $_ -and $_ -ne "None" } |
            Select-Object -Unique | ForEach-Object { & $p $_ } }
$rows = { & $py lab/league.py --out lab/results/sdk_ex.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/sx8.txt @bb @c *>> lab/results/r4final_sx.log
          & $py lab/league.py --both --out lab/results/icx.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/icx16.txt @bb @c *>> lab/results/r4icx.log }
& $py lab/r2_tools/r4final.py select *> $log
. $st
. $rows
$labLock.ReleaseMutex()
"select done $(Get-Date)" | Out-File -Encoding ascii lab/results/r4final_sel.done
$go = [datetime]"2026-11-16 17:00"
while (((Get-Date) -lt $go) -and -not (Test-Path lab/results/r4final.go)) { Start-Sleep -Seconds 60 }
"--- go $(Get-Date)" | Add-Content $log
# a development chain should be done by now; wait for it at most 30 min, then go on regardless (the final run must not
# queue behind development)
$held = $false
try { $held = $labLock.WaitOne([TimeSpan]::FromMinutes(30)) } catch [System.Threading.AbandonedMutexException] { $held = $true }
. $st
"--- state at go: primary $prim mode $mode fallback $fb (mutex held $held)" | Add-Content $log
. $rows
& $py lab/r2_tools/r4final.py ic $prim *>> $log
$ok = ($LASTEXITCODE -eq 0)
if ($ok -and ($mode -eq "full" -or $mode -eq "ni")) {
    & $py lab/league.py --fast --out lab/results/r4_test2.jsonl --opps lab/archetypes/test2.txt --seeds lab/_chk/t2s8.txt @bb (& $p "c23_dl2dn") (& $p $prim) *> lab/results/r4t2_cand.log
    if ($mode -eq "full") { & $py lab/r2_tools/rulev2.py test2 $prim *>> $log } else { & $py lab/r2_tools/r4final.py test2ni $prim *>> $log }
    $ok = ($LASTEXITCODE -eq 0)
}
$pick = $prim
if ($mode -eq "none") { $pick = "c23_dl2dn" }
elseif (-not $ok) {
    $pick = $null
    # ladder step 2 (lab/R4_PLAN.md 11-14 05:55): full-form bundle failed and B passed -> fix-only variant, IC panel +
    # test 2 non-inferiority form (same test-2 games, its own candidate rows)
    if ($mode -eq "full" -and $fx -and $fx -ne "None" -and $fx -ne $prim) {
        "--- ladder: fix-only $fx" | Add-Content $log
        & $py lab/r2_tools/r4final.py ic $fx *>> $log
        if ($LASTEXITCODE -eq 0) {
            & $py lab/league.py --fast --out lab/results/r4_test2.jsonl --opps lab/archetypes/test2.txt --seeds lab/_chk/t2s8.txt @bb (& $p "c23_dl2dn") (& $p $fx) *> lab/results/r4t2_fx.log
            & $py lab/r2_tools/r4final.py test2ni $fx *>> $log
            if ($LASTEXITCODE -eq 0) { $pick = $fx }
        }
    }
    if (-not $pick) {
        $pick = $fb
        if ($fb -ne "c23_dl2dn") { & $py lab/r2_tools/r4final.py ic $fb *>> $log; if ($LASTEXITCODE -ne 0) { $pick = "c23_dl2dn" } }
    }
}
"--- pick $pick (primary $prim mode $mode ok $ok fx $fx fallback $fb)" | Add-Content $log
& $py lab/r2_tools/r4final.py finalize $pick *>> $log
"exit $LASTEXITCODE pick $pick" | Out-File -Encoding ascii lab/results/r4final.done
if ($held) { $labLock.ReleaseMutex() }
