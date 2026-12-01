param([int]$Workers = 8)
# RC3 deck-guard dev (lab/FINALS_PLAN.md 11-21 14:20): P2 stress, P3 dev (registered), then info rows.
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$b = "my_agents/_sweep/finals/rc/c62_rc.yaml"
$r = "my_agents/_sweep/finals/rc3"
$k = "lab/_chk"
"rc3 dev (chain278) start $(Get-Date)" | Add-Content lab/results/rc3.log
$rc = 0; $o = "--workers", "$Workers", "--fast"
& $py lab/league.py --scenario perch_offense --side red @o --opps $k/rc_popps.txt --seeds $k/rc_pseeds.txt --out lab/results/rc3p_pdef.jsonl $b "$r/rc3_dg9.yaml" "$r/rc3_dg11.yaml" *> lab/results/rc3p_pdef.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --opps $k/rc_popps.txt --seeds $k/rc_2seeds.txt --out lab/results/rc3p_b2b.jsonl $b "$r/rc3_dg9.yaml" "$r/rc3_dg11.yaml" *> lab/results/rc3p_b2b.log; $rc += $LASTEXITCODE
"P2 stress done $(Get-Date) exit $rc" | Add-Content lab/results/rc3.log
& $py lab/league.py --scenario perch_offense --side red @o --opps $k/g61_opps.txt --seeds $k/g61_pd.txt --out lab/results/rc3d_pdef.jsonl "$r/rc3_dg9.yaml" "$r/rc3_dg11.yaml" *> lab/results/rc3d_pdef.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --opps $k/g61_half.txt --seeds $k/g61_b2b.txt --out lab/results/rc3d_b2b.jsonl "$r/rc3_dg9.yaml" "$r/rc3_dg11.yaml" *> lab/results/rc3d_b2b.log; $rc += $LASTEXITCODE
"P3 dev done $(Get-Date) exit $rc" | Add-Content lab/results/rc3.log
"exit $rc" | Out-File -Encoding ascii lab/results/rc3_dev.done
& $py lab/league.py --scenario perch_offense --side red @o --opps $k/g61_opps.txt --seeds $k/g61_pd.txt --out lab/results/rc3i_pdef.jsonl "$r/rc3_oc0dg9.yaml" *> lab/results/rc3i_pdef.log; $rc += $LASTEXITCODE
"info oc0dg9 pdef done $(Get-Date) exit $rc" | Add-Content lab/results/rc3.log
