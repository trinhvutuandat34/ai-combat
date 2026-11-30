$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath 'D:\ai-combat-sdk2'
$env:PYTHONUTF8 = '1'
$env:PYTHONPATH = 'lab;lab/r2_tools'
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& '.\.venv\Scripts\python.exe' -u 'lab/r2_tools/stalemate.py' run >> 'lab/results/stalemate_daemon.log' 2>&1
exit $LASTEXITCODE
