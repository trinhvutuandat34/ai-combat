# V21 head-on gun phase screen (lab/V20_PLAN.md 11.5), ApexV20 base (ecd20 rows). Battery first; only candidates that
# pass battcheck.py go on to FINAL6, the FINAL7 subset and the RL family (both roles).
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain(78|79|80|80b|81|82a)[.]ps1' }) { Start-Sleep 30 }
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")   # one chain writes lab/results at a time
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }   # a killed holder still hands it over
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"   # candidates are git-ignored: rebuild them first (deterministic)
$c = @()
foreach ($n in @("h_g6", "h_ta20", "h_stab", "h_gf35")) {
    & $py lab/r2_tools/battery.py "$s/$n.yaml" "b340d_$n" --workers 8 *> "lab/results/b340d_$n.log"; Step "battery $n"
    & $py lab/r2_tools/battcheck.py $n *>> "lab/results/battcheck83.log"
    if ($LASTEXITCODE -eq 0) { $c += "$s/$n.yaml" }
}
if ($c.Count -eq 0) { "no candidate passed the battery" | Out-File -Append "lab/results/battcheck83.log"; exit 0 }
& $py lab/league.py --fast --out lab/results/r2_final6.jsonl --cells lab/cells/r2s6.txt --workers 8 @c *> lab/results/r2_r2s6_83.log; Step "r2s6"
& $py lab/league.py --fast --out lab/results/r2_final7.jsonl --opps lab/archetypes/r2final7.txt --seeds lab/seeds/final7_5.txt --scenario perch_offense --both --workers 8 @c *> lab/results/r2_final7_83.log; Step "final7 subset"
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --both --workers 8 "$s/ecd20.yaml" @c *> lab/results/r2_rlfam83.log; Step "rlfam both"
