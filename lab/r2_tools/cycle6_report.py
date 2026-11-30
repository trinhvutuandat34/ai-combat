from pathlib import Path
from collections import defaultdict,Counter
from statistics import median
import json,hashlib
import os1
sources=['allscan','b2bscan','osfinal_final','final2','osh']
text=['# CYCLE6 Task 2 - remaining loss clusters','',
'Analysis only. No new lever registered, built, or launched. BASE is the read-only osfinal checkpoint. Rows are loaded through os1.load/freshrows, using only osfinal rows; candidate rows are not mixed into baseline counts. Snapshot: 2026-11-29, while OSI VAL is running. This supersedes the undelivered CYCLE5 Task C.','',
'## Conclusion','',
'The largest diagnostic loss cluster is butterfly versus mx12/mx13 lineage mutants: ALLSCAN has 12 losses and 11 mutual-kill draws in 84 butterfly games, all 23 against mx. That is 58 points left on the table, or **0.1726 lost points per league game if the ALLSCAN opponent mix were representative**. It is not an expected gain from a new arm. OSI already targets this cluster; its gate/final must decide whether the improvement transfers.','',
'**No additional lever has a defensible expected gain >=0.02 points per league game on this evidence. Recommendation: no new search.** No owner/arms/compute allocation is proposed (additional game budget: zero). The remaining high-looking ceilings require unmeasured recovery rates or a league opponent mix we do not know; the obvious mechanisms overlap closed arms listed below.','',
'## Weighting and interpretation','',
'League weights are 1/4 each for neutral, butterfly, back_to_back and perch; perch attack/defence therefore each weigh 1/8. For each source and role, loss contribution = role_weight * sum(3 - actual_points in the cluster) / number_of_all_baseline_games_in_that_role. L and X cost 3 versus a win; D costs 2. These are empirical expected **loss contributions conditional on that panel mix**, also the maximum recoverable gain if every affected game became a win with no regressions. Do not add different panels or treat this ceiling as lever EV. For a hypothetical repair fraction r and collateral loss c, EV = r * ceiling - c. Neither r nor c is estimated for an untested lever.','',
'FINAL2 oversampled b2b (128/256 rows), so raw pooled deficits are NOT league-weighted. It is reweighted by role here. The older osfinal_final used 64 rows per scenario and included four low-altitude archetypes; FINAL2 had no dedicated low family. Paired sides often reproduce the same result and are not independent opponents. ATA below is the game-mean ATA field, then median across the cluster; it is NOT gun-window ATA. Trace-specific window measurements quoted later come from FINALS_PLAN, not these row averages.','',
'## Cluster priorities and EV ceilings','',
'| Cluster | Source/count | Expected loss per league game, conditional on panel mix | Recovery needed for +0.02, zero collateral cost |',
'|---|---|---:|---:|',
'| Butterfly lineage-mutant damage race, both sides | ALLSCAN: 12 L + 11 D /84 BF; all mx12/mx13 | 0.17262 | 11.6% of the point deficit, but highly mx-enriched panel |',
'| Butterfly non-mx gun losses | OSH: 7 L /96 BF | 0.05469 | 36.6% |',
'| Butterfly non-mx gun losses | osfinal_final: 4 L /64 BF | 0.04688 | 42.7% |',
'| Butterfly mutual-kill race | FINAL2: 2 D /32 BF, rf_04, one paired seed | 0.03125 | 64.0% |',
'| B2B gun losses, mixed archetypes | B2BSCAN: 22 L /240 | 0.06875 | 29.1% |',
'| B2B gun losses, new opponents | FINAL2: 4 L /128, two paired seeds | 0.02344 | 85.3% |',
'| Perch-defence low-turner geometry deficit | osfinal_final: 3 L /32 defence | 0.03516 | 56.9%; ALLSCAN counterpart ceiling only0.01786 |',
'| Perch-attack undamaged offensive orbit | ALLSCAN: 2 X /42 attack | 0.01786 | Impossible from this cluster alone, even100% recovery |',
'| Perch-attack late damage deficit | ALLSCAN: 1 timeout L /42 attack | 0.00893 | Impossible alone |',
'| Butterfly terrain failure | osfinal_final: 1 hard_deck L /64 BF | 0.01172 | Impossible alone |',
'| Neutral low-family gun loss | osfinal_final: 1 L /64 neutral | 0.01172 | Impossible alone |',
'| B2B low-family timeout | osfinal_final: 1 L /64 b2b | 0.01172 | Impossible alone |','',
'For lineage-like prevalence q among butterfly opponents, ALLSCAN provides a conditional deficit of58/56 points per mx butterfly game, so the league ceiling is0.25893*q. The observed unconditional turn-in shift is approximately +1.0 point/mx BF game and -0.06/non-mx BF game: league EV proxy =0.25*(1.0*q-0.06*(1-q)) =0.265*q-0.015. It becomes positive at q>5.7%, but reaching +0.02 requires q>=13.2%. Actual q is unknown; neither threshold justifies promotion. OSI is an existing guarded hypothesis, not a new Task2 proposal.','',
'## Detailed clusters','',
'Each row keeps opponent family and terminal condition separate. Counts are B/R (blue/red); W rows remain in denominators. HP and ATA are us/foe medians. A zero HP in a hard-deck result is terminal scoring and does not describe pre-impact HP.']
for src in sources:
 d=os1.load('lab/results/'+src+'.jsonl');rs=[r for (n,c),r in d.items() if n=='osfinal'];groups=defaultdict(list);den=Counter()
 for r in rs:
  sc=r.get('scenario','neutral_duel');role=('perch attack' if r['side']=='blue' else 'perch defence') if sc=='perch_offense' else sc
  den[role]+=1
  if r['tag']!='W':groups[(role,Path(r['opponent']).parent.name,r['condition'])].append(r)
 text+=['',f'### {src}: {len(rs)} baseline games','',
 '| Role | Family | Condition; L/D/X | B/R count | HP us/foe | Time s | Mean ATA us/foe deg | Loss pts/league game |',
 '|---|---|---|---:|---:|---:|---:|---:|']
 for (role,fam,condition),rows in sorted(groups.items()):
  cnt=Counter(r['tag'] for r in rows);side=Counter(r['side'] for r in rows);w=.125 if role.startswith('perch') else .25
  deficit=w*sum(3-r['points'] for r in rows)/den[role]
  text.append(f"| {role} | {fam} | {condition}; {cnt['L']}/{cnt['D']}/{cnt['X']} | {side['blue']}/{side['red']} | {median(r['hp_me'] for r in rows):.1f}/{median(r['hp_opp'] for r in rows):.1f} | {median(r['time_s'] for r in rows):.1f} | {median(r['ata_me'] for r in rows):.1f}/{median(r['ata_opp'] for r in rows):.1f} | {deficit:.5f} |")
 if src=='allscan':text+=['','Neutral:84/84 W. BF mx non-wins finish mostly23-28s; mutual deaths or small remaining foe HP support the damage-race diagnosis. Perch-defence mx failures leave the foe at100HP, unlike those races.']
 if src=='b2bscan':
  bad=[r for r in rs if r['tag']!='W'];mods=Counter(r['seed']%4 for r in bad)
  text+=['',f'B2B mod-cell losses: {dict(sorted(mods.items()))}. All22 are health_zero; no X or D. Thus an orbit breaker is unsupported by this non-mirror panel.']
 if src=='final2':text+=['','Neutral/perch attack/perch defence all win. Historical FINAL2 comparison:752 points each, non-b2b128/128 identical; b2b124W/4L each. It confirmed nonregression, not a points gain. All512 games completed after the original timeout chain failed; the plan discloses the roughly4-minute overrun.']
