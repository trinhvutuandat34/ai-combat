# Finals GATE c60_lufbery (= c59_lowguard + lfb_lo lufbery node) vs c59_lowguard (lab/FINALS_PLAN.md 11-20 21:00),
# fresh lab/_chk/c60_gate.txt. (b) lf_probe_opps --both first (2 workers); then wait for the c59 gate
# (lab/results/c59_gate.done) and run (a) neutral vbroad7 (sides alternate by seed) + (c)(d) identity with 8 workers.
# Log lab/results/c60.log ; markers lab/results/c60_b.done, lab/results/c60_gate.done
param([int]$Workers = 2, [int]$Wide = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$b = "my_agents/_sweep/finals/c57_nostab.yaml"
$p = "my_agents/_sweep/finals/c59_lowguard.yaml"
$c = "my_agents/_sweep/finals/c60_lufbery.yaml"
$r = "my_agents/_sweep/finals/rd/rd_b45.yaml"
$g = "lab/_chk/c60_gate.txt"
"c60 gate start $(Get-Date)" | Add-Content lab/results/c60.log
$rc = 0
& $py lab/league.py --scenario neutral_duel --both --fast --opps lab/_chk/lf_probe_opps.txt --seeds $g --workers $Workers --out lab/results/c60_gatedeck.jsonl $p $c *> lab/results/c60_gd.log; $rc += $LASTEXITCODE
"c60 (b) done $(Get-Date) exit $rc" | Add-Content lab/results/c60.log
"exit $rc" | Out-File -Encoding ascii lab/results/c60_b.done
while (-not (Test-Path lab/results/c59_gate.done)) { Start-Sleep 60 }
& $py lab/league.py --scenario neutral_duel --fast --opps lab/archetypes/vbroad7.txt --seeds $g --workers $Wide --out lab/results/c60_gate.jsonl $p $c *> lab/results/c60_g.log; $rc += $LASTEXITCODE
"c60 (a) done $(Get-Date) exit $rc" | Add-Content lab/results/c60.log
$o = "--opps", "lab/_chk/nl_opps.txt", "--workers", "$Wide", "--fast"
$n = "c60_lufbery"
& $py lab/league.py --scenario perch_offense --side blue @o --seeds lab/_chk/fm1_perch.txt --out lab/results/${n}id_patt.jsonl $c $r *> lab/results/${n}id_a.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side red @o --seeds lab/_chk/fm1_perch.txt --out lab/results/${n}id_pdef.jsonl $c $b *> lab/results/${n}id_p.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario butterfly --both @o --seeds lab/_chk/fm1_bfly.txt --out lab/results/${n}id_bfly.jsonl $c $b *> lab/results/${n}id_b.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --seeds lab/_chk/nl_b2b.txt --out lab/results/${n}id_b2b.jsonl $c $b *> lab/results/${n}id_2.log; $rc += $LASTEXITCODE
"c60 gate done $(Get-Date) exit sum $rc" | Add-Content lab/results/c60.log
"exit $rc" | Out-File -Encoding ascii lab/results/c60_gate.done
