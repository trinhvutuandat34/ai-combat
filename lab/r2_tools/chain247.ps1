# Finals perch-defence GATE (lab/FINALS_PLAN.md 11-17): lead vs c56_v15nl as DEFENDER on full vbroad7 (166) x
# lab/_chk/pd_gate.txt (8 fresh seeds, random 20261119), --fast; then identity check of the lead vs c56 outside perch
# defence on lab/_chk/nl_opps.txt (12): neutral_duel, butterfly --both, perch_offense attacker (--side blue), back_to_back.
# Log lab/results/pd_gate.log ; marker lab/results/pd_gate.done
param([Parameter(Mandatory)][string]$Lead, [int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$b = "my_agents/_sweep/finals/c56_v15nl.yaml"
$o = "--opps", "lab/_chk/nl_opps.txt", "--workers", "$Workers"
"pd_gate start $(Get-Date) lead $Lead workers $Workers" | Add-Content lab/results/pd_gate.log
$rc = 0
& $py lab/league.py --scenario perch_offense --side red --fast --opps lab/archetypes/vbroad7.txt --seeds lab/_chk/pd_gate.txt --workers $Workers --out lab/results/pd_gate.jsonl $b $Lead *> lab/results/pd_gate_g.log; $rc += $LASTEXITCODE
"gate games done $(Get-Date) exit $rc" | Add-Content lab/results/pd_gate.log
& $py lab/league.py --scenario neutral_duel @o --seeds lab/_chk/fm1_neutral.txt --out lab/results/pdid_neutral.jsonl $Lead $b *> lab/results/pdid_n.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario butterfly --both @o --seeds lab/_chk/fm1_bfly.txt --out lab/results/pdid_bfly.jsonl $Lead $b *> lab/results/pdid_b.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side blue @o --seeds lab/_chk/fm1_perch.txt --out lab/results/pdid_perch.jsonl $Lead $b *> lab/results/pdid_p.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --seeds lab/_chk/nl_b2b.txt --out lab/results/pdid_b2b.jsonl $Lead $b *> lab/results/pdid_2.log; $rc += $LASTEXITCODE
"pd_gate done $(Get-Date) exit sum $rc" | Add-Content lab/results/pd_gate.log
"exit $rc" | Out-File -Encoding ascii lab/results/pd_gate.done
