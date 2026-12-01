# R4 loop rung 3 (lab/R4_PLAN.md 6): checkpoint self-play, V23 and bb_tim3k --both vs b2b_self x b2b_dev8. Dev only.
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& $py lab/league.py --fast --out lab/results/b2b_self.jsonl --opps lab/archetypes/b2b_self.txt --seeds lab/seeds/b2b_dev8.txt --scenario back_to_back --both --workers 8 my_agents/SUBMIT_apex_v23.yaml my_agents/_sweep/r4/bb_tim3k.yaml *> lab/results/b2b_self.log
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
"done" | Out-File lab/results/b2b_self.done
