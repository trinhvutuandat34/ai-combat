# R4 loop 11-06 evening: resume chain160 (mix5 adversary pick, 529/848 done) then chain161 (held-out gauntlet,
#   c7_r4nlf8 scrim bytes vs ApexV23). Each child takes the lab mutex itself; league.py resumes finished rows.
Set-Location "D:\ai-combat-sdk2"
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File D:\ai-combat-sdk2\lab\r2_tools\chain160.ps1
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File D:\ai-combat-sdk2\lab\r2_tools\chain161.ps1
"done" | Out-File lab/results/chain162.done
