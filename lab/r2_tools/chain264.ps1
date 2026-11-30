# Finals neutral re-ticked recovery split screen (lab/FINALS_PLAN.md 11-20 14:40): crash panel, probe, dev for dk_t15s /
# lf15s. Rows already present are reused. Log lab/results/dk.log ; marker lab/results/dk264.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$d = "my_agents/_sweep/finals/dk"; $b = "my_agents/_sweep/finals/c57_nostab.yaml"; $c8 = "my_agents/_sweep/finals/c58_deckrun.yaml"
"chain264 start $(Get-Date)" | Add-Content lab/results/dk.log
$rc = 0
& $py lab/league.py --fast --cells lab/_chk/dk_crash_cells.txt --workers $Workers --out lab/results/dk_crash.jsonl $b $c8 $d/dk_t15s.yaml $d/lf15s.yaml *> lab/results/dk264_c.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario neutral_duel --both --fast --opps lab/_chk/lf_probe_opps.txt --seeds lab/_chk/dk_dev.txt --workers $Workers --out lab/results/dk_probe.jsonl $b $d/dk_t15s.yaml $d/lf15s.yaml *> lab/results/dk264_p.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario neutral_duel --both --fast --opps lab/_chk/pd_opps.txt --seeds lab/_chk/dk_dev.txt --workers $Workers --out lab/results/dk_dev.jsonl $b $d/dk_t15s.yaml $d/lf15s.yaml *> lab/results/dk264_d.log; $rc += $LASTEXITCODE
"chain264 done $(Get-Date) exit $rc" | Add-Content lab/results/dk.log
"exit $rc" | Out-File -Encoding ascii lab/results/dk264.done
