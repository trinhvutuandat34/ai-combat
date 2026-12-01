# chain284 = SL slant route GATE (lab/FINALS_PLAN.md 11-22 17:40 "SL SLANT ROUTE"; rules registered before any sl game).
# LEAD vs rc3_b2b9 (both played), rc2_gate_opps (166, disjoint from the dev pool), --fast, fresh sl_gate seeds:
# b2b x sl_gate_b2b, butterfly x sl_gate (alternate), mirror a11_exthi x sl_gatem --both, neutral x sl_gate2,
# perch attack / defence x sl_gate2, headon --both x sl_gate2, then the lab battery of LEAD.
# Score: lab/results/p1a_study/slgate.py LEAD. Log lab/results/slg.log ; marker lab/results/slg.done
param([Parameter(Mandatory = $true)][string]$Lead, [int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$k = "lab/_chk"
$t = @("my_agents/_sweep/finals/rc3/rc3_b2b9.yaml", $Lead)
$f = "--workers", "$Workers", "--fast"
$g = $f + @("--opps", "$k/rc2_gate_opps.txt")
"sl gate (chain284) start $(Get-Date) lead $Lead" | Add-Content lab/results/slg.log
$rc = 0
function Invoke-Leg([string]$out, [string[]]$a) {
    & $py lab/league.py @a --out "lab/results/$out.jsonl" @t *> "lab/results/$out.log"
    $script:rc += $LASTEXITCODE
    "$out done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/slg.log
}
Invoke-Leg "slg_b2b" ($g + @("--scenario", "back_to_back", "--seeds", "$k/sl_gate_b2b_seeds.txt"))
Invoke-Leg "slg_bf" ($g + @("--scenario", "butterfly", "--seeds", "$k/sl_gate_seeds.txt"))
Invoke-Leg "slg_m" ($f + @("--opps", "$k/sl_mirror_opps.txt", "--scenario", "butterfly", "--both", "--seeds", "$k/sl_gatem_seeds.txt"))
Invoke-Leg "slg_neu" ($g + @("--scenario", "neutral_duel", "--seeds", "$k/sl_gate2_seeds.txt"))
Invoke-Leg "slg_patt" ($g + @("--scenario", "perch_offense", "--side", "blue", "--seeds", "$k/sl_gate2_seeds.txt"))
Invoke-Leg "slg_pdef" ($g + @("--scenario", "perch_offense", "--side", "red", "--seeds", "$k/sl_gate2_seeds.txt"))
Invoke-Leg "slg_ho" ($g + @("--scenario", "headon", "--both", "--seeds", "$k/sl_gate2_seeds.txt"))
$name = [IO.Path]::GetFileNameWithoutExtension($Lead)
& $py lab/r2_tools/battery.py $Lead "batt_$name" --workers $Workers *> "lab/results/slg_batt.log"; $rc += $LASTEXITCODE
"battery done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/slg.log
"sl gate done $(Get-Date) exit sum $rc" | Add-Content lab/results/slg.log
"exit $rc" | Out-File -Encoding ascii lab/results/slg.done
