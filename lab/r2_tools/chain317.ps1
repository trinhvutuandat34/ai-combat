# chain317 = FINAL part rows of a gate-PASSED single-mode lead (FINALS_PLAN 11-24 12:30 FINAL composition rule; PD 14:31,
# P2B 13:14): the lead's rows of ITS scenario on the untouched FINAL pool (fin.txt x fin_<x>_seeds, --fast), so the
# combined FINAL read uses them in place of the cmb1_a5rl7 rows of that scenario (finread.py --part).
#   chain317.ps1 pd   -> lead = lab/results/pd_lead.txt,  perch_offense --side red (defence)  -> lab/results/fin_pdef_pd.jsonl
#   chain317.ps1 p2b  -> lead = lab/results/p2b_lead.txt, back_to_back, sides alternate        -> lab/results/fin_b2b_p2b.jsonl
# Marker lab/results/<out>.done. 4 workers.
param([Parameter(Mandatory)][ValidateSet('pd','p2b')][string]$Kind)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
if ($Kind -eq 'pd') {
    $c = (Get-Content lab/results/pd_lead.txt -TotalCount 1).Trim(); $out = 'fin_pdef_pd'
    $a = @('lab/league.py','--out',"lab/results/$out.jsonl",'--opps','lab/archetypes/fin.txt','--seeds','lab/_chk/fin_pp_seeds.txt','--scenario','perch_offense','--side','red','--fast','--workers','4',$c)
} else {
    $c = (Get-Content lab/results/p2b_lead.txt -TotalCount 1).Trim(); $out = 'fin_b2b_p2b'
    $a = @('lab/league.py','--out',"lab/results/$out.jsonl",'--opps','lab/archetypes/fin.txt','--seeds','lab/_chk/fin_b2b_seeds.txt','--scenario','back_to_back','--fast','--workers','4',$c)
}
& $py @a *> "lab/results/$out.log"
"exit $LASTEXITCODE $c" | Out-File -Encoding ascii "lab/results/$out.done"
