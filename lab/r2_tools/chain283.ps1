# chain283 = SL slant route DEV (lab/FINALS_PLAN.md 11-22 17:40 "SL SLANT ROUTE"; rules registered before any sl game).
# -Stage 1a: back_to_back x sl_dev_b2b | 1b: butterfly x sl_dev (alternate) + a11_exthi x sl_devm --both |
# 1c: neutral_duel x sl_dev, perch attack / defence x sl_dev2, headon --both x sl_dev2. rc2_dev_opps, --fast,
# base rc3_b2b9 + -Trees (comma-separated yaml paths). Score: lab/results/p1a_study/slscore.py
# Log lab/results/sld.log ; marker lab/results/sld_<stage>.done
param([Parameter(Mandatory = $true)][ValidateSet("1a", "1b", "1c")][string]$Stage,
      [Parameter(Mandatory = $true)][string]$Trees, [int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$k = "lab/_chk"
$t = @("my_agents/_sweep/finals/rc3/rc3_b2b9.yaml") + $Trees.Split(",")
$f = "--workers", "$Workers", "--fast"
$d = $f + @("--opps", "$k/rc2_dev_opps.txt")
"sl dev $Stage (chain283) start $(Get-Date) trees $($t -join ' ')" | Add-Content lab/results/sld.log
$rc = 0
function Invoke-Leg([string]$out, [string[]]$a) {
    & $py lab/league.py @a --out "lab/results/$out.jsonl" @t *> "lab/results/$out.log"
    $script:rc += $LASTEXITCODE
    "$out done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/sld.log
}
if ($Stage -eq "1a") {
    Invoke-Leg "sld_b2b" ($d + @("--scenario", "back_to_back", "--seeds", "$k/sl_dev_b2b_seeds.txt"))
}
if ($Stage -eq "1b") {
    Invoke-Leg "sld_bf" ($d + @("--scenario", "butterfly", "--seeds", "$k/sl_dev_seeds.txt"))
    Invoke-Leg "sld_m" ($f + @("--opps", "$k/sl_mirror_opps.txt", "--scenario", "butterfly", "--both", "--seeds", "$k/sl_devm_seeds.txt"))
}
if ($Stage -eq "1c") {
    Invoke-Leg "sld_neu" ($d + @("--scenario", "neutral_duel", "--seeds", "$k/sl_dev_seeds.txt"))
    Invoke-Leg "sld_patt" ($d + @("--scenario", "perch_offense", "--side", "blue", "--seeds", "$k/sl_dev2_seeds.txt"))
    Invoke-Leg "sld_pdef" ($d + @("--scenario", "perch_offense", "--side", "red", "--seeds", "$k/sl_dev2_seeds.txt"))
    Invoke-Leg "sld_ho" ($d + @("--scenario", "headon", "--both", "--seeds", "$k/sl_dev2_seeds.txt"))
}
"sl dev $Stage done $(Get-Date) exit sum $rc" | Add-Content lab/results/sld.log
"exit $rc" | Out-File -Encoding ascii "lab/results/sld_$Stage.done"
