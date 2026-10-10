# V21 screen (finals league = neutral_duel): v21hs = ApexV20 + stable straight head-on approach. Base = ApexV20 (ecd20
# rows; ApexV20 is game-for-game identical to ecd20). Battery, RL-grade family headon + neutral_duel, neutral 620,
# FINAL6 perch zoo pairs, RL-grade family perch defense
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"   # candidates are git-ignored: rebuild them first (deterministic)
& $py lab/arena.py --agent "$s/v21hs.yaml" --cells lab/battery_v340d.txt --tag "b340d_v21hs" --workers 8 *> "lab/results/b340d_v21hs.log"; Step "battery"
& $py lab/league.py --fast --out lab/results/r2_rlfam_neu.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/perch_screen10.txt --scenario neutral_duel --scenario headon --both --workers 8 "$s/ecd20.yaml" "$s/v21hs.yaml" *> lab/results/r2_rlfam_neu77.log; Step "rlfam neutral/headon"
& $py lab/league.py --fast --out lab/results/r2_neutral.jsonl --opps lab/archetypes/perch.txt --seeds lab/seeds/perch_screen10.txt --scenario neutral_duel --both --workers 8 "$s/v21hs.yaml" *> lab/results/r2_neu77.log; Step "neutral"
& $py lab/league.py --fast --out lab/results/r2_final6.jsonl --cells lab/cells/r2s6.txt --workers 8 "$s/v21hs.yaml" *> lab/results/r2_r2s6_77.log; Step "r2s6"
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --side red --workers 8 "$s/v21hs.yaml" *> lab/results/r2_rlfam77.log; Step "rlfam def"
