# R4 cycle 29 = ideas reused from rejected / held candidates (lab/R4_PLAN.md 11-08 cross-candidate audit,
#   lab/r2_tools/xcand.py), validated ONLY on data independent of where they were found:
#   1 lab battery (lab/r2_tools/battery.py, non-back_to_back regression vs dl2dn): dl2dn, held, cycle-29
#   2 sdk_ex x sx8 (report-only): held + cycle-29 (dl2dn rows from chain186)
#   3 rej4 x rj8 (rejected / held R4 variants as opponents, report-only): dl2dn, held, cycle-29
#   4 vbroad x vb8 (fresh broad validation, rule v2): cycle-29 (dl2dn / c3nd / jkdn rows from chain188)
#   Candidates: lab/_chk/c29_cands.txt, read at run time. Waits for chain188, then the lab mutex.
while (-not (Test-Path "D:\ai-combat-sdk2\lab\results\r4vb1.done")) { Start-Sleep 60 }  # runs after chain188 (mutex is not FIFO)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/r2_tools/mk_r4.py --r4c29 *> lab/results/r4c29_gen.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$new = Get-Content lab/_chk/c29_cands.txt | Where-Object { $_ -and -not $_.StartsWith("#") } | ForEach-Object { $_.Trim() }
$held = "c24_c3nd", "c25_jkdn"
$p = { param($n) "my_agents/_sweep/r4/$n.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
foreach ($n in @("c23_dl2dn") + $held + $new) {
    & $py lab/r2_tools/battery.py (& $p $n) "b340d_$n" --workers 8 *> "lab/results/r4c29_batt_$n.log"
}
$c = ($held + $new) | ForEach-Object { & $p $_ }
& $py lab/league.py --out lab/results/sdk_ex.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/sx8.txt @bb @c *> lab/results/r4c29_sx.log
$c = (@("c23_dl2dn") + $held + $new) | ForEach-Object { & $p $_ }
& $py lab/league.py --out lab/results/rej4.jsonl --opps lab/archetypes/rej4.txt --seeds lab/_chk/rj8.txt @bb @c *> lab/results/r4c29_rej4.log
$c = (@("c23_dl2dn") + $held + $new) | ForEach-Object { & $p $_ }
& $py lab/league.py --out lab/results/vbroad.jsonl --opps lab/archetypes/vbroad.txt --seeds lab/_chk/vb8.txt @bb @c *> lab/results/r4c29_vb.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c29.done
