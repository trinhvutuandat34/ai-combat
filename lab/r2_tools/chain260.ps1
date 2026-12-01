# Finals neutral deck-guard refinement (dk_s15 / dk_n15) (lab/FINALS_PLAN.md 11-20): probe + dev on the dk dev seeds (c57 / dk_a15
# rows already in the files are reused). Log lab/results/dk.log ; marker lab/results/$n.done
param([string]$Cand = "my_agents/_sweep/finals/dk/dk_n15.yaml", [int]$Workers = 4)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$b = "my_agents/_sweep/finals/c57_nostab.yaml"
$s = $Cand; $n = [IO.Path]::GetFileNameWithoutExtension($Cand)
"$n start $(Get-Date)" | Add-Content lab/results/dk.log
$rc = 0
& $py lab/league.py --scenario neutral_duel --both --fast --opps lab/_chk/dk_probe_opps.txt --seeds lab/_chk/dk_dev.txt --workers $Workers --out lab/results/dk_probe.jsonl $b $s *> lab/results/dks_p.log; $rc += $LASTEXITCODE
& $py lab/league.py --scenario neutral_duel --both --fast --opps lab/_chk/pd_opps.txt --seeds lab/_chk/dk_dev.txt --workers $Workers --out lab/results/dk_dev.jsonl $b $s *> lab/results/dks_d.log; $rc += $LASTEXITCODE
"$n done $(Get-Date) exit $rc" | Add-Content lab/results/dk.log
"exit $rc" | Out-File -Encoding ascii lab/results/$n.done
