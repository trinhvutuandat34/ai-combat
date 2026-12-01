# chain296 = BFHS GATE, LEAD vs rc3_b2b9 (lab/FINALS_PLAN.md 11-23 02:48 "BFHS"; clauses + seeds registered before any
# gate game). (c) identity (LEAD only, vs the rc3_b2b9 rows b2b9i_* / b2b9g_b2b), (a) VAL1 butterfly, (b) broad
# butterfly, (d) lab battery. Launch only on dev QUALIFY with -Lead = the bfhsscore.py LEAD.
# Score: lab/results/p1a_study/bfhsgate.py LEAD. Log lab/results/bfhs.log ; marker lab/results/bfhs_gate.done
param([Parameter(Mandatory = $true)][ValidateSet("bf_hs10", "bf_hs6")][string]$Lead, [int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$k = "lab/_chk"
$b = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"
$c = "my_agents/_sweep/finals/bfhs/$Lead.yaml"
$i = "$k/b2b9_id_opps.txt"
$o = "--workers", "$Workers", "--fast"
"bfhs gate (chain296) start $(Get-Date) lead $Lead" | Add-Content lab/results/bfhs.log
$rc = 0
& $py lab/league.py --scenario perch_offense --side red @o --opps $i --seeds $k/rc2g_pp_seeds.txt --out lab/results/bfhsi_pdef.jsonl $c *> lab/results/bfhsi_pdef.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side blue @o --opps $i --seeds $k/rc2g_pp_seeds.txt --out lab/results/bfhsi_patt.jsonl $c *> lab/results/bfhsi_patt.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario neutral_duel @o --opps $i --seeds $k/rc2g_neu_seeds.txt --out lab/results/bfhsi_neu.jsonl $c *> lab/results/bfhsi_neu.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --opps $i --seeds $k/b2b9_gate_seeds.txt --out lab/results/bfhsi_b2b.jsonl $c *> lab/results/bfhsi_b2b.log; $rc += $LASTEXITCODE
"(c) identity done $(Get-Date) exit sum $rc" | Add-Content lab/results/bfhs.log
& $py lab/league.py --scenario butterfly @o --opps lab/archetypes/val1.txt --seeds $k/bfhs_gate_seeds.txt --out lab/results/bfhsg_val.jsonl $b $c *> lab/results/bfhsg_val.log; $rc += $LASTEXITCODE
"(a) val1 done $(Get-Date) exit sum $rc" | Add-Content lab/results/bfhs.log
& $py lab/league.py --scenario butterfly @o --opps $k/rc2_gate_opps.txt --seeds $k/bfhs_broad_seeds.txt --out lab/results/bfhsg_broad.jsonl $b $c *> lab/results/bfhsg_broad.log; $rc += $LASTEXITCODE
"(b) broad done $(Get-Date) exit sum $rc" | Add-Content lab/results/bfhs.log
& $py lab/r2_tools/battery.py $c batt_$Lead --workers $Workers *> lab/results/bfhs_batt.log; $rc += $LASTEXITCODE
"(d) battery done $(Get-Date) exit sum $rc" | Add-Content lab/results/bfhs.log
"exit $rc" | Out-File -Encoding ascii lab/results/bfhs_gate.done
