# chain282 = P1A GATE (lab/FINALS_PLAN.md 11-22 15:45 "P1A TURN-IN FIX"; rules registered before any candidate game).
# (a) butterfly rc2_gate_opps x p1a_gate_seeds, sides alternate, --fast (base + LEAD)
# (b) p1a_mirror_opps x p1a_gate_seeds --both, scans (base + LEAD)
# (c) identity: LEAD on the b2b9i_pdef / _patt / _neu cells (b2b9_id_opps, rc2g_pp / rc2g_neu seeds) and back_to_back
#     b2b9_id_opps x b2b9_gate_seeds -> p1ai_*.jsonl, compared with rc3_b2b9's rows in b2b9i_* / b2b9g_b2b
# Log lab/results/p1a.log ; marker lab/results/p1a_gate.done
param([Parameter(Mandatory = $true)][string]$Lead, [int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$k = "lab/_chk"
$b = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"
$i = "$k/b2b9_id_opps.txt"
$o = "--workers", "$Workers", "--fast"
"p1a gate (chain282) start $(Get-Date) lead $Lead" | Add-Content lab/results/p1a.log
$rc = 0
& $py lab/league.py --scenario butterfly @o --opps $k/rc2_gate_opps.txt --seeds $k/p1a_gate_seeds.txt --out lab/results/p1ag_bf.jsonl $b $Lead *> lab/results/p1ag_bf.log; $rc += $LASTEXITCODE
"(a) done $(Get-Date) exit $rc" | Add-Content lab/results/p1a.log
& $py lab/league.py --scenario butterfly --both --workers $Workers --opps $k/p1a_mirror_opps.txt --seeds $k/p1a_gate_seeds.txt --out lab/results/p1ag_m.jsonl $b $Lead *> lab/results/p1ag_m.log; $rc += $LASTEXITCODE
"(b) done $(Get-Date) exit $rc" | Add-Content lab/results/p1a.log
& $py lab/league.py --scenario perch_offense --side red @o --opps $i --seeds $k/rc2g_pp_seeds.txt --out lab/results/p1ai_pdef.jsonl $Lead *> lab/results/p1ai_pdef.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario perch_offense --side blue @o --opps $i --seeds $k/rc2g_pp_seeds.txt --out lab/results/p1ai_patt.jsonl $Lead *> lab/results/p1ai_patt.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario neutral_duel @o --opps $i --seeds $k/rc2g_neu_seeds.txt --out lab/results/p1ai_neu.jsonl $Lead *> lab/results/p1ai_neu.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario back_to_back @o --opps $i --seeds $k/b2b9_gate_seeds.txt --out lab/results/p1ai_b2b.jsonl $Lead *> lab/results/p1ai_b2b.log; $rc += $LASTEXITCODE
"(c) done $(Get-Date) exit sum $rc" | Add-Content lab/results/p1a.log
"exit $rc" | Out-File -Encoding ascii lab/results/p1a_gate.done
