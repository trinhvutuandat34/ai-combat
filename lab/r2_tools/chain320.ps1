# chain320 = P3 DESIGN PROBE (lab/FINALS_PLAN.md 11-24 19:53): labwin.py full butterfly games, base p2_regld7 + p3_ab2 /
# p3_st / p3_rl5 on scratchpad bfx_cells.txt (43) then p3probe/broad_cells.txt (47). Rows -> scratchpad p3probe/
# TREE_SET.jsonl (resumable by cell). Arg 1 = workers per labwin run (default 2). Status p3probe/status.txt
param([int]$w = 2)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "D:/ai-combat-sdk2"
$env:PYTHONUNBUFFERED = "1"
$S = "C:\Users\user\AppData\Local\Temp\claude\1a2044d9a90d0571\087eed6c-0a02-4b10-ac3a-3c242fa36bc4\scratchpad"
$sets = @(@('bfx', "$S\bfx_cells.txt"), @('broad', "$S\p3probe\broad_cells.txt"))
$trees = @('p2_regld7', 'p3_ab2', 'p3_st', 'p3_rl5')
# (PowerShell names are case-insensitive: the loop variable must not be $s, which IS $S)
"start w=$w $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii "$S\p3probe\status.txt"
foreach ($set in $sets) {
    foreach ($t in $trees) {
        & $py lab/results/finals_scratch/labwin.py "my_agents/_sweep/finals/p2/$t.yaml" $set[1] "$S\p3probe\$($t)_$($set[0]).jsonl" $w *> "$S\p3probe\$($t)_$($set[0]).log"
        "$t $($set[0]) exit $LASTEXITCODE" | Out-File -Append -Encoding ascii "$S\p3probe\status.txt"
    }
}
"ALL done" | Out-File -Append -Encoding ascii "$S\p3probe\status.txt"
