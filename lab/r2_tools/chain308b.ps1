# chain308b = FINAL base rows os1f_xp19, resume of chain308 (FINALS_PLAN 11-24 FINAL) with neutral FIRST (the decision rows:
# the candidate differs from os1f_xp19 only in neutral + butterfly; butterfly base rows are complete), then perch
# --both (resume by hash). Same args / same games as chain308. 5 workers. Status lab/results/fin_base_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
$b = "my_agents/_sweep/finals/os1/os1f_xp19.yaml"
foreach ($j in @(@('neu','',''), @('pp','perch_offense','--both'))) {
    $a = @('lab/league.py','--out',"lab/results/fin_$($j[0]).jsonl",'--opps','lab/archetypes/fin.txt','--seeds',"lab/_chk/fin_$($j[0])_seeds.txt")
    if ($j[1]) { $a += @('--scenario', $j[1]) }
    if ($j[2]) { $a += $j[2] }
    $a += @('--fast','--workers','5',$b)
    & $py @a *> "lab/results/fin_$($j[0])_b.log"
    "$($j[0]) exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/fin_base_status.txt
}
