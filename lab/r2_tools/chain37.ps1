Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
# random-search stage 2: top stage-1 configs on the full defense set (5 seeds) + RL-like/self attackers
& $py lab/league.py --fast --out lab/results/r2dev.jsonl --opps lab/archetypes/r2_def_full.txt --seeds lab/seeds/r2_scr5.txt --scenario perch_offense --side red --workers 8 "$s/rs04.yaml" "$s/rs26.yaml" "$s/rs08.yaml" "$s/rs31.yaml" "$s/rs03.yaml" *> lab/results/r2_rs2.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2dev.jsonl --opps lab/archetypes/r2_rlself.txt --seeds lab/seeds/r2_scr5.txt --scenario perch_offense --side red --workers 8 "$s/rs04.yaml" "$s/rs26.yaml" "$s/rs08.yaml" "$s/rs31.yaml" "$s/rs03.yaml" "$s/dv3.yaml" "$s/y29.yaml" *> lab/results/r2_rs2b.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
