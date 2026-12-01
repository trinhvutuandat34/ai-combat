# chain308 = FINAL base rows os1f_xp19 (FINALS_PLAN 11-24 FINAL; = scratchpad fin_base.cmd) at BELOW-NORMAL priority, 4 workers. Status lab/results/fin_base_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
(Get-Process -Id $PID).PriorityClass = 'BelowNormal'
foreach ($j in @(@('b2b','back_to_back',''), @('bf','butterfly',''), @('pp','perch_offense','--both'), @('neu','',''))) {
    $a = @('lab/league.py','--out',"lab/results/fin_$($j[0]).jsonl",'--opps','lab/archetypes/fin.txt','--seeds',"lab/_chk/fin_$($j[0])_seeds.txt")
    if ($j[1]) { $a += @('--scenario', $j[1]) }
    if ($j[2]) { $a += $j[2] }
    $a += @('--fast','--workers','4','my_agents/_sweep/finals/os1/os1f_xp19.yaml')
    & $py @a *> "lab/results/fin_$($j[0]).log"
    "$($j[0]) exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/fin_base_status.txt
}
