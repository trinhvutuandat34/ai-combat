while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chain20' }) { Start-Sleep 30 }
Set-Location "C:\Users\user\AppData\Local\Temp\claude\D--ai-combat-sdk2\7e19733d-45b8-46c5-af7e-417043c375b1\scratchpad"
& "D:\ai-combat-sdk2\.venv\Scripts\python.exe" oracle2.py --opp my_agents/_sweep/r4/y26.yaml --fallback my_agents/_sweep/r4/y26.yaml --seeds 137392283,2309352802,3889939294 --gens 12 --pop 40 --k 8 --dur 120 --workers 8 --out oracle_y26.jsonl *> oracle_y26.log
