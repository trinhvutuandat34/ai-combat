# R4 re-ordered queue (lab/R4_PLAN.md 11-09 09:00; replaces chains 189-191, killed mid-run; rows resume by hash):
#   1 cycle 30 slice validation first (user asked for it): c23_dl2dn / c30_c2lo on vbroad x lab/_chk/c2lo12.txt ->
#     lab/results/c2lo.jsonl, then r4c30.done
#   2 resume cycle 29 broad validation: c29_* (lab/_chk/c29_cands.txt) on vbroad x vb8 (battery / sdk_ex / rej4 for
#     cycle 29 already complete) -> r4c29.done
#   3 every cycle-29 candidate that PASSES rule v2 nominate (lab/r2_tools/rulev2.py) is appended to
#     lab/_chk/c31_cands.txt; then vbroad2 x vb2s8 for c23_dl2dn + c31_cands -> r4vb2.done
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "8"
$p = { param($n) "my_agents/_sweep/r4/$n.yaml" }
& $py lab/r2_tools/mk_r4.py --r4c30 *> lab/results/r4c30_gen.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$c = "c23_dl2dn", "c30_c2lo" | ForEach-Object { & $p $_ }
& $py lab/league.py --out lab/results/c2lo.jsonl --opps lab/archetypes/vbroad.txt --seeds lab/_chk/c2lo12.txt @bb @c *> lab/results/r4c30_slice.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c30.done
& $py lab/r2_tools/mk_r4.py --r4c29 *> lab/results/r4c29_gen2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$new = Get-Content lab/_chk/c29_cands.txt | Where-Object { $_ -and -not $_.StartsWith("#") } | ForEach-Object { $_.Trim() }
$c = (@("c23_dl2dn", "c24_c3nd", "c25_jkdn") + $new) | ForEach-Object { & $p $_ }
& $py lab/league.py --out lab/results/vbroad.jsonl --opps lab/archetypes/vbroad.txt --seeds lab/_chk/vb8.txt @bb @c *> lab/results/r4c29_vb.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c29.done
foreach ($n in $new) {
    & $py lab/r2_tools/rulev2.py nominate $n *> "lab/results/r4c29_rule_$n.log"
    if ($LASTEXITCODE -eq 0) { Add-Content -Encoding ascii lab/_chk/c31_cands.txt $n }
}
& $py lab/r2_tools/mk_r4.py --r4c31 *> lab/results/r4c31_gen.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$new2 = Get-Content lab/_chk/c31_cands.txt | Where-Object { $_ -and -not $_.StartsWith("#") } | ForEach-Object { $_.Trim() }
$c = (@("c23_dl2dn") + $new2) | ForEach-Object { & $p $_ }
& $py lab/league.py --out lab/results/vbroad2.jsonl --opps lab/archetypes/vbroad2.txt --seeds lab/_chk/vb2s8.txt @bb @c *> lab/results/r4vb2.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4vb2.done
