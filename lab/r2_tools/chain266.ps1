# Low Lufbery probe (lab/FINALS_PLAN.md 11-20 17:30): lf15s + lfb_* on the low-band trio x dk_dev, sides alternate by
# seed, 2 workers (c59 gate runs beside it). Rows -> lab/results/dk_probe.jsonl (resume reuses lf15s / c57 rows).
param([int]$Workers = 2)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$d = "my_agents/_sweep/finals/dk"
"lfb probe start $(Get-Date)" | Add-Content lab/results/dk.log
& $py lab/league.py --scenario neutral_duel --fast --opps lab/_chk/lt_trio_opps.txt --seeds lab/_chk/dk_dev.txt --workers $Workers --out lab/results/dk_probe.jsonl my_agents/_sweep/finals/c57_nostab.yaml $d/lf15s.yaml $d/lfb_lo.yaml $d/lfb_hi.yaml $d/lfb_g0.yaml $d/lfb_lag.yaml $d/lfb_lead.yaml *> lab/results/dk_lfb.log
"lfb probe done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/dk.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/dk266.done
