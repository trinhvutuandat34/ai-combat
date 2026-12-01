# R4 second fresh broad validation (lab/R4_PLAN.md 11-09): lab/archetypes/vbroad2.txt (160 new opponents: bf4_v,
#   rf4_v, adv4_v, mut4_v, mx5) x lab/_chk/vb2s8.txt (fresh, both sides per cell) for c23_dl2dn + lab/_chk/c31_cands.txt
#   (read at run time: c31_jk22 = vbroad-derived hypothesis, plus any cycle-29 survivor for a second independent
#   confirmation). -> lab/results/vbroad2.jsonl. Waits for chain190, then the lab mutex.
while (-not (Test-Path "D:\ai-combat-sdk2\lab\results\r4c30.done")) { Start-Sleep 60 }  # runs after chain190 (mutex is not FIFO)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/r2_tools/mk_r4.py --r4c31 *> lab/results/r4c31_gen.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$new = Get-Content lab/_chk/c31_cands.txt | Where-Object { $_ -and -not $_.StartsWith("#") } | ForEach-Object { $_.Trim() }
$c = (@("c23_dl2dn") + $new) | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/vbroad2.jsonl --opps lab/archetypes/vbroad2.txt --seeds lab/_chk/vb2s8.txt @bb @c *> lab/results/r4vb2.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4vb2.done