text+=['','## Closed-arm audit and why there is no new qualifying proposal','',
'- P1A/P1A-b: turn-in aim changes, including deeper dive; BFR: pass-1 denial design closed. OSF/OSG/OSH re-examined shallower turn-in aim and exposed the mx/non-mx tradeoff; unconditional shift is closed. OSI co-altitude guarding is already running, so cannot be re-proposed as new.',
'- BFA lateral tracking, BFHS stable alignment, BFB/BFB2 out-aimed regulate twins, p2_regld7 pass-2 control/altitude handoff, P3 above-foe approach tuning, and P4/P4b/P4c/BS4 diving-foe turnaround were checked in FINALS_PLAN. Merely rephrasing one as pass-2 denial or changing its threshold is not an independent mechanism.',
'- CYCLE2 head-on stable gun_track: VAL122->105 points, dHP-8.97. CYCLE4 neutral-press substitution: both arms R2 120->109, dHP-3.23. Therefore another generic head-on control-mode/press graft lacks positive EV support.',
'- CYCLE3 defensive slow/soft-pull arms:48->45 or48->48 points; neutral stable gun96->90; perch stable gun155->147. The low-turner angle deficit is real, but available evidence does not identify a new safe fix with >=0.02 league gain.',
'- OSP/OSP2 perch aim/guard tuning, t33h8 high-altitude press restoration, and CYCLE5 c4pa_cutlow/cuthigh late undamaged lead offsets were checked. CYCLE5 R1:66->66 points, no baseline X in the new pool, no survivor. The original two-X opportunity alone is below0.02 league points even at perfect conversion.',
'- OSB/OSB2 b2b approach/turn parameters and UPA above-foe approach are existing lines; OSB/OSB2 winners are already part of the baseline. B2BSCAN eliminates the proposed generic b2b orbit mechanism (0X/0D); remaining losses span near-even races and materially asymmetric HP deficits.',
'- STALEMATE/XB and CYCLE2 neutral recovery changes did not establish a generic non-mirror neutral no-contact repair. The allscan/final2 neutral panels are unbeaten; one old low-family gun loss is not evidence for reopening mirror X. bf15 is a fast fruitless rear-chase extension bait, not a fresh butterfly approach mechanism.','',
'No new lever is recommended; hypothesis/owner/1-2 arms/success criteria for a new experiment are intentionally absent because none meets the requested defensible EV threshold. Existing OSI has its separately registered gate/final. Additional Task2 game budget =0.','',
'## Provenance','',
'All source counts above are complete saved baseline rows, not partial OSI results. FINALS_PLAN was read through the03:58-06:30 OSF/OSG/OSH/OSI entries and the referenced closed-arm sections. CYCLE2/3/4 saved summaries were checked as rejection evidence, not pooled as current league prevalence. Detailed seeds/opponent stems are in cycle6_cluster_data.json. Reproduce the aggregation with lab/r2_tools/cycle6_analysis.py.','']
for src in sources:
 p=Path('lab/results/'+src+'.jsonl');text.append(f'- {p.as_posix()}: SHA256 {hashlib.sha256(p.read_bytes()).hexdigest()}')
Path('lab/results/cycle6_taskC.md').write_text('\n'.join(text)+'\n',encoding='utf-8')
print('Wrote lab/results/cycle6_taskC.md; no game calls')
