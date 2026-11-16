# R3 butterfly plan - ApexV23 (2026-10-21)

Goal: win round 3 (finals slot). Path = stage-1 top 8 (full league, 4 seeds per pairing, sides alternating), then
win three live games (QF, SF, final; each = 3 different seeds, all played; wins -> faster won games -> summed HP ->
aim time / mean ATA). Bracket slots are drawn on stage, so stage-1 rank only matters for reaching the top 8 and for
the last tiebreak. Deadline 2026-10-28 20:00 KST; target upload 2026-10-27 (validation failure = 30 min lockout).
Rules: lab memory r3-provisional / RULEBOOK §3 「예선 3라운드」, §4 「예선 3라운드 예외」, §5, §8.

## 1. What decides a butterfly game (V20 baseline, first 128 of 1,404 games - refine when chain103 ends)
- Both sides turn in; first pass head-on at ~12-14 s, both nose-on (min ATA 0.1 / 5.2 deg), each deals 54-64 HP
  (the window lasts ~1.6 s at ~1,550 ft/s closure; 375 KCAS doctrine cap). Second pass ~25 s decides: kill at
  ~26 s, winner left with 1-9 HP. => a two-pass HP race decided by a few HP: window-entry alignment and tier
  (< 2 deg = 50 HP/s vs 37.5) decide it; the 60 s / 180 s tiers rarely matter.
- Side can matter per seed (rf_02 s1637115724: blue won both assignments) although the rulebook calls the IC a mirror.
- Open: engine check that 10-20 deg hits before 60 s do no damage (InWEZ in the replays).

## 1b. Targets (user, 2026-10-21) and the levers found so far
Win rate >= 90 % on the lab ladders (V20: 65 %), HP diff well above the opponents', kills as fast as possible (live
tiebreak = faster won games). Levers measured on V20 (bf_dev.jsonl, 458+ games):
- First pass decides: won -> 82 % game W, lost -> 37 %. Lost passes = their min ATA 1.0 vs our 2.2 deg. V20's straight-
  pass gates (HCA >= 165) never fire at butterfly passes (HCA ~160) -> screen 1/2 precision candidates (HCA 150).
- Slow wins (54 % of wins end after 60 s): after 2 damaging passes we lead 82:19 HP but the next hit waits for the 20 deg
  tier at 60 s. Trace rf_05 s2762119458: V20 won pass 1 50:0, followed the foe's zoom to 175 kt (stall_guard is at
  190 KCAS), both floated at 21 kft until 62 s. rd_gun aims with the default 1.5 s lead. -> screen 3 (energy floor,
  no climb chase, rd_gun lead 0 / 0.5).
Funnel: bf_fun (76 opponents chosen BY GROUP, never by V20 results - selecting V20-loss cells would show fake gains
from the ~17 % side/seed noise) x bf_fun4 seeds, sides alternating (304 games per candidate) -> winners on bf_scr x
bf_dev6 -> combinations -> P3 validation.

