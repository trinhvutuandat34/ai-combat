Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/league.py --fast --out lab/results/r2dev.jsonl --opps lab/archetypes/r2_off_ext.txt --seeds lab/seeds/r2_scr5.txt --scenario perch_offense --side blue --workers 6 "$s/y28.yaml" "$s/y29.yaml" *> lab/results/r2_off22.log
& $py lab/league.py --fast --out lab/results/r2dev.jsonl --opps lab/archetypes/r2_def_full.txt --seeds lab/seeds/r2_scr5.txt --scenario perch_offense --side red --workers 6 "$s/y28.yaml" *> lab/results/r2_def22.log
& $py lab/arena.py --agent "$s/y28.yaml" --cells lab/battery_v340d.txt --tag b340d_y28 --workers 6 *> lab/results/b340d_y28.log
