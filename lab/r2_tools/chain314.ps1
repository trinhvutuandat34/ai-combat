# chain314 = PD GATE (FINALS_PLAN 11-24 14:31) on the DEV lead in lab/results/pd_lead.txt (first line = tree path).
# (a) pd_gate_a (332) base + lead -> lab/results/pdg_a.jsonl; (b) pd_gate_b (64) -> pdg_b.jsonl; (c) lead on
# lab/_chk/pd_id_cells.txt (168 non-pdef cells) -> pdg_id_c.jsonl; (d) battery -> batt_<lead>.json. 4 workers.
# Status lab/results/pdg_status.txt. Score: pdscore.py gate LEAD (+ battery >= 117)
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUNBUFFERED = "1"
$b = "my_agents/_sweep/finals/os1/os1f_xp19.yaml"
$c = (Get-Content lab/results/pd_lead.txt -TotalCount 1).Trim()
$n = [System.IO.Path]::GetFileNameWithoutExtension($c)
"lead $c" | Out-File -Append -Encoding ascii lab/results/pdg_status.txt
& $py lab/league.py --out lab/results/pdg_a.jsonl --cells lab/_chk/pd_gate_a.txt --fast --workers 4 $b $c *> lab/results/pdg_a.log
"Ga exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/pdg_status.txt
& $py lab/league.py --out lab/results/pdg_b.jsonl --cells lab/_chk/pd_gate_b.txt --fast --workers 4 $b $c *> lab/results/pdg_b.log
"Gb exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/pdg_status.txt
& $py lab/league.py --out lab/results/pdg_id_c.jsonl --cells lab/_chk/pd_id_cells.txt --fast --workers 4 $c *> lab/results/pdg_id_c.log
"Gc exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/pdg_status.txt
& $py lab/r2_tools/battery.py $c "batt_$n" --workers 4 *> "lab/results/batt_$n.log"
"Gd exit $LASTEXITCODE" | Out-File -Append -Encoding ascii lab/results/pdg_status.txt
