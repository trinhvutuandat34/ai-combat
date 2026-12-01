# chain269 = chain267 with lfb_lead / lfb_lolead dropped (probe dpts <= 0 = cannot qualify) + lfb_lod (20:05). Lufbery screen (lab/FINALS_PLAN.md 11-20 18:20): DEV pd_opps x dk_dev + PROBE lf_probe_opps x dk_dev, sides
# alternate by seed, lfb_lo / lfb_lod vs lf15s (lf15s rows reused). Marker lab/results/dk269.done
param([int]$Workers = 2)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$d = "my_agents/_sweep/finals/dk"
$c = "$d/lf15s.yaml", "$d/lfb_lo.yaml", "$d/lfb_lod.yaml"
"lfb screen (chain269) start $(Get-Date)" | Add-Content lab/results/dk.log
$rc = 0
& $py lab/league.py --scenario neutral_duel --fast --opps lab/_chk/lf_probe_opps.txt --seeds lab/_chk/dk_dev.txt --workers $Workers --out lab/results/dk_probe.jsonl @c *> lab/results/dk_lfbp.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario neutral_duel --fast --opps lab/_chk/pd_opps.txt --seeds lab/_chk/dk_dev.txt --workers $Workers --out lab/results/dk_dev.jsonl @c *> lab/results/dk_lfbd.log; $rc += $LASTEXITCODE
"lfb screen done $(Get-Date) exit $rc" | Add-Content lab/results/dk.log
"exit $rc" | Out-File -Encoding ascii lab/results/dk269.done
