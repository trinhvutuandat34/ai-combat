# RL-grade family: realism check on the 4 real red_rl perch seeds + V19 baseline R2 pairs (rlfam_dev x perch_dev20)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --cells lab/cells/rlreal4.txt --workers 8 my_agents/SUBMIT_apex_v19.yaml *> lab/results/r2_rlfam55a.log; Step "real4"
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --both --workers 8 my_agents/SUBMIT_apex_v19.yaml *> lab/results/r2_rlfam55b.log; Step "dev"
