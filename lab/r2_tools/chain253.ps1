# Finals perch-defence aim-above GATE (lab/FINALS_PLAN.md 11-19, user "Run gate overnight"): lead vs c57_nostab as DEFENDER on full vbroad7 (166) x
# lab/_chk/pr_gate.txt (8 fresh seeds, random 20261125), --fast; then identity check of the lead vs c57 outside perch
# defence on lab/_chk/nl_opps.txt (12): neutral_duel, butterfly --both, perch_offense attacker (--side blue), back_to_back.
# Log lab/results/pr_gate.log ; marker lab/results/pr_gate.done
# -Also: extra agent in the gate games only (reported, not gated; no identity check).
param([Parameter(Mandatory)][string]$Lead, [string]$Also = "", [int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$b = "my_agents/_sweep/finals/c57_nostab.yaml"
$o = "--opps", "lab/_chk/nl_opps.txt", "--workers", "$Workers"
"pr_gate start $(Get-Date) lead $Lead workers $Workers" | Add-Content lab/results/pr_gate.log
$rc = 0
& $py lab/league.py --scenario perch_offense --side red --fast --opps lab/archetypes/vbroad7.txt --seeds lab/_chk/pr_gate.txt --workers $Workers --out lab/results/pr_gate.jsonl $b $Lead @(if ($Also) { $Also }) *> lab/results/pr_gate_g.log; $rc += $LASTEXITCODE
"gate games done $(Get-Date) exit $rc" | Add-Content lab/results/pr_gate.log
& $py lab/league.py --scenario neutral_duel @o --seeds lab/_chk/fm1_neutral.txt --out lab/results/prid_neutral.jsonl $Lead $b *> lab/results/prid_n.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario butterfly --both @o --seeds lab/_chk/fm1_bfly.txt --out lab/results/prid_bfly.jsonl $Lead $b *> lab/results/prid_b.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side blue @o --seeds lab/_chk/fm1_perch.txt --out lab/results/prid_perch.jsonl $Lead $b *> lab/results/prid_p.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --seeds lab/_chk/nl_b2b.txt --out lab/results/prid_b2b.jsonl $Lead $b *> lab/results/prid_2.log; $rc += $LASTEXITCODE
"pr_gate done $(Get-Date) exit sum $rc" | Add-Content lab/results/pr_gate.log
"exit $rc" | Out-File -Encoding ascii lab/results/pr_gate.done
