while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain38' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2_rs1.jsonl --opps lab/archetypes/r2_rs1.txt --seeds lab/seeds/r2_w3.txt --scenario perch_offense --side red --workers 8 "$s/rt00.yaml" "$s/rt01.yaml" "$s/rt02.yaml" "$s/rt03.yaml" "$s/rt04.yaml" "$s/rt05.yaml" "$s/rt06.yaml" "$s/rt07.yaml" "$s/rt08.yaml" "$s/rt09.yaml" "$s/rt10.yaml" "$s/rt11.yaml" "$s/rt12.yaml" "$s/rt13.yaml" "$s/rt14.yaml" "$s/rt15.yaml" "$s/rt16.yaml" "$s/rt17.yaml"  *> lab/results/r2_rs3.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
