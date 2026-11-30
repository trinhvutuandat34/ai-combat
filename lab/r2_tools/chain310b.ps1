# chain310b = FINAL candidate rows, resume of chain310 after the 11-24 18:20 reboot: back_to_back then perch --both only
# (bf + neu complete). These rows are identical to os1f_xp19 by construction (child 0-3 / perch subtree unchanged;
# identity gates 216 + 168 cells), so they run at BELOW-NORMAL priority behind the DEV / GATE work.
# CAND = first line of lab/results/fin_cand.txt. 2 workers. Status lab/results/fin_cand_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
(Get-Process -Id $PID).PriorityClass = 'BelowNormal'
$c = (Get-Content lab/results/fin_cand.txt -TotalCount 1).Trim()
foreach ($j in @(@('b2b','back_to_back',''), @('pp','perch_offense','--both'))) {
    $a = @('lab/league.py','--out',"lab/results/fin_$($j[0])_c.jsonl",'--opps','lab/archetypes/fin.txt','--seeds',"lab/_chk/fin_$($j[0])_seeds.txt")
    if ($j[1]) { $a += @('--scenario', $j[1]) }
    if ($j[2]) { $a += $j[2] }
    $a += @('--fast','--workers','2',$c)
    & $py @a *> "lab/results/fin_$($j[0])_c.log"
    "$($j[0]) exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/fin_cand_status.txt
}
