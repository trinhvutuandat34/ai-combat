# V21 screen (lab/V20_PLAN.md 11): nose-low break candidates on the ApexV20 base after the real V20 battery (acmi17).
# Base rows = ecd20 (game-identical to ApexV20). Order: battery, real-seed sanity (never selects), RL family dev
# defense (60 seeds), tight family dev defense, FINAL6 zoo pairs.
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
$c = @("$s/w_bm15.yaml", "$s/w_bm30.yaml", "$s/w_ffbm15.yaml", "$s/w_ffbm30.yaml")
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"   # candidates are git-ignored: rebuild them first (deterministic)
foreach ($n in @("w_bm15", "w_bm30", "w_ffbm15", "w_ffbm30")) {
    & $py lab/arena.py --agent "$s/$n.yaml" --cells lab/battery_v340d.txt --tag "b340d_$n" --workers 8 *> "lab/results/b340d_$n.log"; Step "battery $n"
}
& $py lab/league.py --fast --out lab/results/r2_rltc.jsonl --cells lab/cells/rlreal_tt.txt --workers 8 my_agents/SUBMIT_apex_v19.yaml my_agents/SUBMIT_apex_v20.yaml @c *> lab/results/r2_rltc78a.log; Step "real tt"
& $py lab/league.py --fast --out lab/results/r2_rltc.jsonl --cells lab/cells/rlreal_tc.txt --workers 8 @c *> lab/results/r2_rltc78b.log; Step "real tc"
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --side red --workers 8 @c *> lab/results/r2_rlfam78a.log; Step "rlfam dev20"
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/rldev40.txt --scenario perch_offense --side red --workers 8 @c *> lab/results/r2_rlfam78b.log; Step "rlfam rldev40"
& $py lab/league.py --fast --out lab/results/r2_rltt.jsonl --opps lab/archetypes/rltt_dev.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --side red --workers 8 "$s/ecd20.yaml" @c *> lab/results/r2_rltt78.log; Step "rltt dev20"
& $py lab/league.py --fast --out lab/results/r2_final6.jsonl --cells lab/cells/r2s6.txt --workers 8 @c *> lab/results/r2_r2s6_78.log; Step "r2s6"
