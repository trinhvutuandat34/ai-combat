# chain276 = RC2 probe (lab/FINALS_PLAN.md 11-21 06:55, rules registered before any RC2 game).
# M: mechanism headon with pass scans; D: dev headon / neutral / pdef / perch attack (--fast) + lab batteries.
# Log lab/results/rc2.log ; marker lab/results/rc2_dev.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$b = "my_agents/_sweep/finals/rc/c62_rc.yaml"
$R = "my_agents/_sweep/finals/rc2"
$V = "$R/rc2_oc0.yaml", "$R/rc2_am.yaml", "$R/rc2_oc0am.yaml"
$k = "lab/_chk"
"rc2 probe (chain276) start $(Get-Date)" | Add-Content lab/results/rc2.log
$rc = 0
$w = "--workers", "$Workers"
$o = "--workers", "$Workers", "--fast"
& $py lab/league.py --scenario headon --both @w --opps $k/rc2_m_opps.txt --seeds $k/rc2_m_seeds.txt --out lab/results/rc2_m.jsonl $b @V *> lab/results/rc2_m.log; $rc += $LASTEXITCODE
"M done $(Get-Date) exit $rc" | Add-Content lab/results/rc2.log
& $py lab/league.py --scenario headon --both @o --opps $k/rc2_dev_opps.txt --seeds $k/rc2_ho_seeds.txt --out lab/results/rc2_ho.jsonl $b @V *> lab/results/rc2_ho.log; $rc += $LASTEXITCODE
"D headon done $(Get-Date) exit $rc" | Add-Content lab/results/rc2.log
& $py lab/league.py --scenario neutral_duel @o --opps $k/rc2_dev_opps.txt --seeds $k/rc2_neu_seeds.txt --out lab/results/rc2_neu.jsonl $b @V *> lab/results/rc2_neu.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side red @o --opps $k/rc2_dev_opps.txt --seeds $k/rc2_pp_seeds.txt --out lab/results/rc2_pdef.jsonl $b @V *> lab/results/rc2_pdef.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side blue @o --opps $k/rc2_dev_opps.txt --seeds $k/rc2_pp_seeds.txt --out lab/results/rc2_patt.jsonl $b @V *> lab/results/rc2_patt.log; $rc += $LASTEXITCODE
"D league done $(Get-Date) exit $rc" | Add-Content lab/results/rc2.log
foreach ($n in "rc2_oc0", "rc2_am", "rc2_oc0am") { & $py lab/r2_tools/battery.py "$R/$n.yaml" "batt_$n" --workers $Workers *> "lab/results/$n.batt.log"; $rc += $LASTEXITCODE }
"rc2 probe done $(Get-Date) exit sum $rc" | Add-Content lab/results/rc2.log
"exit $rc" | Out-File -Encoding ascii lab/results/rc2_dev.done
