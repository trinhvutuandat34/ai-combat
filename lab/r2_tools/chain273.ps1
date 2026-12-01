# chain273 = RC1 recovery-fix PROBE (lab/FINALS_PLAN.md 11-21 01:30, rules registered there before any game).
# A neutral (n_lvl20 / n_lvl35 / n13 vs c59 on rc_nopps x st_dev, base st_opps rows prefilled);
# B port (rc_root / rc_all vs c59): perch attack, perch defence, butterfly, b2b, lab battery.
# Log lab/results/rc.log ; marker lab/results/rc273.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$b = "my_agents/_sweep/finals/c59_lowguard.yaml"
$R = "my_agents/_sweep/finals/rc"
"rc probe (chain273) start $(Get-Date)" | Add-Content lab/results/rc.log
$rc = 0
$o = "--workers", "$Workers", "--fast"
& $py lab/league.py --scenario perch_offense --side blue @o --opps lab/_chk/rc_popps.txt --seeds lab/_chk/rc_pseeds.txt --out lab/results/rc_patt.jsonl $b "$R/rc_root.yaml" "$R/rc_all.yaml" *> lab/results/rc_patt.log; $rc += $LASTEXITCODE
"B1 done $(Get-Date) exit $rc" | Add-Content lab/results/rc.log
& $py lab/league.py --scenario perch_offense --side red @o --opps lab/_chk/nl_opps.txt --seeds lab/_chk/rc_pseeds.txt --out lab/results/rc_pdef.jsonl $b "$R/rc_all.yaml" *> lab/results/rc_pdef.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario butterfly --both @o --opps lab/_chk/nl_opps.txt --seeds lab/_chk/rc_bseeds.txt --out lab/results/rc_bfly.jsonl $b "$R/rc_all.yaml" *> lab/results/rc_bfly.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --opps lab/_chk/nl_opps.txt --seeds lab/_chk/rc_2seeds.txt --out lab/results/rc_b2b.jsonl $b "$R/rc_all.yaml" *> lab/results/rc_b2b.log; $rc += $LASTEXITCODE
"B2-B4 done $(Get-Date) exit $rc" | Add-Content lab/results/rc.log
& $py lab/r2_tools/battery.py "$R/rc_root.yaml" batt_rc_root --workers $Workers *> lab/results/rc_batt1.log; $rc += $LASTEXITCODE
& $py lab/r2_tools/battery.py "$R/rc_all.yaml" batt_rc_all --workers $Workers *> lab/results/rc_batt2.log; $rc += $LASTEXITCODE
"B5 done $(Get-Date) exit $rc" | Add-Content lab/results/rc.log
& $py lab/league.py --scenario neutral_duel @o --opps lab/_chk/rc_nopps.txt --seeds lab/_chk/st_dev.txt --out lab/results/rc_neu.jsonl $b "$R/n_lvl20.yaml" "$R/n_lvl35.yaml" "$R/n13.yaml" *> lab/results/rc_neu.log; $rc += $LASTEXITCODE
"rc probe done $(Get-Date) exit sum $rc" | Add-Content lab/results/rc.log
"exit $rc" | Out-File -Encoding ascii lab/results/rc273.done
