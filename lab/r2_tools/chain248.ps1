# Finals perch-defence deck-safe screen, round 3 (lab/FINALS_PLAN.md 11-18): pd_brkm20 deck-safe variants (lab/r2_tools/mk_pd.py)
# as DEFENDER only (perch_offense --side red), --fast.
#   1. crash panel: lab/_chk/pd_crash_opps.txt (18) x pd_gate.txt (8, spent for gating) -> lab/results/pd_crash.jsonl
#      (c56 / pd_brkm20 rows for these games are in pd_gate.jsonl; pd_brkm19 = chaos control)
#   2. dev panel: pd_opps.txt (42) x pd_dev.txt (6) -> lab/results/pd_dev.jsonl (c56 / pd_brkm20 rows reused)
# Log lab/results/pd_dev3.log ; marker lab/results/pd_dev3.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$d = "my_agents/_sweep/finals/pd"
$v = "$d/pd_b20_la4.yaml", "$d/pd_b20_dk3k.yaml", "$d/pd_b20_nostab.yaml"
$crash = $v + "$d/pd_brkm19.yaml"
"pd_dev3 start $(Get-Date) workers $Workers" | Add-Content lab/results/pd_dev3.log
& $py lab/league.py --scenario perch_offense --side red --fast --opps lab/_chk/pd_crash_opps.txt --seeds lab/_chk/pd_gate.txt --workers $Workers --out lab/results/pd_crash.jsonl @crash *> lab/results/pd_dev3_c.log
$rc1 = $LASTEXITCODE
"pd_dev3 crash panel done $(Get-Date) exit $rc1" | Add-Content lab/results/pd_dev3.log
& $py lab/league.py --scenario perch_offense --side red --fast --opps lab/_chk/pd_opps.txt --seeds lab/_chk/pd_dev.txt --workers $Workers --out lab/results/pd_dev.jsonl @v *> lab/results/pd_dev3_d.log
$rc2 = $LASTEXITCODE
"pd_dev3 done $(Get-Date) exit $rc1 $rc2" | Add-Content lab/results/pd_dev3.log
"exit $rc1 $rc2" | Out-File -Encoding ascii lab/results/pd_dev3.done
