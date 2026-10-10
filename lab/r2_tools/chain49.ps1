# V20 screen A (2026-10-09, after real ApexV19 replays acmi16): head-on gunnery (hp65/hs65/hpg) and extension-abort
# chatter fixes (a360/a340/ac5/anb). Cheap steps first.
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"
# 1. head-on gunnery: training-centre lab battery (40 cells) per candidate
foreach ($h in "hp65","hs65","hpg") { & $py lab/arena.py --agent "$s/$h.yaml" --cells lab/battery_v340d.txt --tag "b340d_$h" --workers 8 *> "lab/results/b340d_$h.log"; Step "battery $h" }
# 2. head-on gunnery: mirror vs ApexV19 (a precise same-SDK opponent), headon + neutral + neutral_duel, both sides, with pass scan
& $py lab/league.py --out lab/results/r2_v20mirror.jsonl --opps lab/archetypes/r2_v19self.txt --seeds lab/seeds/perch_screen10.txt --scenario headon --scenario neutral --scenario neutral_duel --both --workers 8 my_agents/SUBMIT_apex_v19.yaml "$s/hp65.yaml" "$s/hs65.yaml" "$s/hpg.yaml" *> lab/results/r2_v20mirror.log; Step "mirror"
# 3. extension-abort fixes: FINAL6 defense cells vs AB / pure-pursuit attackers (V19 rows exist)
& $py lab/league.py --fast --out lab/results/r2_final6.jsonl --cells lab/cells/def6ab.txt --workers 8 "$s/a360.yaml" "$s/a340.yaml" "$s/ac5.yaml" "$s/anb.yaml" *> lab/results/r2_def6ab49.log; Step "def6ab"
# 4. neutral_duel guard (620 = perch.txt x perch_screen10, both sides) for V19 and the gunnery candidates
& $py lab/league.py --fast --out lab/results/r2_neutral.jsonl --opps lab/archetypes/perch.txt --seeds lab/seeds/perch_screen10.txt --scenario neutral_duel --both --workers 8 my_agents/SUBMIT_apex_v19.yaml "$s/hp65.yaml" "$s/hs65.yaml" "$s/hpg.yaml" *> lab/results/r2_neu49.log; Step "neutral"
