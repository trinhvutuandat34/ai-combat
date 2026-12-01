# R4 loop cycle 22 (lab/R4_PLAN.md, 11-08; user BFM / F-16 mirror notes): the b2b OPENING (tree, per cell) vs
#   c14_s45fb10. Extend-first by time (dl2a / dl4a all cells, dl3s slow cells, dl3f fast cells), speed-gated extend
#   in the slow cells (sp400s / sp370s: until 400 / 370 KCAS, max 10 s, one-shot latch), c0 nose-low turn-around
#   (dn38c0 / dn25c0 / dn15c0: the bb_16 opening that beats c14 in c0; dn25c01 also c1). Screen, one side (sides 91 % identical): mx1h x dev4e,
#   hx2 x dev4d, tt_hard3 x dev4c_eval. Base rows reused by hash. Waits on the lab mutex (runs after chain176).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/r2_tools/mk_r4.py --r4c22 *> lab/results/r4c22_gen.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$c = "c14_s45fb10", "c22_dl2a", "c22_dl4a", "c22_dl3s", "c22_dl3f", "c22_sp400s", "c22_sp370s", "c22_dn38c0", "c22_dn25c0", "c22_dn15c0", "c22_dn25c01" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
$bb = "--scenario", "back_to_back", "--workers", "8"
& $py lab/league.py --out lab/results/mx1h.jsonl --opps lab/archetypes/mx1h.txt --seeds lab/_chk/dev4e.txt @bb @c *> lab/results/r4c22_mx1h.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/hx2.jsonl --opps lab/archetypes/hx2.txt --seeds lab/_chk/dev4d.txt @bb @c *> lab/results/r4c22_hx2.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py lab/league.py --out lab/results/tt_hard3.jsonl --opps lab/archetypes/tt_hard3.txt --seeds lab/_chk/dev4c_eval.txt @bb @c *> lab/results/r4c22_hard3.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c22.done
