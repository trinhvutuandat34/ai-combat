# Finals neutral port screen (lab/FINALS_PLAN.md 11-17): V15n / V14n (lab/r2_tools/mk_port.py) vs c54_sk35rgh in
# neutral_duel on the M1 panel (vbroad7 x lab/_chk/fm1_neutral.txt, sides alternating), non-fast. Rows go into
# lab/results/fm1_neutral.jsonl so the c54 M1 rows are reused (league.py skips games already there).
# Log lab/results/fm1port.log ; marker lab/results/fm1port.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$a = "my_agents/_sweep/r4/c54_sk35rgh.yaml", "my_agents/_sweep/port/v15n.yaml", "my_agents/_sweep/port/v14n.yaml"
"port start $(Get-Date) workers $Workers" | Add-Content lab/results/fm1port.log
& $py lab/league.py --scenario neutral_duel --opps lab/archetypes/vbroad7.txt --workers $Workers --seeds lab/_chk/fm1_neutral.txt --out lab/results/fm1_neutral.jsonl @a *> lab/results/fm1port_n.log
$rc = $LASTEXITCODE
"neutral done $(Get-Date) exit $rc" | Add-Content lab/results/fm1port.log
"exit $rc" | Out-File -Encoding ascii lab/results/fm1port.done
