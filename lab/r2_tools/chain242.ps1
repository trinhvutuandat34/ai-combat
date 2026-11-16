# Finals measurement M1 (lab/FINALS_PLAN.md 11-16): c54_sk35rgh vs ApexV23 in neutral_duel, butterfly, perch_offense
# on lab/archetypes/vbroad7.txt, non-fast. Log lab/results/fm1.log ; marker lab/results/fm1.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$a = "my_agents/_sweep/r4/c54_sk35rgh.yaml", "my_agents/SUBMIT_apex_v23.yaml"
$o = "--opps", "lab/archetypes/vbroad7.txt", "--workers", "$Workers"
"M1 start $(Get-Date) workers $Workers" | Add-Content lab/results/fm1.log
& $py lab/league.py --scenario neutral_duel @o --seeds lab/_chk/fm1_neutral.txt --out lab/results/fm1_neutral.jsonl @a *> lab/results/fm1_n.log
"neutral done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/fm1.log
& $py lab/league.py --scenario butterfly --both @o --seeds lab/_chk/fm1_bfly.txt --out lab/results/fm1_bfly.jsonl @a *> lab/results/fm1_b.log
"butterfly done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/fm1.log
& $py lab/league.py --scenario perch_offense --both @o --seeds lab/_chk/fm1_perch.txt --out lab/results/fm1_perch.jsonl @a *> lab/results/fm1_p.log
"perch done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/fm1.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/fm1.done
