# Finals head-on initial-pull skip DEV screen (lab/FINALS_PLAN.md 11-18, user "Head-on gun aim"): hs35 (lab/r2_tools/mk_hs.py)
# vs c57_nostab on lab/_chk/pd_opps.txt (42) x 4 dev seeds x both sides, --fast, in the three non-b2b league scenarios.
#   butterfly: lab/_chk/bf_meas.txt -> lab/results/bf_meas.jsonl (c57 rows exist there)
#   neutral_duel: lab/_chk/hs_nd.txt ; perch_offense: lab/_chk/hs_pd.txt -> lab/results/hs_dev.jsonl
# Log lab/results/hs_dev.log ; marker lab/results/hs_dev.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$c = "my_agents/_sweep/finals/hs/hs35.yaml"
$b = "my_agents/_sweep/finals/c57_nostab.yaml"
$o = "--both", "--fast", "--opps", "lab/_chk/pd_opps.txt", "--workers", "$Workers"
"hs_dev start $(Get-Date) workers $Workers" | Add-Content lab/results/hs_dev.log
$rc = 0
& $py lab/league.py --scenario butterfly @o --seeds lab/_chk/bf_meas.txt --out lab/results/bf_meas.jsonl $c *> lab/results/hs_dev_b.log; $rc += $LASTEXITCODE
"butterfly done $(Get-Date) exit $rc" | Add-Content lab/results/hs_dev.log
& $py lab/league.py --scenario neutral_duel @o --seeds lab/_chk/hs_nd.txt --out lab/results/hs_dev.jsonl $b $c *> lab/results/hs_dev_n.log; $rc += $LASTEXITCODE
"neutral done $(Get-Date) exit $rc" | Add-Content lab/results/hs_dev.log
& $py lab/league.py --scenario perch_offense @o --seeds lab/_chk/hs_pd.txt --out lab/results/hs_dev.jsonl $b $c *> lab/results/hs_dev_p.log; $rc += $LASTEXITCODE
"hs_dev done $(Get-Date) exit sum $rc" | Add-Content lab/results/hs_dev.log
"exit $rc" | Out-File -Encoding ascii lab/results/hs_dev.done
