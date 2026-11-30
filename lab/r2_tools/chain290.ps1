# chain290 = BFLD GATE, bf_nold vs rc3_b2b9 (lab/FINALS_PLAN.md 11-23 00:38 "BFLD"; clauses + seeds registered before any gate game).
# (c) identity (bf_nold only, vs the rc3_b2b9 rows b2b9i_* / b2b9g_b2b), (a) VAL1 butterfly, (b) broad butterfly, (d) lab battery.
# Launch only on dev QUALIFY. Score: lab/results/p1a_study/bfldgate.py. Log lab/results/bfld.log ; marker lab/results/bfld_gate.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$k = "lab/_chk"
$b = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"
$c = "my_agents/_sweep/finals/bfld/bf_nold.yaml"
$i = "$k/b2b9_id_opps.txt"
$o = "--workers", "$Workers", "--fast"
"bfld gate (chain290) start $(Get-Date)" | Add-Content lab/results/bfld.log
$rc = 0
& $py lab/league.py --scenario perch_offense --side red @o --opps $i --seeds $k/rc2g_pp_seeds.txt --out lab/results/bfldi_pdef.jsonl $c *> lab/results/bfldi_pdef.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side blue @o --opps $i --seeds $k/rc2g_pp_seeds.txt --out lab/results/bfldi_patt.jsonl $c *> lab/results/bfldi_patt.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario neutral_duel @o --opps $i --seeds $k/rc2g_neu_seeds.txt --out lab/results/bfldi_neu.jsonl $c *> lab/results/bfldi_neu.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --opps $i --seeds $k/b2b9_gate_seeds.txt --out lab/results/bfldi_b2b.jsonl $c *> lab/results/bfldi_b2b.log; $rc += $LASTEXITCODE
"(c) identity done $(Get-Date) exit sum $rc" | Add-Content lab/results/bfld.log
& $py lab/league.py --scenario butterfly @o --opps lab/archetypes/val1.txt --seeds $k/bfld_gate_seeds.txt --out lab/results/bfldg_val.jsonl $b $c *> lab/results/bfldg_val.log; $rc += $LASTEXITCODE
"(a) val1 done $(Get-Date) exit sum $rc" | Add-Content lab/results/bfld.log
& $py lab/league.py --scenario butterfly @o --opps $k/rc2_gate_opps.txt --seeds $k/bfld_broad_seeds.txt --out lab/results/bfldg_broad.jsonl $b $c *> lab/results/bfldg_broad.log; $rc += $LASTEXITCODE
"(b) broad done $(Get-Date) exit sum $rc" | Add-Content lab/results/bfld.log
& $py lab/r2_tools/battery.py $c batt_bf_nold --workers $Workers *> lab/results/bfld_batt.log; $rc += $LASTEXITCODE
"(d) battery done $(Get-Date) exit sum $rc" | Add-Content lab/results/bfld.log
"exit $rc" | Out-File -Encoding ascii lab/results/bfld_gate.done
