# chain339 = FAX daemon (lab/FINALS_PLAN.md 11-25 FAX). Screens (fax_sn / fax_sp / fax_sb: base cmb1_a5rl7 + fax_fa /
# fax_fag / fax_fgg; the perch-defence base rows come from pdt_scan.jsonl) -> per scenario (n / p / b) DEV -> GATE ->
# FINAL by the registered verdicts -> assemble the passing modes (mk_fax.py --asm) -> identity (fax_id) + battery.
# league.py --fast, 4 workers. Status lab/results/fax_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/fax_status.txt"
$sc = "lab/results/finals_scratch/faxscore.py"
$W = 4
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
function T($n) { if ($n -eq "cmb1_a5rl7") { "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml" } else { "my_agents/_sweep/finals/fax/$n.yaml" } }
function Play($out, $cells, $names) { & $py lab/league.py --out "lab/results/$out.jsonl" --cells "lab/_chk/$cells.txt" --fast --workers $W @($names | ForEach-Object { T $_ }) *> "lab/results/$out.log" }
function Read1($args2, $file, $pat) {
    cmd /c "$py $sc $args2 > lab\results\$file 2>&1"
    $m = Select-String -Path "lab/results/$file" -Pattern $pat
    if ($m) { $m.Matches[0].Groups[1].Value.Trim() } else { "none" }
}
$V = @("fax_fa", "fax_fag", "fax_fgg")
Log "start"
Play "fax_sn" "fax_sn" (@("cmb1_a5rl7") + $V)
Play "fax_sp" "fax_sp" $V
Play "fax_sb" "fax_sb" (@("cmb1_a5rl7") + $V)
Log "screens done"
$pass = @{ n = "none"; p = "none"; b = "none" }
foreach ($x in @("n", "p", "b")) {
    $leads = Read1 "probe $x" "fax_probe_$x.txt" "^PROBE $x LEADS = (.+)$"
    Log "probe $x -> $leads"
    if ($leads -like "none*") { continue }
    $ls = $leads.Split(" ")
    Play "fax_d$x" "fax_d$x" (@("cmb1_a5rl7") + $ls)
    $lead = Read1 "dev $x $leads" "fax_dev_$x.txt" "^DEV $x LEAD = (\S+)"
    Log "dev $x -> $lead"
    if ($lead -eq "none") { continue }
    Play "fax_g$x" "fax_g$x" @("cmb1_a5rl7", $lead)
    $g = Read1 "gate $x $lead" "fax_gate_$x.txt" "^GATE $x VERDICT (\S+)"
    Log "gate $x -> $g"
    if ($g -ne "PASS") { continue }
    Play "fax_f$x" "fax_f$x" @("cmb1_a5rl7", $lead)
    $f = Read1 "final $x $lead" "fax_final_$x.txt" "^FINAL $x VERDICT (\S+)"
    Log "final $x -> $f"
    if ($f -eq "PASS") { $pass[$x] = $lead }
}
Log "passing n=$($pass.n) p=$($pass.p) b=$($pass.b)"
if ($pass.n -eq "none" -and $pass.p -eq "none" -and $pass.b -eq "none") { Log "daemon done: nothing passed"; exit }
& $py lab/r2_tools/mk_fax.py --asm "n=$($pass.n)" "p=$($pass.p)" "b=$($pass.b)" *> lab/results/fax_asm.log
Play "fax_id" "fax_id" @("fax_asm")
& $py lab/r2_tools/battery.py (T "fax_asm") "batt_fax_asm" --workers $W *> "lab/results/batt_fax_asm.log"
cmd /c "$py $sc asm > lab\results\fax_asm.txt 2>&1"
Log "daemon done"
