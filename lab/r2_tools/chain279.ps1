# chain279 = RC3 b2b-only GATE, rc3_b2b9 vs c62_rc (lab/FINALS_PLAN.md 11-21 23:40; clauses + seeds registered before any gate game).
# (b) identity smoke first (rc3_b2b9 only, vs c62's rc2g rows), then (a) back_to_back rc2_gate_opps x b2b9_gate_seeds, both trees.
# Score: scratchpad b2b9score.py. Log lab/results/b2b9g.log ; marker lab/results/b2b9_gate.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$b = "my_agents/_sweep/finals/rc/c62_rc.yaml"
$c = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"
$k = "lab/_chk"
$i = "$k/b2b9_id_opps.txt"
"b2b9 gate (chain279) start $(Get-Date)" | Add-Content lab/results/b2b9g.log
$rc = 0
$o = "--workers", "$Workers", "--fast"
& $py lab/league.py --scenario perch_offense --side red @o --opps $i --seeds $k/rc2g_pp_seeds.txt --out lab/results/b2b9i_pdef.jsonl $c *> lab/results/b2b9i_pdef.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side blue @o --opps $i --seeds $k/rc2g_pp_seeds.txt --out lab/results/b2b9i_patt.jsonl $c *> lab/results/b2b9i_patt.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario neutral_duel @o --opps $i --seeds $k/rc2g_neu_seeds.txt --out lab/results/b2b9i_neu.jsonl $c *> lab/results/b2b9i_neu.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario butterfly --both @o --opps $k/nl_opps.txt --seeds $k/rc2g_bf_seeds.txt --out lab/results/b2b9i_bf.jsonl $c *> lab/results/b2b9i_bf.log; $rc += $LASTEXITCODE
"(b) identity done $(Get-Date) exit $rc" | Add-Content lab/results/b2b9g.log
& $py lab/league.py --scenario back_to_back @o --opps $k/rc2_gate_opps.txt --seeds $k/b2b9_gate_seeds.txt --out lab/results/b2b9g_b2b.jsonl $b $c *> lab/results/b2b9g_b2b.log; $rc += $LASTEXITCODE
"(a) b2b gate done $(Get-Date) exit sum $rc" | Add-Content lab/results/b2b9g.log
"exit $rc" | Out-File -Encoding ascii lab/results/b2b9_gate.done
