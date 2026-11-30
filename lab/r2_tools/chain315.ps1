# chain315 = scorer / stage daemon (FINALS_PLAN 11-24; executes REGISTERED rules only, decides nothing new):
#   FINAL prelim read (neu + bf of both trees) -> lab/results/fin_read_cmb1_prelim.txt
#   PD DEV score -> pdd_score.txt; DEV LEAD -> pd_lead.txt + chain314 (PD GATE) -> gatecheck pd -> pdg_verdict.txt;
#     VERDICT PASS -> chain317 pd (FINAL pdef rows of the lead)
#   P2B DEV score -> p2bd_score.txt; DEV LEAD -> p2b_lead.txt + chain316 (P2B GATE) -> gatecheck p2b -> p2bg_verdict.txt;
#     VERDICT PASS -> chain317 p2b (FINAL b2b rows of the lead)
#   FINAL full read cmb1_a5rl7 -> fin_read_cmb1.txt; combined read with the passed parts -> fin_read_combo.txt
# Survives Claude session restarts (not reboots; re-run it after a reboot: every stage is idempotent / resumes by hash).
# Log lab/results/daemon315.log
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$env:PYTHONPATH = "lab;lab/r2_tools;lab/results/finals_scratch"
$env:PYTHONUNBUFFERED = "1"
$env:PYTHONIOENCODING = "utf-8"
$R = "D:\ai-combat-sdk2\lab\results"
function Log($m) { "$(Get-Date -Format 'MM-dd HH:mm:ss') $m" | Out-File -Append -Encoding ascii "$R\daemon315.log" }
function Has($f, $pat, [int]$n = 1) {
    if (-not (Test-Path $f)) { return $false }
    return (@(Select-String -Path $f -Pattern $pat -SimpleMatch).Count -ge $n)
}
# no spaces in $py / $out / args, so no inner quotes (cmd /c strips the outer pair because of the > redirect)
function Run-Py($line, $out) { cmd /c "$py $line > $out 2>&1"; Log "ran $line -> $out (exit $LASTEXITCODE)" }
function Start-Chain($file, $extra = '') {
    Start-Process -FilePath powershell.exe -WorkingDirectory "D:\ai-combat-sdk2" -WindowStyle Hidden `
        -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File D:\ai-combat-sdk2\lab\r2_tools\$file $extra"
    Log "started $file $extra"
}
function Get-Lead($f) {
    $m = Select-String -Path $f -Pattern 'DEV LEAD = (\S+)'
    if ($m) { return $m.Matches[0].Groups[1].Value } else { return $null }
}
function Lead-Name($f) { return [System.IO.Path]::GetFileNameWithoutExtension((Get-Content $f -TotalCount 1).Trim()) }
$S = @{ prelim = $false; pdd = $false; p2bd = $false; pd = ''; p2b = ''; full = $false; combo = $false }
# resume after a restart: stages whose outputs exist are not redone
if (Test-Path "$R\fin_read_cmb1_prelim.txt") { $S.prelim = $true }
if (Test-Path "$R\pdd_score.txt") { $S.pdd = $true; $S.pd = $(if (Get-Lead "$R\pdd_score.txt") { 'run' } else { 'none' }) }
if (Test-Path "$R\p2bd_score.txt") { $S.p2bd = $true; $S.p2b = $(if (Get-Lead "$R\p2bd_score.txt") { 'run' } else { 'none' }) }
if (Test-Path "$R\pdg_verdict.txt") { $S.pd = $(if (Has "$R\pdg_verdict.txt" 'VERDICT PASS') { 'pass' } else { 'fail' }) }
if (Test-Path "$R\p2bg_verdict.txt") { $S.p2b = $(if (Has "$R\p2bg_verdict.txt" 'VERDICT PASS') { 'pass' } else { 'fail' }) }
if (Test-Path "$R\fin_read_cmb1.txt") { $S.full = $true }
Log ("daemon start " + (($S.GetEnumerator() | Sort-Object Name | ForEach-Object { "$($_.Name)=$($_.Value)" }) -join ' '))
while (-not $S.combo) {
    if (-not $S.prelim -and (Has "$R\fin_base_status.txt" 'neu exit') -and (Has "$R\fin_cand_status.txt" 'neu exit')) {
        Run-Py "lab/results/finals_scratch/finread.py cmb1_a5rl7" "$R\fin_read_cmb1_prelim.txt"; $S.prelim = $true
    }
    if (-not $S.pdd -and (Test-Path "$R\pdd.done")) {
        Run-Py "lab/results/finals_scratch/pdscore.py dev pd_pa5 pd_pa10fa" "$R\pdd_score.txt"; $S.pdd = $true
        $l = Get-Lead "$R\pdd_score.txt"
        if ($l) { "my_agents/_sweep/finals/pd/$l.yaml" | Out-File -Encoding ascii "$R\pd_lead.txt"; Start-Chain 'chain314.ps1'; $S.pd = 'run' }
        else { $S.pd = 'none'; Log 'PD DEV: no lead' }
    }
    if (-not $S.p2bd -and (Has "$R\p2bd_status.txt" 'D2 exit')) {
        Run-Py "lab/results/finals_scratch/p2bscore.py dev p2b_l7" "$R\p2bd_score.txt"; $S.p2bd = $true
        $l = Get-Lead "$R\p2bd_score.txt"
        if ($l) { "my_agents/_sweep/finals/p2/$l.yaml" | Out-File -Encoding ascii "$R\p2b_lead.txt"; Start-Chain 'chain316.ps1'; $S.p2b = 'run' }
        else { $S.p2b = 'none'; Log 'P2B DEV: no lead' }
    }
    if ($S.pd -eq 'run' -and (Has "$R\pdg_status.txt" 'Gd exit')) {
        Run-Py "lab/results/finals_scratch/gatecheck.py pd $(Lead-Name "$R\pd_lead.txt")" "$R\pdg_verdict.txt"
        if (Has "$R\pdg_verdict.txt" 'VERDICT PASS') { $S.pd = 'pass'; Start-Chain 'chain317.ps1' 'pd' } else { $S.pd = 'fail'; Log 'PD GATE FAIL' }
    }
    if ($S.p2b -eq 'run' -and (Has "$R\p2bg_status.txt" 'Gd exit')) {
        Run-Py "lab/results/finals_scratch/gatecheck.py p2b $(Lead-Name "$R\p2b_lead.txt")" "$R\p2bg_verdict.txt"
        if (Has "$R\p2bg_verdict.txt" 'VERDICT PASS') { $S.p2b = 'pass'; Start-Chain 'chain317.ps1' 'p2b' } else { $S.p2b = 'fail'; Log 'P2B GATE FAIL' }
    }
    if (-not $S.full -and (Has "$R\fin_cand_status.txt" 'pp exit') -and (Has "$R\fin_base_status.txt" 'pp exit' 2)) {
        Run-Py "lab/results/finals_scratch/finread.py cmb1_a5rl7" "$R\fin_read_cmb1.txt"; $S.full = $true
    }
    $pdok = ($S.pd -in 'none', 'fail') -or ($S.pd -eq 'pass' -and (Test-Path "$R\fin_pdef_pd.done"))
    $p2bok = ($S.p2b -in 'none', 'fail') -or ($S.p2b -eq 'pass' -and (Test-Path "$R\fin_b2b_p2b.done"))
    if ($S.full -and $S.pdd -and $S.p2bd -and $pdok -and $p2bok) {
        $parts = ''
        if ($S.pd -eq 'pass') { $parts += " --part pdef=$(Lead-Name "$R\pd_lead.txt") --rows fin_pdef_pd" }
        if ($S.p2b -eq 'pass') { $parts += " --part b2b=$(Lead-Name "$R\p2b_lead.txt") --rows fin_b2b_p2b" }
        if ($parts) { Run-Py "lab/results/finals_scratch/finread.py cmb1_a5rl7$parts" "$R\fin_read_combo.txt" }
        else { Log 'no part passed: the combination stays cmb1_a5rl7' }
        $S.combo = $true
    }
    Start-Sleep -Seconds 30
}
Log 'daemon done'
