# Finals perch-attack dive-runner GATE (lab/FINALS_PLAN.md 11-19 R4): lead vs c57_nostab, perch_offense --side blue.
# (b) a7 family lab/_chk/rd_probe_opps.txt x lab/_chk/rd_gate_seeds.txt; (a) vbroad7 (166) x rd_gate (8 fresh seeds);
# (c) identity: perch defence (--side red), neutral, butterfly, b2b on nl_opps. Log lab/results/rd.log ; marker
# lab/results/rd_gate.done
param([Parameter(Mandatory)][string]$Lead, [int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$b = "my_agents/_sweep/finals/c57_nostab.yaml"
"rd gate start $(Get-Date) lead $Lead" | Add-Content lab/results/rd.log
$rc = 0
& $py lab/league.py --scenario perch_offense --side blue --fast --opps lab/_chk/rd_probe_opps.txt --seeds lab/_chk/rd_gate_seeds.txt --workers $Workers --out lab/results/rd_gatefam.jsonl $b $Lead *> lab/results/rd_gf.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side blue --fast --opps lab/archetypes/vbroad7.txt --seeds lab/_chk/rd_gate_seeds.txt --workers $Workers --out lab/results/rd_gate.jsonl $b $Lead *> lab/results/rd_g.log; $rc += $LASTEXITCODE
"gate games done $(Get-Date) exit $rc" | Add-Content lab/results/rd.log
$o = "--opps", "lab/_chk/nl_opps.txt", "--workers", "$Workers", "--fast"
& $py lab/league.py --scenario perch_offense --side red @o --seeds lab/_chk/fm1_perch.txt --out lab/results/rdid_pdef.jsonl $Lead $b *> lab/results/rdid_p.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario neutral_duel --both @o --seeds lab/_chk/dk_dev.txt --out lab/results/rdid_neut.jsonl $Lead $b *> lab/results/rdid_n.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario butterfly --both @o --seeds lab/_chk/fm1_bfly.txt --out lab/results/rdid_bfly.jsonl $Lead $b *> lab/results/rdid_b.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --seeds lab/_chk/nl_b2b.txt --out lab/results/rdid_b2b.jsonl $Lead $b *> lab/results/rdid_2.log; $rc += $LASTEXITCODE
"rd gate done $(Get-Date) exit sum $rc" | Add-Content lab/results/rd.log
"exit $rc" | Out-File -Encoding ascii lab/results/rd_gate.done
