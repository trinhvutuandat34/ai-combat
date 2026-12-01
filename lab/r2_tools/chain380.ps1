# chain380 = CYCLE5 task B (registered 11-29 02:35), resumed by Claude after the FINAL2 budget overrun crash.
Set-Location "D:\ai-combat-sdk2"
$env:PYTHONPATH = "lab;lab/r2_tools"
$env:PYTHONUTF8 = "1"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
& ".\.venv\Scripts\python.exe" -u lab/r2_tools/cycle5_resume.py b *>> "lab/results/cycle5_b_daemon.log"
