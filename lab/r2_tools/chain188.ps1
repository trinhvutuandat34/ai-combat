# R4 combo stage, part 1 (lab/R4_PLAN.md, 11-08 rule v2): fresh BROAD validation of the baseline and the held single
#   changes on lab/archetypes/vbroad.txt (bf2_val / rf2_val / adv2_val / mut2_val + mx4 random mutants, 150, never used
#   in R4) x lab/_chk/vb8.txt (fresh, 2 / cell), one side: c23_dl2dn (base), c24_c3nd, c25_jkdn. Combos follow
#   (chain189) once cycles 26-28 are scored. Waits for chain187, then the lab mutex.
while (-not (Test-Path "D:\ai-combat-sdk2\lab\results\r4t2_base.done")) { Start-Sleep 60 }  # runs after chain187 (mutex is not FIFO)
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "c23_dl2dn", "c24_c3nd", "c25_jkdn" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/vbroad.jsonl --opps lab/archetypes/vbroad.txt --seeds lab/_chk/vb8.txt @bb @c *> lab/results/r4vb1.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4vb1.done
