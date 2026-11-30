# chain277 = RC2 GATE, rc2_oc0 vs c62_rc (lab/FINALS_PLAN.md 11-21 08:55; clauses + seeds registered before any gate game).
# Held-out pool lab/_chk/rc2_gate_opps.txt (166, every 2nd line of vbroad8, never used in a lab run) x fresh seeds
# (random 202611214): (a) headon --both; (b) neutral, pdef (perch_offense red), perch attack (blue); (c) identity
# butterfly / back_to_back on nl_opps. Score: scratchpad rc2gate.py. Log lab/results/rc2g.log ; marker lab/results/rc2_gate.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$b = "my_agents/_sweep/finals/rc/c62_rc.yaml"
$c = "my_agents/_sweep/finals/rc2/rc2_oc0.yaml"
$k = "lab/_chk"
$g = "$k/rc2_gate_opps.txt"
"rc2 gate (chain277) start $(Get-Date)" | Add-Content lab/results/rc2g.log
$rc = 0
$o = "--workers", "$Workers", "--fast"
& $py lab/league.py --scenario headon --both @o --opps $g --seeds $k/rc2g_ho_seeds.txt --out lab/results/rc2g_ho.jsonl $b $c *> lab/results/rc2g_ho.log; $rc += $LASTEXITCODE
"(a) headon done $(Get-Date) exit $rc" | Add-Content lab/results/rc2g.log
& $py lab/league.py --scenario neutral_duel @o --opps $g --seeds $k/rc2g_neu_seeds.txt --out lab/results/rc2g_neu.jsonl $b $c *> lab/results/rc2g_neu.log; $rc += $LASTEXITCODE
"(b) neutral done $(Get-Date) exit $rc" | Add-Content lab/results/rc2g.log
& $py lab/league.py --scenario perch_offense --side red @o --opps $g --seeds $k/rc2g_pp_seeds.txt --out lab/results/rc2g_pdef.jsonl $b $c *> lab/results/rc2g_pdef.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side blue @o --opps $g --seeds $k/rc2g_pp_seeds.txt --out lab/results/rc2g_patt.jsonl $b $c *> lab/results/rc2g_patt.log; $rc += $LASTEXITCODE
"(b) perch done $(Get-Date) exit $rc" | Add-Content lab/results/rc2g.log
& $py lab/league.py --scenario butterfly --both @o --opps $k/nl_opps.txt --seeds $k/rc2g_bf_seeds.txt --out lab/results/rc2g_bf.jsonl $b $c *> lab/results/rc2g_bf.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --opps $k/nl_opps.txt --seeds $k/rc2g_b2b_seeds.txt --out lab/results/rc2g_b2b.jsonl $b $c *> lab/results/rc2g_b2b.log; $rc += $LASTEXITCODE
"rc2 gate done $(Get-Date) exit sum $rc" | Add-Content lab/results/rc2g.log
"exit $rc" | Out-File -Encoding ascii lab/results/rc2_gate.done
