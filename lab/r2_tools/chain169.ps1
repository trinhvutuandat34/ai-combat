# R4 loop cycle 15b (lab/R4_PLAN.md, 11-07): evolved pool mx1 (mutate.py doctrine children of hx2, seed 1107):
#   c14_s45fb10 x dev4d -> pick_hard k 16 -> mx1h; then c14 / c15_fk350 / c15_fk360 x mx1h x dev4e --both (seeds
#   unseen by the pick).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/mx1.jsonl --opps lab/archetypes/mx1.txt --seeds lab/_chk/dev4d.txt @bb my_agents/_sweep/r4/c14_s45fb10.yaml *> lab/results/r4c15_mx1.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/r2_tools/pick_hard.py lab/results/mx1.jsonl --opps lab/archetypes/mx1.txt --cand c14_s45fb10 --k 16 --out lab/archetypes/mx1h.txt *> lab/results/r4c15_pick.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/r4c15_mx1.done
$c = "c14_s45fb10", "c15_fk350", "c15_fk360" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
& $py lab/league.py --out lab/results/mx1h.jsonl --opps lab/archetypes/mx1h.txt --seeds lab/_chk/dev4e.txt --both @bb @c *> lab/results/r4c15_mx1h.log
"exit $LASTEXITCODE" | Out-File lab/results/r4c15_mx1h.done
