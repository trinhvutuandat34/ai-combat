# R4 cycle 42 (lab/R4_PLAN.md 11-14 15:40, pre-registered). Waits for the post-selection check (r4psc.done; or
# r4final.done + 2026-11-15 22:00 if chain203 never finishes), then under the lab mutex:
#   1 twin = r4final.py c42cand (the final pick + the c2 delay turn gate, mk_r4 --r4c42); sdk_ex x sx8 + IC panel
#     (sdk_ex x icx16 --both) rows for pick + twin (league skips rows it has)
#   2 V: vbroad6 x c2v16 --fast for pick + twin; r4final.py c42v
#   3 only if V PASS - T (one shot): vbroad7 x c2t16 --fast; r4final.py c42t (PASS before 11-16 21:00 ->
#     my_agents/SUBMIT_r4_final.yaml = twin)
# Log lab/results/r4c42.log ; marker lab/results/r4c42.done
Set-Location "D:\ai-combat-sdk2"
$late = [datetime]"2026-11-15 22:00"
$stop = [datetime]"2026-11-16 10:00"  # 11-14 16:20 (Codex pass 2): absolute deadline; no final pick -> twin None -> marker
while (-not (Test-Path lab/results/r4psc.done) -and -not ((Test-Path lab/results/r4final.done) -and ((Get-Date) -ge $late)) -and ((Get-Date) -lt $stop)) {
    Start-Sleep -Seconds 60
}
# 11-14 16:10 (Codex): bounded mutex wait - a live, stalled owner must not block this chain forever; past 11-16 10:00
# V + T cannot finish before the 21:00 freeze, so cycle 42 is skipped (pick unchanged)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
$wait = [datetime]"2026-11-16 10:00" - (Get-Date)
if ($wait -lt [TimeSpan]::Zero) { $wait = [TimeSpan]::Zero }
$held = $false
try { $held = $labLock.WaitOne($wait) } catch [System.Threading.AbandonedMutexException] { $held = $true }
if (-not $held) {
    "skipped $(Get-Date): lab mutex not acquired by 11-16 10:00 (pick unchanged)" | Out-File -Encoding ascii lab/results/r4c42.log
    "exit 2 skipped" | Out-File -Encoding ascii lab/results/r4c42.done
    exit 2
}
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "8"
$p = { param($n) "my_agents/_sweep/r4/$n.yaml" }
$log = "lab/results/r4c42.log"
$pick = (& $py lab/r2_tools/r4final.py get final).Trim()
$twin = (& $py lab/r2_tools/r4final.py c42cand).Trim()
"start $(Get-Date) pick $pick twin $twin" | Out-File -Encoding ascii $log
$rc = 1
if ($twin -and $twin -ne "None") {
    $c = @((& $p $pick), (& $p $twin))
    & $py lab/league.py --out lab/results/sdk_ex.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/sx8.txt @bb @c *>> lab/results/r4c42_sx.log
    & $py lab/league.py --both --out lab/results/icx.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/icx16.txt @bb @c *>> lab/results/r4c42_sx.log
    & $py lab/league.py --fast --out lab/results/vbroad6.jsonl --opps lab/archetypes/vbroad6.txt --seeds lab/_chk/c2v16.txt @bb @c *> lab/results/r4c42_v.log
    "--- V $(Get-Date)" | Add-Content $log
    & $py lab/r2_tools/r4final.py c42v *>> $log
    if ($LASTEXITCODE -eq 0) {
        & $py lab/league.py --fast --out lab/results/vbroad7.jsonl --opps lab/archetypes/vbroad7.txt --seeds lab/_chk/c2t16.txt @bb @c *> lab/results/r4c42_t.log
        "--- T $(Get-Date)" | Add-Content $log
        & $py lab/r2_tools/r4final.py c42t *>> $log
    }
    $rc = $LASTEXITCODE
}
"done $(Get-Date) exit $rc final $((& $py lab/r2_tools/r4final.py get final).Trim())" | Add-Content $log
$labLock.ReleaseMutex()
"exit $rc" | Out-File -Encoding ascii lab/results/r4c42.done
