# V20 release gate for the pre-registered pick (ecd20): only if it passes the FINAL6 zoo eligibility check.
# Fresh, never-tuned data, paired vs ApexV19 (V19 rows from chain64): held-out RL-grade family rlfam_val x final7_20
# (both roles), FINAL7 r2final7 x final7_20 (both roles), neutral_duel 620 (perch.txt x perch_screen10, both sides)
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain75[.]ps1' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"   # candidates are git-ignored: rebuild them first (deterministic)
& $py lab/r2_tools/zoocheck.py ecd20 *> lab/results/gate76_zoocheck.log; Step "zoo eligibility"
& $py lab/league.py --fast --out lab/results/r2_rlval.jsonl --opps lab/archetypes/rlfam_val.txt --seeds lab/seeds/final7_20.txt --scenario perch_offense --both --workers 8 "$s/ecd20.yaml" *> lab/results/r2_rlval76.log; Step "rlval"
& $py lab/league.py --fast --out lab/results/r2_final7.jsonl --opps lab/archetypes/r2final7.txt --seeds lab/seeds/final7_20.txt --scenario perch_offense --both --workers 8 "$s/ecd20.yaml" *> lab/results/r2_final7_76.log; Step "final7"
& $py lab/league.py --fast --out lab/results/r2_neutral.jsonl --opps lab/archetypes/perch.txt --seeds lab/seeds/perch_screen10.txt --scenario neutral_duel --both --workers 8 "$s/ecd20.yaml" *> lab/results/r2_neu76.log; Step "neutral"
