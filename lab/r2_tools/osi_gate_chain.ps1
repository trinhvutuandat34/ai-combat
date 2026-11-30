$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath 'D:\ai-combat-sdk2'
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONPATH = 'lab;lab/r2_tools'
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& '.\.venv\Scripts\python.exe' -u 'lab/r2_tools/osi_gate.py' run >> 'lab/results/osi_gate_daemon.log' 2>&1
exit $LASTEXITCODE
