while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain2[678]' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2dev.jsonl --opps lab/archetypes/r2_def_full.txt --seeds lab/seeds/r2_scr5.txt --scenario perch_offense --side red --workers 8 "$s/y29g.yaml" "$s/y29h.yaml" *> lab/results/r2_def29.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2dev.jsonl --opps lab/archetypes/r2_off_all.txt --seeds lab/seeds/r2_scr5.txt --scenario perch_offense --side blue --workers 8 "$s/y29g.yaml" "$s/y29h.yaml" *> lab/results/r2_off29.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2_neutral.jsonl --opps lab/archetypes/r2_neuflip.txt --seeds lab/seeds/r2_neuflip.txt --scenario neutral_duel --both --workers 8 "$s/y29g.yaml" "$s/y29h.yaml" *> lab/results/r2_neu29.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
foreach ($h in "y29g","y29h") { & $py lab/arena.py --agent "$s/$h.yaml" --cells lab/battery_v340d.txt --tag "b340d_$h" --workers 8 *> "lab/results/b340d_$h.log" ; if ($LASTEXITCODE -ne 0) { Write-Error "step failed"; exit 1 } }
