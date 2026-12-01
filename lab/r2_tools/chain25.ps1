Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2_neutral.jsonl --opps lab/archetypes/perch.txt --seeds lab/seeds/perch_screen10.txt --scenario neutral_duel --both --workers 8 "$s/y29.yaml" *> lab/results/r2_neu25.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2_final.jsonl --opps lab/archetypes/r2final.txt --seeds lab/seeds/final20.txt --scenario perch_offense --both --workers 8 my_agents/SUBMIT_apex_v17.yaml "$s/y29.yaml" *> lab/results/r2_final.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
