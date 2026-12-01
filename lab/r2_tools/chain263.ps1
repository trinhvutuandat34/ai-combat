# Finals neutral low-band sanctuary DEV (lab/FINALS_PLAN.md 11-20 12:40, R2b): probe passers vs dk_t15 on the broad
# pool lab/_chk/pd_opps.txt x dk_dev (dk_t15 rows in lab/results/dk_dev.jsonl reused). Marker lab/results/lf_dev.done
param([string[]]$Cands, [int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$Cands = ($Cands -join ",") -split ","
$d = "my_agents/_sweep/finals/dk"
$c = @("$d/dk_t15.yaml") + ($Cands | ForEach-Object { "$d/$_.yaml" })
"lf dev start $(Get-Date) $($Cands -join ',')" | Add-Content lab/results/dk.log
& $py lab/league.py --scenario neutral_duel --both --fast --opps lab/_chk/pd_opps.txt --seeds lab/_chk/dk_dev.txt --workers $Workers --out lab/results/dk_dev.jsonl @c *> lab/results/lf_d.log
$rc = $LASTEXITCODE
"lf dev done $(Get-Date) exit $rc" | Add-Content lab/results/dk.log
"exit $rc" | Out-File -Encoding ascii lab/results/lf_dev.done
