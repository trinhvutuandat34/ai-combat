while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain2[56]' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2_neutral.jsonl --opps lab/archetypes/perch.txt --seeds lab/seeds/r2_scr5.txt --scenario neutral_duel --both --workers 8 "$s/h1.yaml" "$s/h2.yaml" "$s/h3.yaml" "$s/h4.yaml" *> lab/results/r2_neu27.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
foreach ($h in "y29","h1","h2","h3","h4") { & $py lab/arena.py --agent "$s/$h.yaml" --cells lab/cells_tc_headon.txt --tag "tch_$h" --workers 8 *> "lab/results/tch_$h.log" ; if ($LASTEXITCODE -ne 0) { Write-Error "step failed"; exit 1 } }
