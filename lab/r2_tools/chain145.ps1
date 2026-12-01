# R4 turning-tracker dev screen (lab/R4_PLAN.md 4b): head-on candidates + screen-1 leaders vs tt_dev x b2b_dev4,
# alternating sides (V23 --both base already in lab/results/tt_dev.jsonl). Own file, no lab mutex (runs beside chain144).
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "bb_horeg", "bb_hoban", "bb_hob30", "bb_hobl", "bb_t3ban", "bb_tim3k", "bb_tilead" | ForEach-Object { "my_agents/_sweep/r4/$_.yaml" }
& $py lab/league.py --fast --out lab/results/tt_dev.jsonl --opps lab/archetypes/tt_dev.txt --seeds lab/seeds/b2b_dev4.txt --scenario back_to_back --workers 4 @c *> lab/results/tt_dev.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/tt_dev.done
