# V21 live-aim break screen (lab/V20_PLAN.md 11.4) after the gunnery screen: battery, RL family 60 dev seeds and tight
# family dev20, defense side; base rows = ecd20 (ApexV20).
while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain(78|79|80|80b)[.]ps1' }) { Start-Sleep 30 }
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")   # one chain writes lab/results at a time
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }   # a killed holder still hands it over
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
$c = @("$s/w_tt6.yaml", "$s/w_tt8.yaml", "$s/w_tt10.yaml")
function Step($label) { if ($LASTEXITCODE -ne 0) { Write-Error "step failed ($label, exit $LASTEXITCODE): stopping the chain"; exit 1 } }
& $py lab/r2_tools/mk_r4.py --all | Out-Null; Step "mk_r4"   # candidates are git-ignored: rebuild them first (deterministic)
foreach ($n in @("w_tt6", "w_tt8", "w_tt10")) {
    & $py lab/r2_tools/battery.py "$s/$n.yaml" "b340d_$n" --workers 8 *> "lab/results/b340d_$n.log"; Step "battery $n"
}
& $py lab/league.py --fast --out lab/results/r2_rltt.jsonl --opps lab/archetypes/rltt_dev.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --side red --workers 8 @c *> lab/results/r2_rltt81.log; Step "rltt dev20"
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/perch_dev20.txt --scenario perch_offense --side red --workers 8 @c *> lab/results/r2_rlfam81a.log; Step "rlfam dev20"
& $py lab/league.py --fast --out lab/results/r2_rlfam.jsonl --opps lab/archetypes/rlfam_dev.txt --seeds lab/seeds/rldev40.txt --scenario perch_offense --side red --workers 8 @c *> lab/results/r2_rlfam81b.log; Step "rlfam rldev40"
