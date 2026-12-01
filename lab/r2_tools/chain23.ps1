while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'oracle2|chain22' }) { Start-Sleep 30 }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
$s = "my_agents/_sweep/r4"
& $py lab/league.py --fast --out lab/results/r2dev.jsonl --opps lab/archetypes/r2_def_full.txt --seeds lab/seeds/r2_scr5.txt --scenario perch_offense --side red --workers 8 "$s/y29.yaml" "$s/z1.yaml" "$s/z2.yaml" "$s/z3.yaml" *> lab/results/r2_def23.log
& $py lab/league.py --fast --out lab/results/r2_self.jsonl --opps lab/archetypes/r2_self.txt --seeds lab/seeds/r2_scr5.txt --scenario perch_offense --side red --workers 8 "$s/y29.yaml" "$s/z1.yaml" "$s/z2.yaml" "$s/z3.yaml" *> lab/results/r2_self23.log
