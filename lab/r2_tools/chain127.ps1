# Scrim candidate S1 (deck guard floor 2,000 / recovery +1,500) lab regression check vs ApexV23's branch: funnel, hard
# ladder, deck-fighter family (V23 branch included there). Evolution restart is left to chain128 (runs after this).
$labLock = New-Object System.Threading.Mutex($false, "aicombat_lab_results")
try { [void]$labLock.WaitOne() } catch [System.Threading.AbandonedMutexException] { }
Set-Location "D:\ai-combat-sdk2"
$py = "D:\ai-combat-sdk2\.venv\Scripts\python.exe"
Remove-Item Env:AICOMBAT_WEZ_SCHEDULE -ErrorAction SilentlyContinue
$s = "my_agents/_sweep/r4"
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_fun.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 "$s/sc_s1_deck.yaml" *> lab/results/sc_s1_fun.log
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/bf_hard5.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 "$s/sc_s1_deck.yaml" *> lab/results/sc_s1_hard.log
& $py lab/league.py --out lab/results/bf_fun.jsonl --opps lab/archetypes/deck_dev.txt --seeds lab/seeds/bf_fun4.txt --scenario butterfly --workers 8 "$s/bfc_oc_lo_hs.yaml" "$s/sc_s1_deck.yaml" *> lab/results/sc_s1_deck.log
"done" | Out-File lab/results/sc_s1.done
$labLock.ReleaseMutex()
