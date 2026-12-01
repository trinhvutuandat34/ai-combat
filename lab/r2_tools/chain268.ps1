# chain268 = chain265 minus c59_deckfix (failed clause (b) 11-20 19:55, cannot be adopted). Finals GATE c59_lowguard vs c57 (lab/FINALS_PLAN.md 11-20 16:20),
# fresh lab/_chk/c59_gate.txt. (b) lf_probe_opps --both; (a) neutral vbroad7 (sides alternate by seed); (c) perch
# attack on nl_opps vs rd_b45 (must be identical); (d) identity vs c57 in butterfly / b2b / perch defence.
# Log lab/results/c59.log ; marker lab/results/c59_gate.done
param([int]$Workers = 6)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$b = "my_agents/_sweep/finals/c57_nostab.yaml"
$c = "my_agents/_sweep/finals/c59_lowguard.yaml"
$d = "my_agents/_sweep/finals/c59_deckfix.yaml"
$r = "my_agents/_sweep/finals/rd/rd_b45.yaml"
$g = "lab/_chk/c59_gate.txt"
"c59 gate (chain268, lowguard only) start $(Get-Date)" | Add-Content lab/results/c59.log
$rc = 0
& $py lab/league.py --scenario neutral_duel --both --fast --opps lab/_chk/lf_probe_opps.txt --seeds $g --workers $Workers --out lab/results/c59_gatedeck.jsonl $b $c *> lab/results/c59_gd.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario neutral_duel --fast --opps lab/archetypes/vbroad7.txt --seeds $g --workers $Workers --out lab/results/c59_gate.jsonl $b $c *> lab/results/c59_g.log; $rc += $LASTEXITCODE
"gate games done $(Get-Date) exit $rc" | Add-Content lab/results/c59.log
$o = "--opps", "lab/_chk/nl_opps.txt", "--workers", "$Workers", "--fast"
foreach ($x in @($c)) {
  $n = [IO.Path]::GetFileNameWithoutExtension($x)
  & $py lab/league.py --scenario perch_offense --side blue @o --seeds lab/_chk/fm1_perch.txt --out lab/results/${n}id_patt.jsonl $x $r *> lab/results/${n}id_a.log; $rc += $LASTEXITCODE
  & $py lab/league.py --scenario perch_offense --side red @o --seeds lab/_chk/fm1_perch.txt --out lab/results/${n}id_pdef.jsonl $x $b *> lab/results/${n}id_p.log; $rc += $LASTEXITCODE
  & $py lab/league.py --scenario butterfly --both @o --seeds lab/_chk/fm1_bfly.txt --out lab/results/${n}id_bfly.jsonl $x $b *> lab/results/${n}id_b.log; $rc += $LASTEXITCODE
  & $py lab/league.py --scenario back_to_back @o --seeds lab/_chk/nl_b2b.txt --out lab/results/${n}id_b2b.jsonl $x $b *> lab/results/${n}id_2.log; $rc += $LASTEXITCODE
}
"c59 gate done $(Get-Date) exit sum $rc" | Add-Content lab/results/c59.log
"exit $rc" | Out-File -Encoding ascii lab/results/c59_gate.done
