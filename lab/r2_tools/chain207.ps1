# R4 cycle 45 (lab/R4_PLAN.md 11-15, pre-registered): blind check of whatever cycles 42 / 44 adopted. Waits for
# cycle 44 (r4c44.done; absolute stop 2026-11-16 12:00), then under the lab mutex:
#   final pick dl2dn -> nothing to check
#   1 test3 x c2s45 --fast for dl2dn + the pick; r4final.py c45 (per-band non-inferiority vs dl2dn;
#     FAIL -> dl2dn, or exit 3 = test the c44-only fallback)
#   2 only after exit 3 and only if it can start before 11-16 16:30: c44_dl rows on sdk_ex x sx8, IC panel
#     (icx16 --both), boundary panel (c2b8) and test3 x c2s45; r4final.py c45fb (PASS -> c44_dl, else dl2dn)
# Log lab/results/r4c45.log ; marker lab/results/r4c45.done
Set-Location "D:\ai-combat-sdk2"
$stop = [datetime]"2026-11-16 12:00"
$stop2 = [datetime]"2026-11-16 16:30"
while (-not (Test-Path lab/results/r4c44.done) -and ((Get-Date) -lt $stop)) {
    Start-Sleep -Seconds 60
}
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
$wait = $stop - (Get-Date)
if ($wait -lt [TimeSpan]::Zero) { $wait = [TimeSpan]::Zero }
$held = $false
try { $held = $labLock.WaitOne($wait) } catch [System.Threading.AbandonedMutexException] { $held = $true }
if (-not $held) {
    "skipped $(Get-Date): lab mutex not acquired by 11-16 12:00 (pick unchanged)" | Out-File -Encoding ascii lab/results/r4c45.log
    "exit 2 skipped" | Out-File -Encoding ascii lab/results/r4c45.done
    exit 2
}
if (-not (Test-Path lab/results/r4c44.done) -or ((Get-Date) -ge $stop)) {
    "skipped $(Get-Date): cycle 44 not done or past 11-16 12:00 (pick unchanged)" | Out-File -Encoding ascii lab/results/r4c45.log
    $labLock.ReleaseMutex()
    "exit 2 skipped" | Out-File -Encoding ascii lab/results/r4c45.done
    exit 2
}
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "8"
$p = { param($n) "my_agents/_sweep/r4/$n.yaml" }
$log = "lab/results/r4c45.log"
$pick = "$(& $py lab/r2_tools/r4final.py get final)".Trim()
"start $(Get-Date) pick $pick" | Out-File -Encoding ascii $log
$rc = 0
if ($pick -and $pick -ne "None" -and $pick -ne "c23_dl2dn") {
    $c = @((& $p "c23_dl2dn"), (& $p $pick))
    & $py lab/league.py --fast --out lab/results/test3.jsonl --opps lab/archetypes/test3.txt --seeds lab/_chk/c2s45.txt @bb @c *> lab/results/r4c45_t.log
    "--- stage 1 $(Get-Date)" | Add-Content $log
    & $py lab/r2_tools/r4final.py c45 *>> $log
    $rc = $LASTEXITCODE
    if ($rc -eq 3) {
        if ((Get-Date) -lt $stop2) {
            # dl2dn too: its c2b rows exist only if chain206 ran it (league skips rows it already has)
            $f = @((& $p "c23_dl2dn"), (& $p "c44_dl"))
            & $py lab/league.py --out lab/results/sdk_ex.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/sx8.txt @bb @f *>> lab/results/r4c45_sx.log
            & $py lab/league.py --both --out lab/results/icx.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/icx16.txt @bb @f *>> lab/results/r4c45_sx.log
            & $py lab/league.py --fast --out lab/results/c2b.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/c2b8.txt @bb @f *>> lab/results/r4c45_sx.log
            & $py lab/league.py --fast --out lab/results/test3.jsonl --opps lab/archetypes/test3.txt --seeds lab/_chk/c2s45.txt @bb @f *>> lab/results/r4c45_t.log
        } else {
            "--- stage 2 games skipped $(Get-Date): past 11-16 16:30 (c45fb sees a short set -> dl2dn)" | Add-Content $log
        }
        "--- stage 2 $(Get-Date)" | Add-Content $log
        & $py lab/r2_tools/r4final.py c45fb *>> $log
        $rc = $LASTEXITCODE
    }
}
"done $(Get-Date) exit $rc final $("$(& $py lab/r2_tools/r4final.py get final)".Trim())" | Add-Content $log
$labLock.ReleaseMutex()
"exit $rc" | Out-File -Encoding ascii lab/results/r4c45.done
