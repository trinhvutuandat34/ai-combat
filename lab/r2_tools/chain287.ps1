# chain287 = RX2 GATE, rx_upbL vs rc3_b2b9 (lab/FINALS_PLAN.md 11-22 22:30 "RX2"; clauses + seeds registered before any gate game).
# (b) identity (rx_upbL only, vs the rc3_b2b9 rows of the rc3_b2b9 gate), (d) held-out a13 family, (a) broad + deck_test,
# (c) lab battery. Score: lab/results/p1a_study/rx2gate.py. Log lab/results/rx2.log ; marker lab/results/rx2_gate.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$k = "lab/_chk"
$b = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"
$c = "my_agents/_sweep/finals/rx/rx_upbL.yaml"
$i = "$k/b2b9_id_opps.txt"
$o = "--workers", "$Workers", "--fast"
"rx2 gate (chain287) start $(Get-Date)" | Add-Content lab/results/rx2.log
$rc = 0
& $py lab/league.py --scenario perch_offense --side red @o --opps $i --seeds $k/rc2g_pp_seeds.txt --out lab/results/rx2i_pdef.jsonl $c *> lab/results/rx2i_pdef.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side blue @o --opps $i --seeds $k/rc2g_pp_seeds.txt --out lab/results/rx2i_patt.jsonl $c *> lab/results/rx2i_patt.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario butterfly --both @o --opps $k/nl_opps.txt --seeds $k/rc2g_bf_seeds.txt --out lab/results/rx2i_bf.jsonl $c *> lab/results/rx2i_bf.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --opps $i --seeds $k/b2b9_gate_seeds.txt --out lab/results/rx2i_b2b.jsonl $c *> lab/results/rx2i_b2b.log; $rc += $LASTEXITCODE
"(b) identity done $(Get-Date) exit $rc" | Add-Content lab/results/rx2.log
& $py lab/league.py --scenario neutral_duel @o --opps lab/archetypes/a13.txt --seeds $k/rx_gated_seeds.txt --out lab/results/rx2g_a13.jsonl $b $c *> lab/results/rx2g_a13.log; $rc += $LASTEXITCODE
"(d) a13 done $(Get-Date) exit $rc" | Add-Content lab/results/rx2.log
& $py lab/league.py --scenario neutral_duel @o --opps lab/archetypes/deck_test.txt --seeds $k/rx_gated_seeds.txt --out lab/results/rx2g_deck.jsonl $b $c *> lab/results/rx2g_deck.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario neutral_duel @o --opps $k/rc2_gate_opps.txt --seeds $k/rx_gate_seeds.txt --out lab/results/rx2g_neu.jsonl $b $c *> lab/results/rx2g_neu.log; $rc += $LASTEXITCODE
"(a) done $(Get-Date) exit $rc" | Add-Content lab/results/rx2.log
& $py lab/r2_tools/battery.py $c batt_rx_upbL --workers $Workers *> lab/results/rx2_batt.log; $rc += $LASTEXITCODE
"(c) battery done $(Get-Date) exit sum $rc" | Add-Content lab/results/rx2.log
"exit $rc" | Out-File -Encoding ascii lab/results/rx2_gate.done
