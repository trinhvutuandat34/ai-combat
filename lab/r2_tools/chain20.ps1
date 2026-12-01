Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/league.py --fast --out lab/results/r2dev.jsonl --opps lab/archetypes/r2_off_all.txt --seeds lab/seeds/r2_scr5.txt --scenario perch_offense --side blue --workers 8 "$s/y26.yaml" "$s/y27.yaml" *> lab/results/r2_off20.log
& $py lab/league.py --fast --out lab/results/r2dev.jsonl --opps lab/archetypes/r2_def_full.txt --seeds lab/seeds/r2_scr5.txt --scenario perch_offense --side red --workers 8 "$s/y26.yaml" *> lab/results/r2_def20.log
& $py lab/league.py --fast --out lab/results/r2_neutral.jsonl --opps lab/archetypes/r2_neuflip.txt --seeds lab/seeds/r2_neuflip.txt --scenario neutral_duel --both --workers 8 "$s/y26.yaml" *> lab/results/r2_neu20.log
& $py lab/arena.py --agent "$s/y26.yaml" --cells lab/battery_v340d.txt --tag b340d_y26 --workers 8 *> lab/results/b340d_y26.log
