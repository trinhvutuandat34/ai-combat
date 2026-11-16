# R4 cycle 43 (lab/R4_PLAN.md 11-14 19:00, pre-registered). Waits for cycle 42 (r4c42.done; absolute stop
# 2026-11-16 11:00 - later the 10,600-game test cannot finish before the 21:00 freeze), then under the lab mutex:
#   1 twin = r4final.py c43cand (the final pick + the c0 tdf gate, mk_r4 --r4c43; none for dl2dn / c30_c2lo picks);
#     sdk_ex x sx8 + IC panel (sdk_ex x icx16 --both) rows for pick + twin (league skips rows it has)
#   2 single-stage test (one shot): vbroad8 x c0x16 --fast for pick + twin; r4final.py c43 (PASS before
#     11-16 21:00 -> my_agents/SUBMIT_r4_final.yaml = twin)
# Log lab/results/r4c43.log ; marker lab/results/r4c43.done
Set-Location "D:\ai-combat-sdk2"
$stop = [datetime]"2026-11-16 11:00"
while (-not (Test-Path lab/results/r4c42.done) -and ((Get-Date) -lt $stop)) {
    Start-Sleep -Seconds 60
}
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
$wait = $stop - (Get-Date)
if ($wait -lt [TimeSpan]::Zero) { $wait = [TimeSpan]::Zero }
$held = $false
try { $held = $labLock.WaitOne($wait) } catch [System.Threading.AbandonedMutexException] { $held = $true }
if (-not $held) {
    "skipped $(Get-Date): lab mutex not acquired by 11-16 11:00 (pick unchanged)" | Out-File -Encoding ascii lab/results/r4c43.log
    "exit 2 skipped" | Out-File -Encoding ascii lab/results/r4c43.done
    exit 2
}
# 11-14 19:10 (Codex): WaitOne(0) succeeds on a free mutex past the stop, so re-check both start conditions under it
if (-not (Test-Path lab/results/r4c42.done) -or ((Get-Date) -ge $stop)) {
    "skipped $(Get-Date): cycle 42 not done or past 11-16 11:00 (pick unchanged)" | Out-File -Encoding ascii lab/results/r4c43.log
    $labLock.ReleaseMutex()
    "exit 2 skipped" | Out-File -Encoding ascii lab/results/r4c43.done
    exit 2
}
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "8"
$p = { param($n) "my_agents/_sweep/r4/$n.yaml" }
$log = "lab/results/r4c43.log"
$pick = "$(& $py lab/r2_tools/r4final.py get final)".Trim()
$twin = "$(& $py lab/r2_tools/r4final.py c43cand)".Trim()
"start $(Get-Date) pick $pick twin $twin" | Out-File -Encoding ascii $log
$rc = 1
if ($twin -and $twin -ne "None") {
    $c = @((& $p $pick), (& $p $twin))
    & $py lab/league.py --out lab/results/sdk_ex.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/sx8.txt @bb @c *>> lab/results/r4c43_sx.log
    & $py lab/league.py --both --out lab/results/icx.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/icx16.txt @bb @c *>> lab/results/r4c43_sx.log
    & $py lab/league.py --fast --out lab/results/vbroad8.jsonl --opps lab/archetypes/vbroad8.txt --seeds lab/_chk/c0x16.txt @bb @c *> lab/results/r4c43_t.log
    "--- test $(Get-Date)" | Add-Content $log
    & $py lab/r2_tools/r4final.py c43 *>> $log
    $rc = $LASTEXITCODE
}
"done $(Get-Date) exit $rc final $("$(& $py lab/r2_tools/r4final.py get final)".Trim())" | Add-Content $log
$labLock.ReleaseMutex()
"exit $rc" | Out-File -Encoding ascii lab/results/r4c43.done
