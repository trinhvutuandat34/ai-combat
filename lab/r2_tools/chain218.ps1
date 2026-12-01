# R4 cycle 51 confirmation (lab/R4_PLAN.md 11-15 22:10 rule; launch only after the exploration picks a variant):
#   1 c23_dl2dn + pick x run1 x run_s4b, non-fast -> lab/results/c51_conf.jsonl (192 pairs)
#   2 pick x lab/_chk/c51_reg_cells.txt (400 vbroad5 keys, base rows in vbroad5.jsonl), fast -> lab/results/c51_reg.jsonl
# Log lab/results/r4c51.log (appended) ; marker lab/results/r4c51c.done
param([Parameter(Mandatory)][string]$Pick, [int]$Workers = 3)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--scenario", "back_to_back", "--workers", "$Workers"
"confirm start $(Get-Date) pick $Pick workers $Workers" | Add-Content lab/results/r4c51.log
& $py lab/league.py --out lab/results/c51_conf.jsonl --opps lab/archetypes/run1.txt --seeds lab/_chk/run_s4b.txt @bb my_agents/_sweep/r4/c23_dl2dn.yaml "my_agents/_sweep/r4/$Pick.yaml" *> lab/results/r4c51_c.log
"confirm run1 done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c51.log
& $py lab/league.py --fast --out lab/results/c51_reg.jsonl --cells lab/_chk/c51_reg_cells.txt @bb "my_agents/_sweep/r4/$Pick.yaml" *> lab/results/r4c51_r.log
"confirm reg done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4c51.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c51c.done
