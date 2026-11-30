# Neutral-latch identity check (lab/FINALS_PLAN.md 11-17): c56_v15nl must fly V15n in neutral_duel and c54_sk35rgh in
# butterfly / perch_offense / back_to_back, game for game, on 12 vbroad7 opponents (lab/_chk/nl_opps.txt).
# Log lab/results/nlid.log ; marker lab/results/nlid.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$n = "my_agents/_sweep/finals/c56_v15nl.yaml"
$c54 = "my_agents/_sweep/r4/c54_sk35rgh.yaml"
$o = "--opps", "lab/_chk/nl_opps.txt", "--workers", "$Workers"
"nlid start $(Get-Date)" | Add-Content lab/results/nlid.log
$rc = 0
& $py lab/league.py --scenario neutral_duel @o --seeds lab/_chk/fm1_neutral.txt --out lab/results/nlid_neutral.jsonl $n my_agents/_sweep/port/v15n.yaml *> lab/results/nlid_n.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario butterfly --both @o --seeds lab/_chk/fm1_bfly.txt --out lab/results/nlid_bfly.jsonl $n $c54 *> lab/results/nlid_b.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --both @o --seeds lab/_chk/fm1_perch.txt --out lab/results/nlid_perch.jsonl $n $c54 *> lab/results/nlid_p.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --seeds lab/_chk/nl_b2b.txt --out lab/results/nlid_b2b.jsonl $n $c54 *> lab/results/nlid_2.log; $rc += $LASTEXITCODE
"nlid done $(Get-Date) exit sum $rc" | Add-Content lab/results/nlid.log
"exit $rc" | Out-File -Encoding ascii lab/results/nlid.done
