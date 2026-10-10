# dual abort (V19 abort + sticky abort only vs a much faster attacker): lab battery (must keep the extend-and-reverse
# wins vs speed-capped reds) + RL-grade family dev20 defense
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"
foreach ($h in "abf100","abf90","abf110") { & $py lab/arena.py --agent "$s/$h.yaml" --cells lab/battery_v340d.txt --tag "b340d_$h" --workers 8 *> "lab/results/b340d_$h.log"; Step "battery $h" }
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --side red --workers 8 "$s/abf100.yaml" "$s/abf90.yaml" "$s/abf110.yaml" *> lab/results/r2_rlfam69.log; Step "rlfam def"
