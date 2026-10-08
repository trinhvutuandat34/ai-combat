param([Parameter(Mandatory=$true)][string]$cand)
# V19 release gate: fresh FINAL4 (lab/archetypes/r2final4 x lab/seeds/final4_20, both roles, paired vs ApexV18) + battery
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain4[0-2]' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
& $py lab/r2_tools/mk_r4.py --all | Out-Null   # candidates are git-ignored: rebuild them first (deterministic)
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/arena.py --agent "$cand" --cells lab/battery_v340d.txt --tag ("b340d_" + [IO.Path]::GetFileNameWithoutExtension($cand)) --workers 8 *> lab/results/gate4_battery.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
& $py lab/league.py --fast --out lab/results/r2_final4.jsonl --opps lab/archetypes/r2final4.txt --seeds lab/seeds/final4_20.txt --scenario perch_offense --both --workers 8 my_agents/SUBMIT_apex_v18.yaml "$cand" *> lab/results/r2_final4.log
if ($LASTEXITCODE -ne 0) { Write-Error "step failed (exit $LASTEXITCODE): stopping the chain"; exit 1 }
