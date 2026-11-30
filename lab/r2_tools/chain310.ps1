# chain310 = FINAL candidate rows (FINALS_PLAN 11-24 FINAL): CAND = path in lab/results/fin_cand.txt (written when the
# candidate is fixed), 4 workers, normal priority. Rows lab/results/fin_{b2b,bf,pp,neu}_c.jsonl, status lab/results/fin_cand_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
$c = (Get-Content lab/results/fin_cand.txt -TotalCount 1).Trim()
"cand $c" | Out-File -Append -Encoding ascii lab/results/fin_cand_status.txt
# order: the modes the candidate changes first (bf, neu), then the identical-by-construction ones (b2b, pp)
foreach ($j in @(@('bf','butterfly',''), @('neu','',''), @('b2b','back_to_back',''), @('pp','perch_offense','--both'))) {
    $a = @('lab/league.py','--out',"lab/results/fin_$($j[0])_c.jsonl",'--opps','lab/archetypes/fin.txt','--seeds',"lab/_chk/fin_$($j[0])_seeds.txt")
    if ($j[1]) { $a += @('--scenario', $j[1]) }
    if ($j[2]) { $a += $j[2] }
    $a += @('--fast','--workers','4',$c)
    & $py @a *> "lab/results/fin_$($j[0])_c.log"
    "$($j[0]) exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/fin_cand_status.txt
}
