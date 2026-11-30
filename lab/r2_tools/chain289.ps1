# chain289 = BFLD DEV, bf_nold vs rc3_b2b9 (lab/FINALS_PLAN.md 11-23 00:38 "BFLD"; rules registered before any bf_nold game).
# butterfly, lab/archetypes/scan1.txt (120) x lab/_chk/bfld_dev_seeds.txt (2 fresh), sides alternate, --fast, both trees.
# Score: lab/results/p1a_study/bfldscore.py. Log lab/results/bfld.log ; marker lab/results/bfld_dev.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$b = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"
$c = "my_agents/_sweep/finals/bfld/bf_nold.yaml"
$o = "--workers", "$Workers", "--fast"
"bfld dev (chain289) start $(Get-Date)" | Add-Content lab/results/bfld.log
& $py lab/league.py --scenario butterfly @o --opps lab/archetypes/scan1.txt --seeds lab/_chk/bfld_dev_seeds.txt --out lab/results/bfldd.jsonl $b $c *> lab/results/bfldd.log
$rc = $LASTEXITCODE
"bfld dev done $(Get-Date) exit $rc" | Add-Content lab/results/bfld.log
"exit $rc" | Out-File -Encoding ascii lab/results/bfld_dev.done
