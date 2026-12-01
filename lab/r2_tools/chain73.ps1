# sticky abort by memory (ext_escape cooldown, V19 detection point kept): lab battery + RL-grade family dev20 defense
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain69[.]ps1|chain70[.]ps1' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"
foreach ($h in "ecd20","abfcd20") { & $py lab/arena.py --agent "$s/$h.yaml" --cells lab/battery_v340d.txt --tag "b340d_$h" --workers 8 *> "lab/results/b340d_$h.log"; Step "battery $h" }
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --side red --workers 8 "$s/ecd20.yaml" "$s/abfcd20.yaml" "$s/ecd10.yaml" "$s/ecd30.yaml" *> lab/results/r2_rlfam73.log; Step "rlfam def"
