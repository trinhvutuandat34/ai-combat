# R4 loop cycle 18 (lab/R4_PLAN.md, 11-07): c18_yo8c0 (yo8 in start cell c0 only) vs c14_s45fb10.
#   Fresh validation: mx2 (mutate.py seed 1109, 3 children per mx1h parent, never scored) and tt_hard3, both x
#   lab/_chk/c0f8.txt (8 fresh c0 seeds, random 20261109, seed % 4 == 0) --both. c1-c3 trees are identical by construction.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "c14_s45fb10", "c18_yo8c0" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/mx2.jsonl --opps lab/archetypes/mx2.txt --seeds lab/_chk/c0f8.txt --both @bb @c *> lab/results/r4c18_mx2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File -Encoding ascii lab/results/r4c18_mx2.done
& $py lab/league.py --out lab/results/tt_hard3.jsonl --opps lab/archetypes/tt_hard3.txt --seeds lab/_chk/c0f8.txt --both @bb @c *> lab/results/r4c18_hard3.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c18.done
