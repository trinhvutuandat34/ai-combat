# R4 post-selection check (lab/R4_PLAN.md 11-14 06:02, pre-registered). Waits for the final pick (r4final.done),
# then under the lab mutex: vbroad5 x vb5s16 (fresh, all cells, v3.13.0) --fast for dl2dn + the pick, per-cell /
# per-pool report (v2s), r4final.py psc (guard: pick clearly worse -> dl2dn). Log lab/results/r4psc.log.
Set-Location "D:\ai-combat-sdk2"
while (-not (Test-Path lab/results/r4final.done)) { Start-Sleep -Seconds 60 }
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "8"
$p = { param($n) "my_agents/_sweep/r4/$n.yaml" }
$log = "lab/results/r4psc.log"
$pick = (& $py lab/r2_tools/r4final.py get final).Trim()
"start $(Get-Date) pick $pick" | Out-File -Encoding ascii $log
# 11-14 15:20: outer @() keeps a single path an array (PS 5.1 splats a scalar string per character)
$c = @(@("c23_dl2dn", $pick) | Where-Object { $_ -and $_ -ne "None" } | Select-Object -Unique | ForEach-Object { & $p $_ })
& $py lab/league.py --fast --out lab/results/vbroad5.jsonl --opps lab/archetypes/vbroad5.txt --seeds lab/_chk/vb5s16.txt @bb @c *> lab/results/r4psc_vb5.log
if ($pick -ne "c23_dl2dn" -and $pick -ne "None") {
    & $py lab/r2_tools/v2s.py lab/results/vbroad5.jsonl lab/archetypes/vbroad5.txt $pick *>> $log
    & $py lab/r2_tools/r4final.py psc *>> $log
}
"done $(Get-Date)" | Add-Content $log
$labLock.ReleaseMutex()
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4psc.done
