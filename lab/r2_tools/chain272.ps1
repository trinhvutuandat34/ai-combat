# Stalemate PROBE (lab/FINALS_PLAN.md 11-20 23:55): st_opps x st_dev, sides alternate, c59_lowguard + brk_a..e.
# Log lab/results/st.log ; marker lab/results/st272.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$k = "my_agents/_sweep/finals/brk"
$c = "my_agents/_sweep/finals/c59_lowguard.yaml", "$k/brk_a.yaml", "$k/brk_b.yaml", "$k/brk_c.yaml", "$k/brk_d.yaml", "$k/brk_e.yaml"
"st probe start $(Get-Date)" | Add-Content lab/results/st.log
& $py lab/league.py --scenario neutral_duel --fast --opps lab/_chk/st_opps.txt --seeds lab/_chk/st_dev.txt --workers $Workers --out lab/results/st_probe.jsonl @c *> lab/results/st_probe.log
$rc = $LASTEXITCODE
"st probe done $(Get-Date) exit $rc" | Add-Content lab/results/st.log
"exit $rc" | Out-File -Encoding ascii lab/results/st272.done
