# R4 cycle 47 V (lab/R4_PLAN.md 11-15 14:50, pre-registered): c35_c2nd (c23_dl2dn with no extend-first delay in
# start cell c2) on fresh v3.13 keys, candidate rows only, paired with the existing dl2dn rows of vbroad5.
#   1 c35_c2nd x lab/_chk/c47_vb5c2_cells.txt (vbroad5 non-mx x the 4 c2 seeds of vb5s16 = 448 keys) -> c47_vb5.jsonl
#   2 c35_c2nd x lab/_chk/c47_sx_cells.txt (sdk_ex x sx8, 72 keys, non-fast like the base rows) -> c47_sx.jsonl
# Own result files, no lab mutex. Log lab/results/r4c47.log ; marker lab/results/r4c47v.done
param([int]$Workers = 5)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "$Workers"
$log = "lab/results/r4c47.log"
"start $(Get-Date) workers $Workers" | Out-File -Encoding ascii $log
& $py lab/league.py --fast @bb --out lab/results/c47_vb5.jsonl --cells lab/_chk/c47_vb5c2_cells.txt my_agents/_sweep/r4/c35_c2nd.yaml *> lab/results/r4c47_1.log
"V done $(Get-Date) exit $LASTEXITCODE" | Add-Content $log
& $py lab/league.py @bb --out lab/results/c47_sx.jsonl --cells lab/_chk/c47_sx_cells.txt my_agents/_sweep/r4/c35_c2nd.yaml *> lab/results/r4c47_2.log
"sx done $(Get-Date) exit $LASTEXITCODE" | Add-Content $log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c47v.done
