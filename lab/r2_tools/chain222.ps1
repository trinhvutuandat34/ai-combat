# R4 T51 part 3 (lab/R4_PLAN.md 11-16 07:10): keeps the user's option "c42_dl as final pick" open - after part 2
# (r4t51b.done) run c42_dl + c51_2rdgh on test3 x the 2 c2 seeds, fast -> lab/results/t51_c2.jsonl (672 games).
# Log lab/results/r4t51.log ; marker lab/results/r4t51c.done
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
while (-not (Test-Path lab/results/r4t51b.done)) { Start-Sleep -Seconds 60 }
"T51 part 3 start $(Get-Date)" | Add-Content lab/results/r4t51.log
& $py lab/league.py --fast --scenario back_to_back --workers 2 --out lab/results/t51_c2.jsonl --opps lab/archetypes/test3.txt --seeds lab/_chk/t51_c2.txt my_agents/_sweep/r4/c42_dl.yaml my_agents/_sweep/r4/c51_2rdgh.yaml *> lab/results/r4t51_c.log
"T51 part 3 done $(Get-Date) exit $LASTEXITCODE" | Add-Content lab/results/r4t51.log
"exit $LASTEXITCODE" | Out-File -Encoding ascii lab/results/r4t51c.done
