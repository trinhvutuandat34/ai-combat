# V20 screen D: stable head-on variants (ns8/ns5 nose-on gated, hs60/hs70/hs65n HCA-gated): V19 mirror, RL-style, battery
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain49|chain50|chain51' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"
& $py lab/league.py --out lab/results/r2_v20mirror.jsonl --opps lab/archetypes/r2_v19self.txt --seeds lab/seeds/perch_screen10.txt --scenario headon --scenario neutral --scenario neutral_duel --both --workers 8 "$s/ns8.yaml" "$s/ns5.yaml" "$s/hs60.yaml" "$s/hs70.yaml" "$s/hs65n.yaml" *> lab/results/r2_v20mirror52.log; Step "mirror"
& $py lab/league.py --out lab/results/r2_v20rlstyle.jsonl --opps lab/archetypes/r2_rlstyle.txt --seeds lab/seeds/perch_screen10.txt --scenario headon --scenario neutral --scenario neutral_duel --both --workers 8 "$s/ns8.yaml" "$s/ns5.yaml" "$s/hs60.yaml" "$s/hs70.yaml" "$s/hs65n.yaml" *> lab/results/r2_v20rlstyle52.log; Step "rlstyle"
foreach ($h in "ns8","ns5","hs60","hs70","hs65n") { & $py lab/arena.py --agent "$s/$h.yaml" --cells lab/battery_v340d.txt --tag "b340d_$h" --workers 8 *> "lab/results/b340d_$h.log"; Step "battery $h" }
