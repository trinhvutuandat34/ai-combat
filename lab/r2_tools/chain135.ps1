# ENERGY (max thrust after the first merge) + RE-ENTRY tracking candidates on the HARD screen (V23 branch rows exist).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$r4 = "my_agents/_sweep/r4"
$c = "$r4/bfc_oc_lo_hs.yaml", "$r4/en_rd.yaml", "$r4/en_rd_oc.yaml", "$r4/en_rd_ld.yaml", "$r4/en_rd_l05.yaml", "$r4/rs_pure.yaml", "$r4/rs_lead.yaml", "$r4/rs_drop.yaml"
& $py lab/league.py --out lab/results/bf_hard.jsonl --opps lab/archetypes/hard_scr.txt --seeds lab/seeds/bf_dev6.txt --both --scenario butterfly --workers 8 --fast @c *> lab/results/enrs_hard.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/enrs_hard.done
$labLock.ReleaseMutex()
