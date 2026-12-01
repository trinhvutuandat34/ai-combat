# chain80 restricted to w_lead2 (user-approved 2026-10-10 ~20:20): w_ap150 / w_ap135 / w_nolead failed the 11.3 battery
# condition (111: adaptive headon s284030679 and tactician perch_defense s2198939071 W -> L). Rows already written by
# chain80 are kept (league.py skips games already in the output file).
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"   # candidates are git-ignored: rebuild them first (deterministic)
& $py lab/league.py --fast --out lab/results/r2_final6.jsonl --cells lab/cells/r2s6.txt --workers 8 "$s/w_lead2.yaml" *> lab/results/r2_r2s6_80b.log; Step "r2s6"
& $py lab/league.py --fast --out lab/results/r2_final7.jsonl --opps lab/archetypes/r2final7.txt --seeds lab/seeds/final7_5.txt --scenario perch_offense --both --workers 8 "$s/w_lead2.yaml" *> lab/results/r2_final7_80b.log; Step "final7 subset"
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --both --workers 8 "$s/ecd20.yaml" "$s/w_lead2.yaml" *> lab/results/r2_rlfam80b.log; Step "rlfam both"
