# Watchdog for the R3 evolution loop (chain121): every 5 min, if no chain121 / bfevo process runs and lab/evo/STOP is
# absent, relaunch chain121 detached. Ends when lab/evo/STOP exists. (10-24 19:01 the loop died silently mid-generation.)
Set-Location "D:\ai-combat-sdk2"
while (-not (Test-Path lab/evo/STOP)) {
    $run = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain121|bfevo.py' -and $_.Name -match 'powershell|python' }
    if (-not $run) {
        "$(Get-Date -Format s) relaunch chain121" | Out-File -Append lab/evo/watchdog.log
        Start-Process powershell -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','D:\ai-combat-sdk2\lab\r2_tools\chain121.ps1' -WindowStyle Hidden
    }
    Start-Sleep -Seconds 300
}
"$(Get-Date -Format s) STOP seen, watchdog exits" | Out-File -Append lab/evo/watchdog.log
