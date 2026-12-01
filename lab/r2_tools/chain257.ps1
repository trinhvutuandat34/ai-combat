# Finals neutral deck-guard GATE (lab/FINALS_PLAN.md 11-19 R2): lead vs c57_nostab. (b) deck family lab/_chk/dk_probe_opps.txt
# x lab/_chk/dk_gate.txt --both; (a) vbroad7 (166) x dk_gate (8 seeds, sides alternate by seed = league format);
# (c) identity outside neutral on nl_opps. Log lab/results/dk.log ; marker lab/results/dk_gate.done
param([Parameter(Mandatory)][string]$Lead, [int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$b = "my_agents/_sweep/finals/c57_nostab.yaml"
"dk gate start $(Get-Date) lead $Lead" | Add-Content lab/results/dk.log
$rc = 0
& $py lab/league.py --scenario neutral_duel --both --fast --opps lab/_chk/dk_probe_opps.txt --seeds lab/_chk/dk_gate.txt --workers $Workers --out lab/results/dk_gatedeck.jsonl $b $Lead *> lab/results/dk_gd.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario neutral_duel --fast --opps lab/archetypes/vbroad7.txt --seeds lab/_chk/dk_gate.txt --workers $Workers --out lab/results/dk_gate.jsonl $b $Lead *> lab/results/dk_g.log; $rc += $LASTEXITCODE
"gate games done $(Get-Date) exit $rc" | Add-Content lab/results/dk.log
$o = "--opps", "lab/_chk/nl_opps.txt", "--workers", "$Workers", "--fast"
& $py lab/league.py --scenario butterfly --both @o --seeds lab/_chk/fm1_bfly.txt --out lab/results/dkid_bfly.jsonl $Lead $b *> lab/results/dkid_b.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --both @o --seeds lab/_chk/fm1_perch.txt --out lab/results/dkid_perch.jsonl $Lead $b *> lab/results/dkid_p.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --seeds lab/_chk/nl_b2b.txt --out lab/results/dkid_b2b.jsonl $Lead $b *> lab/results/dkid_2.log; $rc += $LASTEXITCODE
"dk gate done $(Get-Date) exit sum $rc" | Add-Content lab/results/dk.log
"exit $rc" | Out-File -Encoding ascii lab/results/dk_gate.done
