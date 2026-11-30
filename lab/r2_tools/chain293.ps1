# chain293 = PDLD GATE, pd_nold vs rc3_b2b9 (lab/FINALS_PLAN.md 11-23 01:13 "PDLD"; clauses + seeds registered before any gate game).
# (c) identity (pd_nold only, vs the rc3_b2b9 rows b2b9i_* / b2b9g_b2b), (a) VAL1 perch defence, (b) broad perch defence, (d) lab battery.
# Launch only on dev QUALIFY. Score: lab/results/p1a_study/pdldgate.py. Log lab/results/pdld.log ; marker lab/results/pdld_gate.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$k = "lab/_chk"
$b = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"
$c = "my_agents/_sweep/finals/bfld/pd_nold.yaml"
$i = "$k/b2b9_id_opps.txt"
$o = "--workers", "$Workers", "--fast"
"pdld gate (chain293) start $(Get-Date)" | Add-Content lab/results/pdld.log
$rc = 0
& $py lab/league.py --scenario neutral_duel @o --opps $i --seeds $k/rc2g_neu_seeds.txt --out lab/results/pdldi_neu.jsonl $c *> lab/results/pdldi_neu.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side blue @o --opps $i --seeds $k/rc2g_pp_seeds.txt --out lab/results/pdldi_patt.jsonl $c *> lab/results/pdldi_patt.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario butterfly --both @o --opps $k/nl_opps.txt --seeds $k/rc2g_bf_seeds.txt --out lab/results/pdldi_bf.jsonl $c *> lab/results/pdldi_bf.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --opps $i --seeds $k/b2b9_gate_seeds.txt --out lab/results/pdldi_b2b.jsonl $c *> lab/results/pdldi_b2b.log; $rc += $LASTEXITCODE
"(c) identity done $(Get-Date) exit sum $rc" | Add-Content lab/results/pdld.log
& $py lab/league.py --scenario perch_offense --side red @o --opps lab/archetypes/val1.txt --seeds $k/pdld_gate_seeds.txt --out lab/results/pdldg_val.jsonl $b $c *> lab/results/pdldg_val.log; $rc += $LASTEXITCODE
"(a) val1 done $(Get-Date) exit sum $rc" | Add-Content lab/results/pdld.log
& $py lab/league.py --scenario perch_offense --side red @o --opps $k/rc2_gate_opps.txt --seeds $k/pdld_broad_seeds.txt --out lab/results/pdldg_broad.jsonl $b $c *> lab/results/pdldg_broad.log; $rc += $LASTEXITCODE
"(b) broad done $(Get-Date) exit sum $rc" | Add-Content lab/results/pdld.log
& $py lab/r2_tools/battery.py $c batt_pd_nold --workers $Workers *> lab/results/pdld_batt.log; $rc += $LASTEXITCODE
"(d) battery done $(Get-Date) exit sum $rc" | Add-Content lab/results/pdld.log
"exit $rc" | Out-File -Encoding ascii lab/results/pdld_gate.done