## 1b2. Objective order and the improvement loop (user spec 2026-10-21)
Scoring (RULEBOOK §8): stage 1 = points W3/D1/L0 -> mean HP diff -> kill wins; live = wins -> faster won games -> summed
HP. So: win first; then HP diff (stage 1) and kill time (live tiebreak) - report both, never trade win rate for them.
Loop per cycle: screen on bf_train (funnel + adversarial adv_dev + frozen self pool) -> stage-2 of leaders on bf_scr x
bf_dev6 -> failure analysis (bfdiag, traces) -> new candidates + pool update (freeze the cycle's leaders into
lab/archetypes/bf_self, regenerate adversaries aimed at the new leader's losses) -> next cycle. Held-out data
(bf_vlad incl. adv_val, bf_gate incl. adv_test) is never used inside the loop. Report win % with and without SELF
opponents (a tree vs its own near-copy is ~50 % by symmetry).
Pools: adv_dev/adv_val/adv_test = mk_bfadv.py (pure trackers varying gun mode, turn-in, post-merge turn; seeds
20261121/22/23); bf_self = frozen leaders (cycle 1: r3_oc0, bf_t_ab, bfc_oc_lo, bf_hs150). Lean trees (gen_bf6) test
removing V20 machinery. chain110 = cycle-1 queue.

## 1b3. Loop log
- Cycle 1 (2026-10-21, funnel): leader bfc_oc_lo_hs 94.4 % W, HP +68.5, win median 36.8 s, +0.411 [+0.184,+0.632] vs V20
  (post hoc best of 13 combos). Frozen into bf_self as c2.
- Cycle 2 (queued): stage 2 on bf_scr x bf_dev6; 10 neighbours (gen_bfc2); contenders vs adv_dev + self (bf_new2).
- Cycle 3 pool: leader mutants mk_bfmut.py (mut1_dev / mut1_val / mut1_test, seeds 20261131/32/33, 16 each, ~23
  parameter perturbations per tree, safety gates and the clock untouched) -> bf_new3; chain113. Val / gate ladders get
  mut1_val / mut1_test only if added before any validation result.
- Release pipeline: lab/r2_tools/bfrelease.ps1 -cand X -stage val|gate|extra.

## 1b4. RELEASE: ApexV23 (2026-10-22) - my_agents/SUBMIT_apex_v23.yaml
Leader bfc_oc_lo_hs (cycle 1) survived cycles 2-4 (no neighbour / pass-2 / turn-around variant better; upward
turn-around -0.4..-0.7, head-on window range 0, turn-in end range peaked at 6 kft with 5 kft close).
- Validation (165 unseen x 6 seeds, 990 g): 85.8 % W vs V20 78.1 %, +0.231 [+0.087,+0.380] -> pass.
- GATE (177 unseen x 8 fresh seeds, 1,416 g, one shot): 86.7 % vs 75.1 %, +0.343 [+0.235,+0.456], kill wins 1181 vs 1019,
  X 2 vs 4, HP diff +53.4 vs +36.4, own HP 59.0 vs 46.1, win time median 61.9 vs 69.6 s -> pass (butterfly criteria).
- EXTRA: bfc_oc_lo_hs alone lost -0.732 on standard-WEZ neutral_duel 620 -> butterfly-only scenario latch (mk_r4.bf_only:
  first tick, our ATA > 127 AND foe ATA > 127; butterfly = 135/135 on every seed, every other scenario <= 120 on one side).
- IDENTITY (samegames.py): v23 == ApexV20 on neutral_duel 620/620 and battery 40/40 (117); == bfc_oc_lo_hs on funnel 304/304
  and gate 1,416/1,416; SUBMIT_apex_v23.yaml == v23 on funnel 304/304 and battery 40/40.
- 90 % W NOT verified on unseen opponents (86.7 % gate; 88.2 % without lineage + leader mutants).
- Weaknesses: high-turn-in pure trackers (adv_23 1/8), delayed-turn-in afterburner attackers (bf_03 1/8), near-copies
  (leader mutants 86/128); 10 of 60 small gate groups slightly below V20.

## 1b5. After ApexV23: cycle 5 and the co-evolution loop (2026-10-22)
- Fresh held-out sets for every post-V23 candidate (frozen before any cycle-5 result): bf_val2lad / bf_test2lad (124 each:
  bf2 / rf2 / adv2 / mut2-of-V23 families, STRONG lineage, INCUMBENT ApexV23) x bf_val2_6 / bf_test2_8.
- Cycle 5 (hand-made, gen_bfc5): turn-around tweaks lose (fk350/340 -0.20, amlead -0.16, oclead -0.04); a 7-node lean
  core + butterfly package ties the 18-node V23 branch on the funnel (c5_core_lohs -0.013).
- lab/r2_tools/bfevo.py = automated co-evolution: genome (14 genes: base v20/core, turn-in aim/range/time/pursuit,
  head-on gate/range/mode, one-circle aim, approach lead, gun/press knees, stall guard); each generation champion +
  previous champion + 6 mutants on the SAME fresh cells (80 stratified pool opponents + exploiters + hall of fame x 2
  never-used seeds); promote on paired d > 0 with one-sided 90 % lower bound > 0; previous champion re-tested every
  generation (revert). Every 3rd generation 16 exploiters (mutants of the opponents that beat the champion most) play
  it on 4 fresh seeds; the 4 hardest join the pool (cap 24). chain121 loops until lab/evo/STOP. Champions are
  candidates only - release path stays: fresh validation -> fresh gate -> bf_only latch -> identity checks.

## 1b6. Real scrims 10-25 / 10-26 (replays outside the repo, rulebook §11.3)
Tree identified from logged node names (S4 = `bf_postmerge`). Pre-merge tracks repeat within ~5 ft across days although
sides were swapped, so the 4 scrim seeds pair game for game (opponents' head-on phase differs by a few deg: small updates).
- V23 10-25: CITYHUNTER W W W(300 s, 100:59) L(300 s, 25:90); The_Chase L W W L. Wild_Turkey 10-26: W W L D(mutual kill).
  War_Machine 10-27 (V23 behaviour, no deck guard fire): 4-0, kills 40-70 s, HP 100/85/100/100 (their pass-1 ATA 14-29 deg).
- S4 10-26: CITYHUNTER W W W(kill 183 s) L(HARD DECK 49.8 s while ahead 100:58); The_Chase L L L W -> 4-4 vs V23 5-3.
  S4 dives with The_Chase after pass 1, but The_Chase still wins the turn-around (next-entry ATA 15-26 vs our 21-29).
- Seeds 3483118924 / 777037865 put us nose-up (+12..15 deg) at the first merge -> V23 loops up, foe splits down:
  V23 2W 1D 3L there vs 5W 1L on 225096538 / 255236846.
- DECK: 4 of 8 CITYHUNTER games below 2,000 ft (V23 1,737 / 1,862 ft with 12-13 deck-guard fires; S4 crash, S4 1,121 ft).
  Cause: post-merge pure-pursuit turn-around nose-low at ~4,000 ft; deck_guard (floor 2,500, linear 2.5 s lookahead)
  fires at pitch -58 deg, recovery aims 4,000 ft above the FOE (lift 25-40 deg off vertical) and loses ~2,500 ft.
  Lab own deck crashes ~0-0.3 % -> lab misses this. S1 (floor 2,000) withdrawn: it fires later still.
  Candidate: longer lookahead (~5 s) at the same floor and a more vertical recovery, butterfly branch only.

## 1b7. Cycle 6 (2026-10-27): weaknesses from the real replays
- Deck: stress scenario `butterfly_low` (league.py; butterfly start 8,000 ft lower), pmc_scr x bf_fun4, 436 g each: V23
  branch 91.7 % W / 1 own crash; every deck-safety layer (lookahead 4-5 s, level-off 3,000-3,500 ft) -0.06..-0.16 pts
  (+1..11 / -14..34 wins) -> rejected; unconditional post-merge dive (S4) +0.07 but 4 own crashes.
- Conditional post-merge dive pmc100_3: -0.30 on 232 pmc_scr games (+7/-30) -> pmc line dropped.
- Re-entry (The_Chase s225096538): equal 375 kt / 7.4 G; the foe rolls inverted from ~2,100 ft with its nose still
  < 10 deg and leads the split-S by 0.5-1 s -> early-turn candidates gen_et (head-on inside 1.5-2.5 kft aim -300/-600/+300).
- Gun window: real pass 1 we hold 2.7-3.6 deg (2-4 G, AoA 5-9 deg, below the foe and pulling up) vs the foe ~1 deg at
  ~1 G (above, nose falling); real < 2 deg time ~0 s for us in 20 of 24 passes (lab vs strong: < 2 deg in 55 %) ->
  turn-in altitude sweep gen_ti (aim -750 / 0 / +750 / +1,500, or -1,500 until 9 kft).
- Hard screen results (372 g, paired vs V23 branch 81.5 % W): early turn -0.16..-0.44 (loses to the lineage, STRONG
  92/96 -> 49-70), turn-in aim -750/0/+750/+1,500 or -1,500 to 9 kft -0.33..-1.02 -> rejected (lab merge geometry
  matches real: foe ~500 ft above at window entry in both, so the low turn-in stays).
- Scan of the V23 branch on hard_scr: vs strong-like it WINS pass 1 in 194/228 (66:37 HP) and still loses 44 of those
  at the re-entry head-on (enters at ATA 18.9 vs 8.8). Trace bf_09: after pass 1 we split-S at the 375 kt cap with the
  throttle at 0.2-0.5 while the foe loops up on AB; it dives on us from 6 kft above. -> gen_en (max thrust after the
  first merge: rundown lead 0), gen_rs (head-on nodes without stable mode after the first merge). Doctrine
  fighting_kts_hi is capped at 375 by the engine.
- en_rd -0.11 (+8/-22), en_rd_oc +0.01 (+2/-1, ~identical), en_rd_l05 -0.18, rs_pure/lead/drop -0.17..-0.23 (lineage)
  -> rejected. gen_gl (gun_track lead 0.1-0.3 s): identical games (head-on lead point lies on the LOS) -> no-op.
- extend-then-reverse xr6/xr10 (first merge or every merge before 60 s): -0.34..-0.71 -> rejected.
- bfevo v10 restart (07:00): champion = V23 branch, pm genes off, hard_scr (minus the incumbent) always in the pool,
  N_OPP 60. Candidates still need fresh validation (bf_val3lad + strong_val) and the untouched gate2.
- HARD screen lab/archetypes/hard_scr.txt (strong-like re-entry winners 19 + STRONG lineage 11 + INCUMBENT) x bf_dev6,
  both sides -> lab/results/bf_hard.jsonl; broad screen pmc_scr x bf_fun4 for hard-screen winners only.

## 1b8. Cycle 7 (2026-10-27 12:00): analyst workflow levers + gap families (pre-registered before any result)
- Evo loop stopped 12:10 (gens 32-33: no promotion, mutants -0.12..-0.34). Four analysts (DSL audit, gun window, lab loss
  anatomy, pool gaps); details in the session scratchpad (wf/), mechanisms:
  - Re-entry: in 13/16 replayed hard-pool losses stable mode (ho_pure / headon_stable_low; level-priority roll, signed
    pitch only) gets the nose within ~5 deg at 6.5-4 kft, then never banks after the sideways-drifting foe -> ATA 12-24 deg
    at 3 kft (median 14.2 vs foe 6.2). rs_pure failed because regulate's initial pull (>= 7 G at slant 4-6 kft, aspect >
    120, whatever the ATA) overshoots when the nose is already close.
  - Gun window: q_cmd = G*g/V (no gravity term); regulate gives exactly 1 G below ~4 deg error; pass-1 hand-off at the
    fixed 3 kft gun_track boundary; real ATA at 3 kft <= 1.5 -> < 2 deg time 5/5, >= 2.1 -> 0/19 (sideslip yaw from the
    stable roll-out).
  - Deck: pure + aim 4,000 ft above the FOE pulls along the inverted lift vector (-18..-20 deg/s earth nose-down).
  - Power: 375 cap = decel 0.2; only rundown / extend bypass it (tested). corner_kcas / lv_above_ft / gun lead = no-ops.
- Candidates (mk_r4.py --hf, all on bfc_oc_lo_hs): hf10 / hf10_gb0 / hf12 (ho_fine: after 20 s, closing head-on inside
  6.5 kft, ATA <= 10/12 -> regulate pure), gl15 (pass-1 gun latch at ATA < 1.5 inside 4 kft), dkst12 (deck recovery
  stable + aim_alt 12,000), tb05 (post-merge turn-around g_burst 0.5), dw0 (dwell_s 0), gmin125 (g_min 1.25).
  chain136: hard_scr x bf_dev6 both sides -> bf_hard.jsonl; dkst12 also butterfly_low pmc_scr x bf_fun4.
- NEW gap families (lab/r2_tools/mk_bfgap.py; archetypes, nothing fitted): abt (AB turn-around in a drawn plane), roll
  (early roller before the merge), vreact (opposite / follow the foe's vertical move), drag (deck dragger with an absolute
  recovery), abv (stable gun from above + high-late turn-in). Each split = transplants onto strong source trees
  (gapsrc_*: dev = hard_scr minus incumbent; val = strong_val + lineage + 13 rf3_val; test = strong_test + lineage + 13
  rf2_test) + 20 fresh adv/rf-base members: gap_dev 50 (seeds 20261241/42), gap_val 52 (51/52), gap_test 52 (61/62).
  Seeds stratified by start (gap 6-8/8-10/10-12 kft x alt 15-17.5/17.5-20 kft, 2 per cell): bf_strat_val12
  (Random 20261271), bf_strat_test12 (Random 20261281).
- DECISION RULE (cycle 7, paired vs the V23 branch bfc_oc_lo_hs):
  1. Screen: hard_scr x bf_dev6 both sides d > 0; then gap_dev x bf_dev6 (both) and pmc_scr x bf_fun4 each not worse
     than -0.05 pts/game. At most 2 candidates (or one combination) go on.
  2. Validation (fresh): gap_val x bf_strat_val12 (sides alternating) + bf_val3lad / strong_val x bf_val3_6 (3rd use,
     reported separately). Pass: combined paired d > 0 with 2-way bootstrap lower bound > 0, neither part < -0.05.
  3. Gate (one shot, untouched): bf_test2lad + strong_test x bf_test2_8 + gap_test x bf_strat_test12 (sides
     alternating). Pass: combined d > 0 with lower bound > 0, kill wins not lower, own hard-deck losses not higher.
  4. Release: bf_only latch into SUBMIT, identity checks (samegames.py), standard-WEZ neutral_duel + battery sanity.
  Fail anywhere -> ApexV23 stays. Last new candidate accepted 10-28 04:00.
- RESULTS hard screen (372 g, V23 branch 81.5 % W, 2.444 pts): hf10 85.2 % +0.124 [+0.005,+0.261] +27/-13; hf10_gb0
  86.0 % +0.148 [+0.032,+0.301] +29/-12 (kills before 60 s 202 -> 265, deaths 69 -> 48, STRONGLIKE 172 -> 187/228);
  hf12 -0.008 (STRONG 92 -> 84/96) -> threshold-sensitive; chain138 = gap_dev + broad for hf10 / hf10_gb0, then
  neighbours hf8_gb0 / hf9_gb0.
  Rest of the hard screen: gl15 -0.024 [-0.169,+0.145] +15/-18; dkst12 +0.016 [+0.000,+0.048] +2/-0 but butterfly_low
  (pmc_scr x bf_fun4, 436 g) -0.124 +1/-19, own deck 1 -> 6 -> rejected; tb05 -0.651 +13/-94 (rejected); dw0 +0.013
  +2/-1 (null); gmin125 +0.024 [-0.145,+0.185] +32/-29, INCUMBENT 6 -> 3/12 (noise, rejected). Only hf10 / hf10_gb0
  pass step-1 part 1; no combination partner.
  Amendment (14:40, before any gap_dev / broad row for hf10*): hf10 shares hf10_gb0's mechanism and scored lower, so
  slot 2 may go to ONE combination hf10_gb0 + X if a new lever X (from the hf10_gb0 loss anatomy) passes the same
  step-1 screen paired vs hf10_gb0; otherwise hf10 keeps slot 2. Still at most 2 candidates into validation.
- hf10_gb0 anatomy (all 372 hard-screen games replayed with ACMI): 37/52 non-wins end before 45 s (pass 2). Over-the-top
  loop after merge 1 (nose-up 13-31 deg at the merge, we climb 2.5-5 kft to ~200-230 KCAS) is NOT a loss cause: climb
  >= 2,500 ft wins 86 % (n 167; foe up 93 %, foe splits down 89 %), climb < 500 ft wins 81 %, pitch >= 20 deg at the
  merge wins 92 %. Only a foe that stays level beats us (n 31, ~45 % W; 1/9 when we loop) and at the decision tick it
  is still slicing nose-low -> not separable by foe_diving / foe_climbing -> no lever X (pmc foe_diving -0.30 agrees).
- step 1 gap_dev (600 g, V23 branch 82.5 % W, weakest families VREACT 61-75 %, ABT/x 71 %): hf10 -0.012
  [-0.120,+0.098] +30/-32, hf10_gb0 -0.035 [-0.160,+0.087] +31/-38 (kills before 60 s 295 -> 355) -> both pass (> -0.05).
  broad pmc_scr (436 g): hf10 +0.062 [-0.028,+0.167] +19/-10, hf10_gb0 +0.083 [-0.002,+0.193] +20/-8 -> both pass
  step 1 -> validation chain139 (hf10 + hf10_gb0, both slots; no combination).
- Neighbours (hard screen, slope check): hf8_gb0 +0.218 [+0.056,+0.392] +34/-8 (deaths 69 -> 40), hf9_gb0 +0.175
  [+0.046,+0.339] +30/-10, hf10_gb0 +0.148, hf12 -0.008 -> monotone, not a knife edge (later regulate hand-off = better).
  Amendment (16:45, before any hf8_gb0 gap / broad row): slot 2 goes from hf10 to hf8_gb0 if hf8_gb0 passes step 1
  (gap_dev both + pmc_scr each >= -0.05); else hf10 keeps it. No further threshold sweep (ATA < 8 would be tuned on
  the hard screen). chain139 stopped at its start; chain140 = hf8_gb0 step 1, then validation base + hf10_gb0.
- hf8_gb0 step 1: gap_dev +0.110 [+0.025,+0.215] +36/-14 (VREACT_FOLLOW_SRC 17 -> 25/36), pmc_scr +0.110
  [+0.018,+0.206] +20/-4 -> pass -> slot 2 = hf8_gb0 (hf10 dropped).
- VALIDATION hf10_gb0 (paired vs V23 branch): gap_val x bf_strat_val12 (624 g) +0.146 [+0.045,+0.250] +44/-14;
  bf_val3lad x bf_val3_6 (648) +0.079 [-0.019,+0.185] +36/-19; strong_val (48) +0.500 [-0.062,+1.062] +11/-3;
  combined 1,320 cells +0.126 [+0.051,+0.209] +91/-36 (deaths 132/63 -> 91/49) -> PASS.
  Amendment (18:55, before any hf8_gb0 validation row): if both pass validation, the gate gets ONE candidate = the higher
  combined validation d; else the one that passed. Gate rows -> lab/results/bf_gate7.jsonl; the V23-branch gate rows run
  first (chain141, after hf8_gb0 validation) and are not read until the candidate rows exist.
- VALIDATION hf8_gb0: gap_val +0.131 [+0.038,...]; bf_val3lad +0.069 [-0.019,...]; strong_val +0.625 [+0.125,...];
  combined +0.119 [+0.048,...] -> PASS. g7pick.py: hf10_gb0 combined +0.126 > +0.119 -> GATE = hf10_gb0 (chain142).
- GATE hf10_gb0 (one shot, bf_gate7.jsonl, 1,680 cells, V23 branch 82.3 % W 2.472 pts): bf_test2lad (992) +0.042
  [-0.039,+0.133] +53/-39; strong_test (64) +0.094 [-0.375,+0.516]; gap_test (624) +0.030 [-0.074,+0.136];
  combined +0.040 [-0.032,+0.116] +91/-69, kill wins 1360 vs 1324, own hard-deck losses 5 vs 8, pass-2 deaths 81 -> 67
  -> FAIL (lower bound < 0). ApexV23 stays. Validation (+0.126) overstated the held-out effect ~3x (selection among
  hf8/hf9/hf10 x gb on the hard screen); the gate sets are spent - no re-test of hf10_gb0 on more gate seeds.
  Release prep left unused: mk_r4.py gen_v24 (--v24) -> my_agents/_sweep/r4/v24.yaml (= V23 with hf10_gb0's branch).

## 1c. Frozen evaluation sets (2026-10-21, before any validation result exists)
| set | ladder | seeds | use |
|---|---|---|---|
| funnel | bf_fun (76, by group) | bf_fun4 (first 4 of bf_dev6) | screens, combos, random search |
| screen | bf_scr (bf_dev 36 + r3_base 117 = 153) | bf_dev6 | stage-2 of screen winners |
| validation | bf_vlad (bf_val 36 + r3_val 89 = 125) | bf_val6 (Random(20261023)) | screen winners only |
| gate | bf_gate (bf_test 36 + rf_test 36 + r3f_test 36 + unseen10 18 + STRONG lineage 11 = 137) | bf_test8 (Random(20261024)) | one shot, paired vs V20 |
All seed files were checked against every seed in lab/seeds when drawn.

## 2. Workstreams
P0 Diagnosis (10-21/22). Full baseline: W/L/X, kill-time distribution, damage per pass, first-pass winner -> game
   winner, side effect per seed, games that survive past 60 / 180 s. Engine tier check. Tool: bfscore.py (r3score.py
   + per-pass split, side pairing).
P1 Opponent ladders (10-22). Hand-written butterfly style families (mk_bffam.py, DSL + examples vocabulary only, no
   replay fitting): turn-in {immediate hard, lead turn, delayed / extend first, oblique up / down} x gunnery {pure,
   lead, stable} x merge {trade, deny / offset pass, patient until elapsed 60} x post-merge {one-circle, two-circle,
   extend + re-engage} x energy {press, AB cap, AB full} x HP lead {run, keep fighting}; elapsed-gated members
   (rivals can use the clock now). Frozen splits bf_dev / bf_val / bf_test (separate generator seeds) + fresh seed
   sets per split. r3_base (117) and the lineage (V20, R3-precise / patient) stay in dev.
P2 Candidates (10-22..25), one change on V20 first, then combinations:
   C1 head-on gunnery: window-entry alignment (no lead / stable mode in head-on passes, g_full_ata, approach lead).
   C2 turn-in: timing / G / vertical component so our nose arrives on axis first.
   C3 merge denial: offset or lag pass when the foe is nose-on first (foe_threat), only while elapsed < 60.
   C4 HP-lead hold: after winning a pass on HP, deny further passes (extend with altitude hold - extend alone
      descends ~5 deg and the deck is a loss) vs keep fighting.
   C5 contact insurance: 100:100 late (elapsed >= 150-180) -> commit to an engagement; no double loss.
   C6 post-merge circle choice (r3_oc0 hint: one-circle aim 0).
P3 Validation (10-25/26): screen winners + combos on bf_val x fresh seeds, both sides.
P4 Release gate (10-26/27): one shot on bf_test + untouched seeds, paired vs V20, both sides; plus standard-rule
   neutral_duel sanity (finals format unknown) and a battery run (must pass; score secondary).
P5 Scrims (user, real teams): V20 vs 2-3 top teams now (reality check of the lab picture); candidates only vs teams
   we are unlikely to meet, never the release tree vs top-8 rivals. Scrim seeds (fixed 4) become a reference set,
   never a tuning target. Replays stay outside the repo (rulebook §11.3).
P6 Upload 10-27, re-check real training-centre result; V20 stays uploaded until then.

## 3. Pre-registered decision rule
Screen -> validation: paired points/game vs V20 on bf_dev > 0. Validation pass: points/game on bf_val > 0 with
2-way (opponent x seed) bootstrap lower bound > 0, and no style family worse than V20 by more than 1 SD of its
paired difference. Release: bf_test points/game > 0 with lower bound > 0, kill wins not lower, no-contact rate not
higher, neutral_duel (standard WEZ) not worse by > 0.05 pts/game, battery completes without DQ. Fail -> V20 stays.

## 4. Risks
Lab ladders were easier than the real field every round (R1 lab 95 % vs real 77 %; R2 defense lab 77-85 % vs real
70 %); first-merge margins are tiny (high variance per game -> best-of-3 live games are close to coin flips unless we
own a structural edge); rivals adapt with elapsed; dev-seed overfitting; compute (~20 games/min with scan).
