Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
# V19 candidate rs26: WIDE defense side, full neutral, battery, then the one-shot FINAL3 vs ApexV18
& $py lab/league.py --fast --out lab/results/r2_wide.jsonl --opps lab/archetypes/wide.txt --seeds lab/seeds/r2_w3.txt --scenario perch_offense --both --workers 8 "$s/rs26.yaml" *> lab/results/r2_wide38.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2_neutral.jsonl --opps lab/archetypes/perch.txt --seeds lab/seeds/perch_screen10.txt --scenario neutral_duel --both --workers 8 "$s/rs26.yaml" *> lab/results/r2_neu38.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/arena.py --agent "$s/rs26.yaml" --cells lab/battery_v340d.txt --tag b340d_rs26 --workers 8 *> lab/results/b340d_rs26.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2_final3.jsonl --opps lab/archetypes/r2final3.txt --seeds lab/seeds/final3_20.txt --scenario perch_offense --both --workers 8 my_agents/SUBMIT_apex_v18.yaml "$s/rs26.yaml" *> lab/results/r2_final3.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
