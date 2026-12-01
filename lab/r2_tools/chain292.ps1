# chain292 = PDLD DEV, pd_nold vs rc3_b2b9 (lab/FINALS_PLAN.md 11-23 01:13 "PDLD"; rules registered before any pd_nold game).
# perch_offense --side red (perch defence), lab/archetypes/scan1.txt (120) x lab/_chk/pdld_dev_seeds.txt (2 fresh), --fast, both trees.
# Score: lab/results/p1a_study/pdldscore.py. Log lab/results/pdld.log ; marker lab/results/pdld_dev.done
param([int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$b = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"
$c = "my_agents/_sweep/finals/bfld/pd_nold.yaml"
$o = "--workers", "$Workers", "--fast"
"pdld dev (chain292) start $(Get-Date)" | Add-Content lab/results/pdld.log
& $py lab/league.py --scenario perch_offense --side red @o --opps lab/archetypes/scan1.txt --seeds lab/_chk/pdld_dev_seeds.txt --out lab/results/pdldd.jsonl $b $c *> lab/results/pdldd.log
$rc = $LASTEXITCODE
"pdld dev done $(Get-Date) exit $rc" | Add-Content lab/results/pdld.log
"exit $rc" | Out-File -Encoding ascii lab/results/pdld_dev.done
