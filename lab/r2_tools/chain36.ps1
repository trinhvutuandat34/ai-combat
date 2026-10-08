while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain3[345]' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2_rs1.jsonl --opps lab/archetypes/r2_rs1.txt --seeds lab/seeds/r2_w3.txt --scenario perch_offense --side red --workers 8 "$s/rs00.yaml" "$s/rs01.yaml" "$s/rs02.yaml" "$s/rs03.yaml" "$s/rs04.yaml" "$s/rs05.yaml" "$s/rs06.yaml" "$s/rs07.yaml" "$s/rs08.yaml" "$s/rs09.yaml" "$s/rs10.yaml" "$s/rs11.yaml" "$s/rs12.yaml" "$s/rs13.yaml" "$s/rs14.yaml" "$s/rs15.yaml" "$s/rs16.yaml" "$s/rs17.yaml" "$s/rs18.yaml" "$s/rs19.yaml" "$s/rs20.yaml" "$s/rs21.yaml" "$s/rs22.yaml" "$s/rs23.yaml" "$s/rs24.yaml" "$s/rs25.yaml" "$s/rs26.yaml" "$s/rs27.yaml" "$s/rs28.yaml" "$s/rs29.yaml" "$s/rs30.yaml" "$s/rs31.yaml" "$s/rs32.yaml" "$s/rs33.yaml" "$s/rs34.yaml" "$s/rs35.yaml" "$s/rs36.yaml" "$s/rs37.yaml" "$s/rs38.yaml" "$s/rs39.yaml"  *> lab/results/r2_rs1.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
