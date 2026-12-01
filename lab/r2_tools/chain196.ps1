# R4 queue re-ordered 11-09 13:55 (lab/R4_PLAN.md; replaces chain192, killed mid c30 slice; rows resume by hash):
#   1 resume the c30 slice (vbroad x c2lo12, c23_dl2dn / c30_c2lo) -> r4c30.done
#   2 wait for chain195's cycle-32 pick (lab/_chk/c32_pick.txt) or its failure marker
#   3 vbroad2 x vb2s8: c23_dl2dn + lab/_chk/c31_cands.txt (c31_jk22, c32_<pick>, c34_fix<ft>) -> r4vb2.done
#   4 bug hunt: c23_dl2dn + c34_fix<ft> on lab/archetypes/bh8 x lab/_chk/bh192 (fresh) -> lab/results/bh.jsonl -> r4bh.done
#   5 cycle 29 last (expected ~0): c29_* on vbroad x vb8 resume -> r4c29.done; rulev2 nominate -> lab/_chk/c29_surv.txt
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "8"
$p = { param($n) "my_agents/_sweep/r4/$n.yaml" }
$c = "c23_dl2dn", "c30_c2lo" | ForEach-Object { & $p $_ }
& $py lab/league.py --out lab/results/c2lo.jsonl --opps lab/archetypes/vbroad.txt --seeds lab/_chk/c2lo12.txt @bb @c *> lab/results/r4c30_slice2.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c30.done
while (-not ((Test-Path lab/_chk/c32_pick.txt) -or (Test-Path lab/results/r4c34s.done))) { Start-Sleep -Seconds 60 }
$new2 = Get-Content lab/_chk/c31_cands.txt | Where-Object { $_ -and -not $_.StartsWith("#") } | ForEach-Object { $_.Trim() }
$c = (@("c23_dl2dn") + $new2) | ForEach-Object { & $p $_ }
& $py lab/league.py --out lab/results/vbroad2.jsonl --opps lab/archetypes/vbroad2.txt --seeds lab/_chk/vb2s8.txt @bb @c *> lab/results/r4vb2.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4vb2.done
if (Test-Path lab/_chk/c32_pick.txt) {
    $fix = "c34_fix" + (Get-Content lab/_chk/c32_pick.txt).Trim().Substring(2)
    $c = "c23_dl2dn", $fix | ForEach-Object { & $p $_ }
    & $py lab/league.py --out lab/results/bh.jsonl --opps lab/archetypes/bh8.txt --seeds lab/_chk/bh192.txt @bb @c *> lab/results/r4bh.log
    "exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4bh.done
}
$new = Get-Content lab/_chk/c29_cands.txt | Where-Object { $_ -and -not $_.StartsWith("#") } | ForEach-Object { $_.Trim() }
$c = (@("c23_dl2dn", "c24_c3nd", "c25_jkdn") + $new) | ForEach-Object { & $p $_ }
& $py lab/league.py --out lab/results/vbroad.jsonl --opps lab/archetypes/vbroad.txt --seeds lab/_chk/vb8.txt @bb @c *> lab/results/r4c29_vb.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c29.done
foreach ($n in $new) {
    & $py lab/r2_tools/rulev2.py nominate $n *> "lab/results/r4c29_rule_$n.log"
    if ($LASTEXITCODE -eq 0) { Add-Content -Encoding ascii lab/_chk/c29_surv.txt $n }
}
