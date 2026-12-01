# V20 screen B: nose-on pure head-on approach (np5/np8/np12) - battery + V19 mirror (pass scan); runs after chains 49/51/52
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain49' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"
& $py lab/league.py --out lab/results/r2_v20mirror.jsonl --opps lab/archetypes/r2_v19self.txt --seeds lab/seeds/perch_screen10.txt --scenario headon --scenario neutral --scenario neutral_duel --both --workers 8 "$s/np8.yaml" "$s/np5.yaml" "$s/np12.yaml" *> lab/results/r2_v20mirror50.log; Step "mirror"
foreach ($h in "np8","np5","np12") { & $py lab/arena.py --agent "$s/$h.yaml" --cells lab/battery_v340d.txt --tag "b340d_$h" --workers 8 *> "lab/results/b340d_$h.log"; Step "battery $h" }
