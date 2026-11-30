# Finals butterfly post-merge GATE (lab/FINALS_PLAN.md 11-19): lead vs c57_nostab, butterfly --both on full vbroad7 (166) x
# lab/_chk/pm_gate.txt (8 fresh seeds, random 20261120), --fast; then identity of the lead vs c57 outside butterfly on
# lab/_chk/nl_opps.txt (12): neutral_duel, perch_offense both roles, back_to_back.
# Log lab/results/pm_gate.log ; marker lab/results/pm_gate.done
param([Parameter(Mandatory)][string]$Lead, [int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$b = "my_agents/_sweep/finals/c57_nostab.yaml"
$o = "--opps", "lab/_chk/nl_opps.txt", "--workers", "$Workers", "--fast"
"pm_gate start $(Get-Date) lead $Lead workers $Workers" | Add-Content lab/results/pm_gate.log
$rc = 0
& $py lab/league.py --scenario butterfly --both --fast --opps lab/archetypes/vbroad7.txt --seeds lab/_chk/pm_gate.txt --workers $Workers --out lab/results/pm_gate.jsonl $b $Lead *> lab/results/pm_gate_g.log; $rc += $LASTEXITCODE
"gate games done $(Get-Date) exit $rc" | Add-Content lab/results/pm_gate.log
& $py lab/league.py --scenario neutral_duel @o --seeds lab/_chk/fm1_neutral.txt --out lab/results/pmid_neutral.jsonl $Lead $b *> lab/results/pmid_n.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --both @o --seeds lab/_chk/fm1_perch.txt --out lab/results/pmid_perch.jsonl $Lead $b *> lab/results/pmid_p.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --seeds lab/_chk/nl_b2b.txt --out lab/results/pmid_b2b.jsonl $Lead $b *> lab/results/pmid_2.log; $rc += $LASTEXITCODE
"pm_gate done $(Get-Date) exit sum $rc" | Add-Content lab/results/pm_gate.log
"exit $rc" | Out-File -Encoding ascii lab/results/pm_gate.done
