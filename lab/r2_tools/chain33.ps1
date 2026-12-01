Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
# V19 candidate dv3: release checks, then the one-shot FINAL2 (fresh zoo + unused seeds) paired vs ApexV18 (= y29)
& $py lab/league.py --fast --out lab/results/r2_neutral.jsonl --opps lab/archetypes/perch.txt --seeds lab/seeds/perch_screen10.txt --scenario neutral_duel --both --workers 8 "$s/dv3.yaml" *> lab/results/r2_neu33.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2dev.jsonl --opps lab/archetypes/r2_off_all.txt --seeds lab/seeds/r2_scr5.txt --scenario perch_offense --side blue --workers 8 "$s/dv3.yaml" "$s/y29.yaml" *> lab/results/r2_off33.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/arena.py --agent "$s/dv3.yaml" --cells lab/battery_v340d.txt --tag b340d_dv3 --workers 8 *> lab/results/b340d_dv3.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2_final2.jsonl --opps lab/archetypes/r2final2.txt --seeds lab/seeds/final2_20.txt --scenario perch_offense --both --workers 8 my_agents/SUBMIT_apex_v18.yaml "$s/dv3.yaml" *> lab/results/r2_final2.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
