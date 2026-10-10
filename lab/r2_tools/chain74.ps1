# a370 on the FINAL6 diverse zoo R2 pairs (no-harm check; was in the lost chain66)
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain69[.]ps1|chain70[.]ps1' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"   # candidates are git-ignored: rebuild them first (deterministic)
& $py lab/league.py --fast --out lab/results/r2_final6.jsonl --cells lab/cells/r2s6.txt --workers 8 "$s/a370.yaml" *> lab/results/r2_r2s6_74.log; Step "r2s6"
