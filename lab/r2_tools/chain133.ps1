# turn-in altitude sweep on the HARD screen (real scrim 10-26 window telemetry: below the foe we pull 2-4 G through the
# gun window and hold ATA ~3 deg, the foe above holds ~1 deg): hard_scr x bf_dev6, both sides (V23 branch rows exist).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$r4 = "my_agents/_sweep/r4"
$c = "$r4/bfc_oc_lo_hs.yaml", "$r4/ti_m750.yaml", "$r4/ti_0.yaml", "$r4/ti_p750.yaml", "$r4/ti_p1500.yaml", "$r4/ti_r9k.yaml"
& $py lab/league.py --out lab/results/bf_hard.jsonl --opps lab/archetypes/hard_scr.txt --seeds lab/seeds/bf_dev6.txt --both --scenario butterfly --workers 8 --fast @c *> lab/results/ti_hard.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/ti_hard.done
$labLock.ReleaseMutex()
