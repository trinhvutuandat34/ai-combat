# chain337 = AIM1 search (lab/FINALS_PLAN.md 11-25 00:09 AIM1): R1 = base cmb1_a5rl7 + aim1_001..064 on
# lab/_chk/aim1_r1.txt (20 s butterfly games, aim1.py, 4 workers) -> aim1score.py r1 (top 16 + lab/_chk/aim1_r2x.txt)
# -> R2 = base + top 16 on aim1_r2.txt + aim1_r2x.txt -> aim1score.py r2 (R2 LEADS). Status lab/results/aim1_status.txt
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "D:/ai-combat-sdk2;lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$st = "lab/results/aim1_status.txt"
function Log($m) { "$m $(Get-Date -Format HH:mm)" | Out-File -Append -Encoding ascii $st }
$ev = "lab/results/finals_scratch/aim1.py"
$base = "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml"
Log "R1 start"
$trees = @($base) + (1..64 | ForEach-Object { "my_agents/_sweep/finals/aim1/aim1_{0:D3}.yaml" -f $_ })
& $py $ev lab/results/aim1_r1.jsonl lab/_chk/aim1_r1.txt 4 20 @trees *> lab/results/aim1_r1.log
Log "R1 exit $LASTEXITCODE"
cmd /c "$py lab/results/finals_scratch/aim1score.py r1 > lab\results\aim1_r1_read.txt 2>&1"
$m = Select-String -Path lab/results/aim1_r1_read.txt -Pattern "^R1 TOP16 = (.+)$"
if (-not $m) { Log "stop: R1 read failed"; exit }
$top = $m.Matches[0].Groups[1].Value.Trim().Split(" ")
Log "R2 start"
$trees = @($base) + ($top | ForEach-Object { "my_agents/_sweep/finals/aim1/$_.yaml" })
& $py $ev lab/results/aim1_r2.jsonl lab/_chk/aim1_r2.txt 4 20 @trees *> lab/results/aim1_r2.log
& $py $ev lab/results/aim1_r2.jsonl lab/_chk/aim1_r2x.txt 4 20 @trees *> lab/results/aim1_r2x.log
cmd /c "$py lab/results/finals_scratch/aim1score.py r2 > lab\results\aim1_r2_read.txt 2>&1"
Log "R2 read exit $LASTEXITCODE"
