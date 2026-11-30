# Finals combined candidate GATE c58_deckrun (lab/FINALS_PLAN.md 11-20 registered clauses), fresh lab/_chk/c58_gate.txt.
# (b) neutral deck family --both; (a) neutral vbroad7 (sides alternate by seed); (c) perch attack on nl_opps vs rd_b45
# (must be identical); (d) identity vs c57 in butterfly / b2b / perch defence. Log lab/results/c58.log ; marker
# lab/results/c58_gate.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$b = "my_agents/_sweep/finals/c57_nostab.yaml"
$c = "my_agents/_sweep/finals/c58_deckrun.yaml"
$r = "my_agents/_sweep/finals/rd/rd_b45.yaml"
$g = "lab/_chk/c58_gate.txt"
"c58 gate start $(Get-Date)" | Add-Content lab/results/c58.log
$rc = 0
& $py lab/league.py --scenario neutral_duel --both --fast --opps lab/_chk/dk_probe_opps.txt --seeds $g --workers $Workers --out lab/results/c58_gatedeck.jsonl $b $c *> lab/results/c58_gd.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario neutral_duel --fast --opps lab/archetypes/vbroad7.txt --seeds $g --workers $Workers --out lab/results/c58_gate.jsonl $b $c *> lab/results/c58_g.log; $rc += $LASTEXITCODE
"gate games done $(Get-Date) exit $rc" | Add-Content lab/results/c58.log
$o = "--opps", "lab/_chk/nl_opps.txt", "--workers", "$Workers", "--fast"
& $py lab/league.py --scenario perch_offense --side blue @o --seeds lab/_chk/fm1_perch.txt --out lab/results/c58id_patt.jsonl $c $r *> lab/results/c58id_a.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side red @o --seeds lab/_chk/fm1_perch.txt --out lab/results/c58id_pdef.jsonl $c $b *> lab/results/c58id_p.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario butterfly --both @o --seeds lab/_chk/fm1_bfly.txt --out lab/results/c58id_bfly.jsonl $c $b *> lab/results/c58id_b.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --seeds lab/_chk/nl_b2b.txt --out lab/results/c58id_b2b.jsonl $c $b *> lab/results/c58id_2.log; $rc += $LASTEXITCODE
"c58 gate done $(Get-Date) exit sum $rc" | Add-Content lab/results/c58.log
"exit $rc" | Out-File -Encoding ascii lab/results/c58_gate.done
