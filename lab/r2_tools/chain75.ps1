# ecd20 (ext_escape cooldown 20 s, V19 detection point) resolution: RL family 40 more dev seeds + FINAL6 diverse zoo pairs
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"   # candidates are git-ignored: rebuild them first (deterministic)
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/rldev40.txt --scenario perch_offense --side red --workers 8 "$s/ecd20.yaml" *> lab/results/r2_rlfam75.log; Step "rldev40"
& $py lab/league.py --fast --out lab/results/r2_final6.jsonl --cells lab/cells/r2s6.txt --workers 8 "$s/ecd20.yaml" *> lab/results/r2_r2s6_75.log; Step "r2s6"
