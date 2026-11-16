# R3 evolution MILESTONE scheduler: every 8 generations (from gen 37), if the champion differs from ApexV23's branch,
# stop the loop, freeze the champion, validate it paired vs bfc_oc_lo_hs on the fresh bf_val3lad x bf_val3_6
# (-> lab/results/bf_val3.jsonl), restart loop + watchdog. Ends when lab/evo/END exists.
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$env:PYTHONIOENCODING = 'utf-8'
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$next = 37
while (-not (Test-Path lab/evo/END)) {
    $g = (Get-Content lab/evo/state.json -Raw | ConvertFrom-Json).gen
    if ($g -ge $next) {
        $diff = & $py -c "import json,sys; sys.path.insert(0,'lab/r2_tools'); import bfevo; st=json.load(open('lab/evo/state.json')); print(int(any(bfevo.LEADER.get(k)!=v for k,v in st['champion'].items())))"
        if ($diff -eq '1') {
            New-Item -ItemType File -Path lab/evo/STOP -Force | Out-Null
            while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain121|bfevo.py gen|evo_watchdog' -and $_.Name -match 'powershell|python' }) { Start-Sleep -Seconds 30 }
            $labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
            try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
            $tag = "g{0:D3}" -f $g
            & $py lab/r2_tools/bfevo.py export --out "my_agents/_sweep/evo/ms_$tag.yaml" *> "lab/evo/ms_$tag.txt"
            & $py lab/league.py --out lab/results/bf_val3.jsonl --opps lab/archetypes/bf_val3lad.txt --seeds lab/seeds/bf_val3_6.txt --scenario butterfly --workers 8 my_agents/_sweep/r4/bfc_oc_lo_hs.yaml "my_agents/_sweep/evo/ms_$tag.yaml" *> "lab/results/bf_val3_$tag.log"
            "done $LASTEXITCODE" | Out-File "lab/results/bf_val3_$tag.done"
            $labLock.ReleaseMutex()
            Remove-Item lab/evo/STOP -ErrorAction SilentlyContinue
            Remove-Item lab/evo/stopped.txt -ErrorAction SilentlyContinue
            Start-Process powershell -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','D:\ai-combat-sdk2\lab\r2_tools\evo_watchdog.ps1' -WindowStyle Hidden
        }
        $next = $g + 8
    }
    Start-Sleep -Seconds 300
}
