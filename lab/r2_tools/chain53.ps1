# V20 screens (one queue): defense-abort variants on FINAL6 AB-family cells, round-2 pairs vs V19-strength
# opponents, head-on gunnery vs RL-style / V19 mirror, neutral guard, battery.
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"
& $py lab/league.py --fast --out lab/results/r2_final6.jsonl --cells lab/cells/def6ab.txt --workers 8 "$s/a340.yaml" "$s/ac5.yaml" "$s/anb.yaml" "$s/az4.yaml" *> lab/results/r2_def6ab53.log; Step "def6ab"
& $py lab/league.py --fast --out lab/results/r2_v20pair.jsonl --opps lab/archetypes/r2_pairopps.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --both --workers 8 my_agents/SUBMIT_apex_v19.yaml "$s/a360.yaml" "$s/a340.yaml" "$s/ac5.yaml" "$s/anb.yaml" "$s/az4.yaml" "$s/hs65.yaml" *> lab/results/r2_v20pair53.log; Step "pair"
& $py lab/league.py --out lab/results/r2_v20rlstyle.jsonl --opps lab/archetypes/r2_rlstyle.txt --seeds lab/seeds/perch_screen10.txt --scenario headon --scenario neutral --scenario neutral_duel --both --workers 8 my_agents/SUBMIT_apex_v19.yaml "$s/hs65.yaml" "$s/ns8.yaml" "$s/ns5.yaml" "$s/hs60.yaml" "$s/hs70.yaml" "$s/hs65n.yaml" "$s/np8.yaml" *> lab/results/r2_v20rlstyle53.log; Step "rlstyle"
& $py lab/league.py --out lab/results/r2_v20mirror.jsonl --opps lab/archetypes/r2_v19self.txt --seeds lab/seeds/perch_screen10.txt --scenario headon --scenario neutral --scenario neutral_duel --both --workers 8 "$s/ns8.yaml" "$s/ns5.yaml" "$s/hs60.yaml" "$s/hs70.yaml" "$s/hs65n.yaml" "$s/np8.yaml" *> lab/results/r2_v20mirror53.log; Step "mirror"
& $py lab/league.py --fast --out lab/results/r2_neutral.jsonl --opps lab/archetypes/perch.txt --seeds lab/seeds/perch_screen10.txt --scenario neutral_duel --both --workers 8 my_agents/SUBMIT_apex_v19.yaml "$s/hs65.yaml" *> lab/results/r2_neu53.log; Step "neutral"
foreach ($h in "ns8","ns5","hs60","hs70","hs65n","np8") { & $py lab/arena.py --agent "$s/$h.yaml" --cells lab/battery_v340d.txt --tag "b340d_$h" --workers 8 *> "lab/results/b340d_$h.log"; Step "battery $h" }
