# chain275 = c62_rc smoke after the c61 gate (lab/FINALS_PLAN.md 11-21 04:35): c62 = c61 - n13 must play as c59 in
# neutral and as c61 in b2b / pdef (determinism check of the build, not a gate), plus the c62 lab battery.
# Cached rows: sm62_*.jsonl start as copies of g61_low / g61_b2b / g61_pdef. Log lab/results/c62.log ; marker c62_smoke.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$b = "my_agents/_sweep/finals/c59_lowguard.yaml"
$n = "my_agents/_sweep/finals/rc/c61_rc.yaml"
$c = "my_agents/_sweep/finals/rc/c62_rc.yaml"
$k = "lab/_chk"
"c62 smoke (chain275) start $(Get-Date)" | Add-Content lab/results/c62.log
$rc = 0
$o = "--workers", "$Workers", "--fast"
& $py lab/r2_tools/battery.py $c batt_c62_rc --workers $Workers *> lab/results/sm62_batt.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario neutral_duel @o --opps $k/rc_nopps.txt --seeds $k/g61_low.txt --out lab/results/sm62_low.jsonl $b $c *> lab/results/sm62_low.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --opps $k/sm62_b2b_opps.txt --seeds $k/g61_b2b.txt --out lab/results/sm62_b2b.jsonl $b $n $c *> lab/results/sm62_b2b.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side red @o --opps $k/sm62_pd_opps.txt --seeds $k/g61_pd.txt --out lab/results/sm62_pd.jsonl $b $n $c *> lab/results/sm62_pd.log; $rc += $LASTEXITCODE
"c62 smoke done $(Get-Date) exit sum $rc" | Add-Content lab/results/c62.log
"exit $rc" | Out-File -Encoding ascii lab/results/c62_smoke.done
