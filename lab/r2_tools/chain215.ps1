# R4 cycle 48 V48 then T48 (lab/R4_PLAN.md 11-15 18:02, pre-registered). -Pick = the probe's pick (c48_tdvh70 / c48_tdvh100).
#   V48: pick x lab/_chk/c48_vb5c0_cells.txt (vbroad5 x 4 c0 seeds, 664 keys; dl2dn rows exist) -> lab/results/c48_vb5.jsonl
#   T48 (-Stage T, only after V48 passes): c23_dl2dn + pick x test3 x c46t_c0s8 -> lab/results/c48_t3.jsonl
# Log lab/results/r4c48.log (appended) ; markers lab/results/r4c48v.done / r4c48t.done
param([string]$Pick, [string]$Stage = "V", [int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$bb = "--fast", "--scenario", "back_to_back", "--workers", "$Workers"
$log = "lab/results/r4c48.log"
"$Stage start $(Get-Date) pick $Pick workers $Workers" | Add-Content $log
if ($Stage -eq "V") {
    & $py lab/league.py @bb --out lab/results/c48_vb5.jsonl --cells lab/_chk/c48_vb5c0_cells.txt "my_agents/_sweep/r4/$Pick.yaml" *> lab/results/r4c48_v.log
    "V done $(Get-Date) exit $LASTEXITCODE" | Add-Content $log
    "exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c48v.done
} else {
    & $py lab/league.py @bb --out lab/results/c48_t3.jsonl --opps lab/archetypes/test3.txt --seeds lab/_chk/c46t_c0s8.txt my_agents/_sweep/r4/c23_dl2dn.yaml "my_agents/_sweep/r4/$Pick.yaml" *> lab/results/r4c48_t.log
    "T done $(Get-Date) exit $LASTEXITCODE" | Add-Content $log
    "exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4c48t.done
}
