# chain274 = c61_rc GATE vs c59_lowguard (lab/FINALS_PLAN.md 11-21 03:00, clauses registered before any gate game).
# (a) pdef, (c) neutral low band, (b) b2b, (e) identity perch attack / butterfly, (f) lab battery, (d) neutral broad.
# Log lab/results/c61.log ; marker lab/results/c61_gate.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$b = "my_agents/_sweep/finals/c59_lowguard.yaml"
$c = "my_agents/_sweep/finals/rc/c61_rc.yaml"
$k = "lab/_chk"
"c61 gate (chain274) start $(Get-Date)" | Add-Content lab/results/c61.log
$rc = 0
$o = "--workers", "$Workers", "--fast"
& $py lab/league.py --scenario perch_offense --side red @o --opps $k/g61_opps.txt --seeds $k/g61_pd.txt --out lab/results/g61_pdef.jsonl $b $c *> lab/results/g61_pdef.log; $rc += $LASTEXITCODE
"(a) done $(Get-Date) exit $rc" | Add-Content lab/results/c61.log
& $py lab/league.py --scenario neutral_duel @o --opps $k/rc_nopps.txt --seeds $k/g61_low.txt --out lab/results/g61_low.jsonl $b $c *> lab/results/g61_low.log; $rc += $LASTEXITCODE
"(c) done $(Get-Date) exit $rc" | Add-Content lab/results/c61.log
& $py lab/league.py --scenario back_to_back @o --opps $k/g61_half.txt --seeds $k/g61_b2b.txt --out lab/results/g61_b2b.jsonl $b $c *> lab/results/g61_b2b.log; $rc += $LASTEXITCODE
"(b) done $(Get-Date) exit $rc" | Add-Content lab/results/c61.log
& $py lab/league.py --scenario perch_offense --side blue @o --opps $k/nl_opps.txt --seeds $k/g61_id.txt --out lab/results/g61_idpa.jsonl $b $c *> lab/results/g61_idpa.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario butterfly --both @o --opps $k/nl_opps.txt --seeds $k/g61_id.txt --out lab/results/g61_idbf.jsonl $b $c *> lab/results/g61_idbf.log; $rc += $LASTEXITCODE
& $py lab/r2_tools/battery.py $c batt_c61_rc --workers $Workers *> lab/results/g61_batt.log; $rc += $LASTEXITCODE
"(e)(f) done $(Get-Date) exit $rc" | Add-Content lab/results/c61.log
& $py lab/league.py --scenario neutral_duel @o --opps $k/g61_opps.txt --seeds $k/g61_neu.txt --out lab/results/g61_neu.jsonl $b $c *> lab/results/g61_neu.log; $rc += $LASTEXITCODE
"c61 gate done $(Get-Date) exit sum $rc" | Add-Content lab/results/c61.log
"exit $rc" | Out-File -Encoding ascii lab/results/c61_gate.done
