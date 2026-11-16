# rule v2s for cycle 32 + the fix bundle (lab/R4_PLAN.md 11-09 10:15). After the c32 vbroad screen (r4c32.done):
#   1 pick ll40 / ll45 (c32pick.py: higher pooled d, ties ll40) -> lab/_chk/c32_pick.txt; generate bundle c34_fix<ft>
#   2 append c32_<pick> + c34_fix<ft> to lab/_chk/c31_cands.txt (vbroad2 non-inferiority in chain192 step 3) - only
#     if chain192 has not reached step 3 (no r4c29.done), else stop for manual handling
#   3 c32 slice: vbroad x lab/_chk/lc12.txt for c23_dl2dn, c32_<pick>, c34_fix<ft> -> lab/results/lc12.jsonl
#   4 after the c30 slice (r4c30.done): bundle on vbroad x c2lo12 -> lab/results/c2lo.jsonl -> r4c34s.done
# Parallel to chain192, no lab mutex (separate files; step 4 waits for chain192 to finish writing c2lo.jsonl).
Set-Location "D:\ai-combat-sdk2"
while (-not (Test-Path lab/results/r4c32.done)) { Start-Sleep -Seconds 60 }
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "8"
$p = { param($n) "my_agents/_sweep/r4/$n.yaml" }
$pick = (& $py lab/r2_tools/c32pick.py 2> lab/results/r4c32_pick.log).Trim()
if ($pick -ne "ll40" -and $pick -ne "ll45") { "exit pick" | Out-File -Encoding ascii lab/results/r4c34s.done; exit 1 }
$pick | Out-File -Encoding ascii lab/_chk/c32_pick.txt
$fix = "c34_fix" + $pick.Substring(2)
& $py lab/r2_tools/mk_r4.py --r4c34 $pick *> lab/results/r4c34_gen.log
if ($LASTEXITCODE -ne 0) { "exit gen" | Out-File -Encoding ascii lab/results/r4c34s.done; exit 1 }
if (Test-Path lab/results/r4c29.done) { "exit late: chain192 past step 2, add $pick / $fix to vbroad2 by hand" | Out-File -Encoding ascii lab/results/r4c34s.done; exit 1 }
Add-Content -Encoding ascii lab/_chk/c31_cands.txt "c32_$pick"
Add-Content -Encoding ascii lab/_chk/c31_cands.txt $fix
$c = "c23_dl2dn", "c32_$pick", $fix | ForEach-Object { & $p $_ }
& $py lab/league.py --out lab/results/lc12.jsonl --opps lab/archetypes/vbroad.txt --seeds lab/_chk/lc12.txt @bb @c *> lab/results/r4c32_slice.log
while (-not (Test-Path lab/results/r4c30.done)) { Start-Sleep -Seconds 60 }
$c = "c23_dl2dn", $fix | ForEach-Object { & $p $_ }
& $py lab/league.py --out lab/results/c2lo.jsonl --opps lab/archetypes/vbroad.txt --seeds lab/_chk/c2lo12.txt @bb @c *> lab/results/r4c34_c2lo.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c34s.done
