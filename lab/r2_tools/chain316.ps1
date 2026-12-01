# chain316 = P2B GATE (FINALS_PLAN 11-24 13:14) on the DEV lead in lab/results/p2b_lead.txt (first line = tree path).
# (a) p2val x p2b_gate_seeds back_to_back, sides alternate (n 416 / tree) -> lab/results/p2bg_val_c.jsonl (lead; base
# rows p2bg_val.jsonl by chain319); (b) p2_sa2_opps x p2b_gate_sa2_seeds back_to_back --both (n 64 / tree) ->
# p2bg_sa2_c.jsonl (base p2bg_sa2.jsonl by chain319); (c) lead on
# lab/_chk/p2b_id_cells.txt (120 non-b2b cells) -> p2bg_id_c.jsonl; (d) battery -> batt_<lead>.json. 4 workers.
# Status lab/results/p2bg_status.txt. Verdict: gatecheck.py p2b LEAD
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
$b = "my_agents/_sweep/finals/os1/os1f_xp19.yaml"
$c = (Get-Content lab/results/p2b_lead.txt -TotalCount 1).Trim()
$n = [System.IO.Path]::GetFileNameWithoutExtension($c)
"lead $c" | Out-File -Append -Encoding ascii lab/results/p2bg_status.txt
# LEAD rows only (the os1f_xp19 base rows of (a) / (b) are played by chain319 into p2bg_val / p2bg_sa2; one writer per
# file); the gate waits for them below before the verdict stage (Gd) is written
& $py lab/league.py --out lab/results/p2bg_val_c.jsonl --opps lab/archetypes/p2val.txt --seeds lab/_chk/p2b_gate_seeds.txt --scenario back_to_back --fast --workers 4 $c *> lab/results/p2bg_val_c.log
"Ga exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p2bg_status.txt
& $py lab/league.py --out lab/results/p2bg_sa2_c.jsonl --opps lab/_chk/p2_sa2_opps.txt --seeds lab/_chk/p2b_gate_sa2_seeds.txt --scenario back_to_back --both --fast --workers 4 $c *> lab/results/p2bg_sa2_c.log
"Gb exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p2bg_status.txt
& $py lab/league.py --out lab/results/p2bg_id_c.jsonl --cells lab/_chk/p2b_id_cells.txt --fast --workers 4 $c *> lab/results/p2bg_id_c.log
"Gc exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/p2bg_status.txt
& $py lab/r2_tools/battery.py $c "batt_$n" --workers 4 *> "lab/results/batt_$n.log"
$bx = $LASTEXITCODE
# the verdict (daemon, on "Gd exit") needs the base rows of (a) / (b) too
while (-not ((Test-Path lab/results/p2bg_base_status.txt) -and (Select-String -Path lab/results/p2bg_base_status.txt -Pattern 'Bb exit' -SimpleMatch -Quiet))) { Start-Sleep -Seconds 30 }
"Gd exit $bx" | Out-File -Append -Encoding ascii lab/results/p2bg_status.txt
