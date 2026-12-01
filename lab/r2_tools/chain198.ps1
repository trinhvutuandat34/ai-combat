# R4 cycles 36 / 37 + c30 replication (lab/R4_PLAN.md 11-13 19:45 + 20:05, pre-registered). --fast = no ACMI / scan.
#   1 sdk_ex x sx8 (scan kept): c36_tdo, c37_hj  (v2s (c1) / (d))
#   2 c36 c0 slice: vbroad3 x vb3c0_12 for c23_dl2dn / c36_tdo -> lab/results/vbroad3.jsonl
#   3 c37 nominate: vbroad3 x vb3s16 for c23_dl2dn / c37_hj -> lab/results/vbroad3.jsonl (c0 dl2dn rows resume)
#   4 c30 replication: vb3_40 x c2lo36 for c23_dl2dn / c30_c2lo -> lab/results/c2lo36.jsonl
#   5 lab battery for c37_hj (pm_yoyo / jink edit the non-b2b tree) -> r4c37_batt.log ; done marker r4c36.done
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "8"
$p = { param($n) "my_agents/_sweep/r4/$n.yaml" }
$c = "c23_dl2dn", "c36_tdo", "c37_hj" | ForEach-Object { & $p $_ }
& $py lab/league.py --out lab/results/sdk_ex.jsonl --opps lab/archetypes/sdk_ex.txt --seeds lab/_chk/sx8.txt @bb @c *> lab/results/r4c36_sx.log
$c = "c23_dl2dn", "c36_tdo" | ForEach-Object { & $p $_ }
& $py lab/league.py --fast --out lab/results/vbroad3.jsonl --opps lab/archetypes/vbroad3.txt --seeds lab/_chk/vb3c0_12.txt @bb @c *> lab/results/r4c36_c0.log
"step2 exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c36s.done
$c = "c23_dl2dn", "c37_hj" | ForEach-Object { & $p $_ }
& $py lab/league.py --fast --out lab/results/vbroad3.jsonl --opps lab/archetypes/vbroad3.txt --seeds lab/_chk/vb3s16.txt @bb @c *> lab/results/r4c37_vb3.log
"step3 exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c37s.done
$c = "c23_dl2dn", "c30_c2lo" | ForEach-Object { & $p $_ }
& $py lab/league.py --fast --out lab/results/c2lo36.jsonl --opps lab/archetypes/vb3_40.txt --seeds lab/_chk/c2lo36.txt @bb @c *> lab/results/r4c30r.log
"step4 exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c30r.done
& $py lab/r2_tools/battery.py (& $p "c37_hj") "b340d_c37_hj" --workers 8 *> lab/results/r4c37_batt.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c36.done
