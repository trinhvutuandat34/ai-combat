# closure-gate neighbourhood of the sticky abort (a36f100 = +0.388 pts/game, 2-way CI > 0): battery perch cells
# (extend-and-reverse vs non-AB reds must survive) + RL-family dev20 defense for 360/370 x 50/75/100 fps
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"
foreach ($h in "a36f100","a370") { & $py lab/arena.py --agent "$s/$h.yaml" --cells lab/battery_v340d.txt --tag "b340d_$h" --workers 8 *> "lab/results/b340d_$h.log"; Step "battery $h" }
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --side red --workers 8 "$s/a37f100.yaml" "$s/a36f75.yaml" "$s/a37f75.yaml" "$s/a36f50.yaml" *> lab/results/r2_rlfam68.log; Step "rlfam def"
