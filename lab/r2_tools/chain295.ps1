# chain295 = BFHS DEV, bf_hs10 + bf_hs6 vs rc3_b2b9 (lab/FINALS_PLAN.md 11-23 02:48 "BFHS"; rules registered before any
# bf_hs game except the 2 mechanism probes on mx_12 1068954382 blue). butterfly, lab/archetypes/scan1.txt (120) x
# lab/_chk/bfhs_dev_seeds.txt (2 fresh), sides alternate, --fast, 3 trees. Then HARD1 stress (reported): candidates on
# lab/_chk/hard1.txt x hard1_bf_seeds vs the hard1s_bf base rows.
# Score: lab/results/p1a_study/bfhsscore.py. Log lab/results/bfhs.log ; marker lab/results/bfhs_dev.done
param([int]$Workers = 8)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$k = "lab/_chk"
$b = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"
$h10 = "my_agents/_sweep/finals/bfhs/bf_hs10.yaml"
$h6 = "my_agents/_sweep/finals/bfhs/bf_hs6.yaml"
$o = "--workers", "$Workers", "--fast"
"bfhs dev (chain295) start $(Get-Date)" | Add-Content lab/results/bfhs.log
& $py lab/league.py --scenario butterfly @o --opps lab/archetypes/scan1.txt --seeds $k/bfhs_dev_seeds.txt --out lab/results/bfhsd.jsonl $b $h10 $h6 *> lab/results/bfhsd.log
$rc = $LASTEXITCODE
"bfhs dev done $(Get-Date) exit $rc" | Add-Content lab/results/bfhs.log
& $py lab/league.py --scenario butterfly @o --opps $k/hard1.txt --seeds $k/hard1_bf_seeds.txt --out lab/results/hard1c_bf_hs10_bf.jsonl $h10 *> lab/results/hard1c_bf_hs10_bf.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario butterfly @o --opps $k/hard1.txt --seeds $k/hard1_bf_seeds.txt --out lab/results/hard1c_bf_hs6_bf.jsonl $h6 *> lab/results/hard1c_bf_hs6_bf.log; $rc += $LASTEXITCODE
"bfhs stress done $(Get-Date) exit sum $rc" | Add-Content lab/results/bfhs.log
"exit $rc" | Out-File -Encoding ascii lab/results/bfhs_dev.done
