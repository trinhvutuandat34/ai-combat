# Round 4 (back_to_back) final report

Status: updated 11-16 15:20 KST (final = c54_sk35rgh; c55 adopted 17:51, reverted 18:55 by user decision after its first real scrim). The decision rules were all
pre-registered in `lab/R4_PLAN.md` before their data existed. Engine = SDK v3.13.0 (env c7f2f552dbe1c590,
Earth rotation off = the R4 competition engine). Development freeze 11-16 21:00 KST.

## 1. Recommendation

| Role | Agent | File | Why |
|---|---|---|---|
| Submit | c54_sk35rgh = dl2dn + c2 turn gate (cycle 42) + initial-pull skip when the nose is on (cycle 52) + anti-runner gate / high trail after 12 s, armed only once hit (cycles 51 / 53 / 54) | `my_agents/SUBMIT_r4_final.yaml` (sha256 88f89d32ee95aebd..., agent R4_c54_sk35rgh; the rejected c55_ua300urgh is kept in lab/_chk/SUBMIT_r4_final.c55.yaml) | written by `lab/r2_tools/r4final.py finalize`; body == the tested sweep file; only the four b2b cell branches differ from dl2dn; validator, lab battery (40-0-0, == dl2dn game by game) and b2b smoke (12 / 12 == sweep) pass |
| Fallback | c23_dl2dn | `my_agents/SUBMIT_r4_dl2dn.yaml` | the validated baseline (A failed, so c30_c2lo is not a fallback) |

## 2. Before / after (v3.13.0, paired, same opponents / seeds / sides; d = points per game vs base, 95 % CI = crossed
opponent x seed bootstrap, 1,000 resamples)

| Step | Candidate vs base | Set (fresh?) | n pairs | d [95 % CI] | W cand / base | HP/g | Verdict |
|---|---|---|---|---|---|---|---|
| B (c0 fix) | c36_tdo vs dl2dn | vbroad3 x vb3c0_12 (fresh at registration) | 1,992 | +0.203 [+0.063, +0.352] | 1,721 / 1,582 | +4.2 | PASS |
| C (bundle) | c37_hj vs dl2dn | vbroad3 x vb3s15 | 2,490 | +0.028 [-0.006, +0.062] | 2,079 / 2,056 | +0.2 | FAIL |
| A (c2 crash fix) | c30_c2lo vs dl2dn | vb3_40 x c2lo36 | 1,440 | +0.241 [-0.058, +0.533] | 1,190 / 1,076 | +23.3 | FAIL |
| Cycle 40 V | c40_tdv vs dl2dn | vbroad4 x vb4c0_16 (fresh) | 2,656 | +0.035 [-0.005, +0.079] | 2,171 / 2,141 | +0.8 | FAIL (and d_V < d_T) |
| Cycle 40 T | c36_tdo vs dl2dn (B re-test) | vbroad4 x vb4c0_16 (fresh) | 2,656 | +0.157 [+0.026, +0.313] | 2,281 / 2,141 | +5.7 | PASS (B holds, 3rd fresh set) |
| IC panel | c36_tdo vs dl2dn | sdk_ex x icx16, both sides | 288 | net wins lost 0 | | | PASS |
| Test 2 (NI) | c36_tdo vs dl2dn | test2 x t2s8 (blind) | 1,344 | -0.021 [-0.060, +0.011] (c0 -0.083, other cells 0) | 1,233 / 1,242 | +0.4 | FAIL -> pick = dl2dn |
| Post-selection check | pick vs dl2dn | vbroad5 x vb5s16 | - | | | | not needed (pick = dl2dn; chain runs dl2dn rows only) |
| Cycle 42 V | c42_dl vs dl2dn (c2 turn gate) | vbroad6 x c2v16 (fresh) | 2,656 | +0.122 [+0.038, +0.211] | 2,304 / 2,188 | +15.3 | PASS |
| Cycle 42 T | c42_dl vs dl2dn | vbroad7 x c2t16 (blind) | 2,656 | +0.027 [-0.057, +0.121] | 2,171 / 2,147 | +11.2 | FAIL by rule (gain not proven); never worse in any set -> USER OVERRIDE 11-16: pick = c42_dl |
| Cycle 43 | c0 tdf twin vs pick | vbroad8 (332) x c0x16 | - | | | | skipped (registered: dl2dn has no c43 twin) |
| Cycle 44 | c2 < 6,200 ft no-delay twin vs pick | vbroad10 x c2lo16 (+ boundary c2b8) | partial | | | | DROPPED 11-16 (CPU given to cycle 52; not stacked) |
| Cycle 45 (blind) | final pick vs dl2dn, NI per start band | test3 x c2s45 | - | | | | not run; test3 was used for the blind runs T51 / T53 below |
| Cycle 50 V | c50_g13 (c2 gate also in c1 / c3) vs dl2dn | vbroad5 c1 / c3 keys | | -0.337 [-0.471, -0.224] | flips +33 / -182 | | FAIL (rejected) |
| Cycle 51 conf. | c51_rdgh (anti-runner) vs dl2dn | runner pool run1 x run_s4b (fresh) | 192 | W 68.2 -> 83.3 % | flips +39 / -10 | | PASS |
| Cycle 51 T51 (blind NI) | rdgh twin vs pick | test3 x 8 fresh seeds | 1,344 | net wins lost 0 | | -0.97 | PASS, borderline (limit -1) |
| Cycle 52 conf. | c52_sk35 (pull skip) vs c42_dl | 240 fresh keys | 240 | pass-1 net damage +1.5 [+0.5, +3.0] | 205 / 203 | +0.7 | PASS |
| Cycle 53 runner | c53_rg12 (anti-runner armed after 12 s) vs pick | run1 x run_s4b | 192 | +0.490 +-0.168 | 159 / 132 | +4.7 | PASS |
| Cycle 53 T53 (blind NI) | stack c53_sk35rg12 vs pick | test3 x 8 T51 seeds | 1,344 | +0.002 +-0.012 | 1,253 / 1,252 | -0.91 [-1.61, -0.31] | PASS by rule; HP cost real |
| Cycle 53 N2 (safety net) | stack vs dl2dn rows | 600 random vbroad5 non-c2 keys | 600 | net wins lost -2 | 515 / 513 | +0.14 | PASS |
| Cycle 54 standard | V = c54_sk35rgh vs pick | T53 (not blind for V) + N2 (clean) | 1,944 | net wins lost -3 | T53 1,253 / 1,252; N2 515 / 513 | +0.07 (stack -0.59) | PASS |
| Cycle 54 runner | V vs pick | run1 x run_s4b (reused) / run_s4c (FRESH) | 192 / 192 | | 162 / 132; 153 / 134 (flips +28 / -9) | +4.5 / +0.8 | PASS -> FINAL = V (stack on fresh: 145 / 134, +33 / -22) |
| Check E | V vs pick | 400 unused vbroad5 non-c2 + 400 vbroad7 c2 keys (clean) | 800 | net wins lost -6 | 667 / 661 (c2 half 332 / 329) | +0.38 [-0.10, +0.94] | PASS |
| Cycle 55 conf. | c55_ua300u (aim above when merging from below) vs c52_sk35 | 240 fresh keys | 240 | pass-1 net damage +3.2 [+1.6, +4.8] | 206 / 205 | +3.05 | PASS |
| Cycle 55 blind NI | c55_ua300urgh vs c54_sk35rgh | the 800 check-E keys | 800 | net wins lost +5 (limit 8) | 662 / 667 | -0.11 [-1.34, +1.02] | PASS by rule; lab outcome neutral (c3 -4 wins); adopted 17:51, REVERTED 18:55 after real scrim 8 |

Lab battery (battery_v340d stand-ins, v3.13): dl2dn 120 / 120 (40-0-0), c37_hj 120 / 120 - no longer discriminates.

## 3. Hypotheses vs verified results

- B: the c0 post-merge turn_down re-fire is a leak -> latch it off at the first merge. VERIFIED on fresh data (twice:
  v3.11 +0.173, v3.13 +0.203, cycle 40 +0.157), but REJECTED by the blind test 2 (-0.021 [-0.060, +0.011]).
  Cause: the whole gain is in our own-lineage mirror pools (mx6 +0.696, mx7 +0.544 per c0 game); rf -0.10..-0.13,
  adv -0.06..-0.10, bf -0.01, mut +0.17..+0.20; the test 2 opponents (mutation children of other parents) -0.083.
  A mirror-specific exploit, not a general improvement. Wins also came later (median 57 vs 38 s).
- C: two small post-merge positives (high yo-yo + head-on jink) add up. NOT VERIFIED (+0.028, CI spans 0).
- A: no extend-first delay below 6,500 ft removes the c2 split-S -> hard-deck crash. NOT VERIFIED as registered: the
  gain is real below ~6,200 ft (d +0.55..+1.05 per seed) but 6,200-6,500 ft loses (the delay helps there). Consistent
  with the 11-13 crash map (early deck losses only on starts <= 6,166 ft, none >= 6,262 ft). Below 6,200 ft the gain
  holds in every pool (+0.18..+1.94 per game, non-lineage pools included); the 6,200-6,500 ft loss is mx-only
  (-0.66 / -0.68) -> cycle 44's 6,200 ft gate targets an opponent-independent effect.
- Cycle 40: keep the re-fire while we are < 30 kt faster. NOT VERIFIED (+0.035, CI spans 0; it gives back most of
  B's gain, as the in-sample probe predicted for equal-speed mirrors). B itself re-verified on this fresh set
  (+0.157 [+0.026, +0.313]).
- Cycle 42: end the c2 delay when the foe turns toward us (one_circle). VERIFIED on the fresh V set (+0.122), NOT
  proven on the blind T set (+0.027, CI spans 0), never worse anywhere (sdk_ex +6, IC +24, real scrims c2 3 W of 3)
  -> adopted by user decision 11-16.
- Cycle 43: keep the re-fire only while the foe is >= 20 kt faster (smoke: 43 / 60 of tdo's regressions recovered,
  38 / 40 of its gains kept, in-sample). Skipped (dl2dn pick has no c43 twin).
- Cycle 44: the A gate at 6,200 ft. DROPPED unfinished (11-16).
- Cycle 45: whatever cycles 42 / 44 adopt also holds on a blind non-lineage pool (the check that caught c36_tdo).
  Replaced by the blind runs T51 / T53 on test3 (both PASS).
- Cycle 50: the c2 turn gate also helps in c1 / c3. REFUTED (-0.337): the delay there is a first-pass asset (enters
  pass 1 at 356 kt / 3.4 deg vs 303 kt / 7.1 deg with the gate).
- Cycle 51 / 53: chasing a disengaging foe in afterburner loses the return merge -> no rundown + trail 3,000 ft high
  while the range opens beyond 9 kft, armed after 12 s. VERIFIED vs runners (+14 pts win rate), but on standard
  opponents it trades HP for time (blind -0.91 HP / game): it lets a damaged foe open range and come back head-on.
- Cycle 52 (root cause of the unstable pass-1 aim): the doctrine initial pull (7 g between 4,500 and 4,000 ft slant)
  fires even with the nose on (ATA 0.1 deg) -> 4-6 deg error and a 180-270 deg roll sweep through the gun window
  (lab trace == the real c0 loss by 0.2 HP). Fix c52_sk35: commit-latched stable pursuit that skips the pull only
  when ATA <= 3.5 deg at band entry. VERIFIED (confirmation +1.5 net pass-1 damage, wins +2 / -0; attribution on
  the blind sets: wins +5 net of 1,944, HP +0.13). Rejected: gts, gtl2 / gtl4, hos, hr8, sh48, hh35 / hh35g, sk35g.
- Cycle 54: the anti-runner HP cost sits only in games we fly undamaged (87 changed blind games, -1,325 HP, 0 wins
  gained) and every runner gain follows a pass-1 hit -> arm it only once my HP < 100. VERIFIED: standard HP cost
  gone (+0.07 vs -0.59), runner gain kept on fresh seeds (+19 of 192; the un-guarded stack only +11 with 22 lost).
- Cycle 55 (real scrim 11-16 15:25 vs WhoAmI 3-1 + lab): commanded G = max(1 g, ~6 g x angle to the aim point / 20
  deg), so within ~3 deg only 1 g is flown; merging from below (54 % of head-on first passes) the nose lags a rising
  line of sight and reaches the < 2 deg tier in 22-37 % of passes vs 50-56 % otherwise. Lever: in the approach
  (6,500-3,000 ft), foe >= 300 ft above, undamaged: aim 300 ft above the foe. VERIFIED for aim (tier reached 90 ->
  112 of 240, from-below ata_min 3.7 -> 2.7); wins NOT shown to improve in the lab (confirmation +1, blind -5 of 800).
  Rejected arms: offset inside the gun window (dealt damage drops), un-guarded later passes (wins lost).
  REAL SCRIM 8 (18:42 vs Wild_Turkey, same seeds as 18:12 with the previous agent): c1 L -> W (window ATA 5.9 -> 2.8)
  but c0 W 36.6 -> W 18.2 and c3 W -> L: in steep climbs (pitch 50-60 deg) the 7 g initial pull already lands on the
  foe (0.2 deg) and with the lever it lands on the offset point 2-3 deg above it. Geometry-dependent, 1 better / 2
  worse -> NOT a reliable improvement; reverted (user decision). A pull-aware version is future work.
- Aim / missed firing (user brief): no nose oscillation (aimq scans); near-misses are a turn-rate race in a gun_track
  node already at the DSL limits; deck-blocked shots 0.43 s/g (low stakes); mirror trades are decided by the damage
  tier (< 2 deg vs our 5-7 deg) from the opening geometry, not by aim logic. Late losses: diffuse press_always
  exchanges, no single mechanism.

## 4. Remaining weaknesses

- dl2dn win rate (v3.13): 92.4 % on the blind test 2 set (c0 92 / c1 92 / c2 90 / c3 95 %), 91.9 % on fresh
  non-mirror lab pools (vbroad5: c2 83 % is the weak cell), 60.2 % against own-lineage mirrors (decided by pass-1
  geometry; real opponents are not our lineage).
- c2 low-start hard-deck band: starts below 6,200 ft are 1.69 % of all b2b games and dl2dn loses ~51 % of them to
  early deck crashes (57 / 112 on vbroad5 non-mirror pools) = the largest non-mirror loss class, unless cycle 44
  (+ the cycle 45 blind check) passes. Test 2 had no c2 start below 6,500 ft, so it never measured this band.
- Remaining c2 losses above 6,500 ft: spread (mid-fight health_zero, late timeouts on HP), no single mechanism.
- Loss / narrow-win map (dl2dn, v3.13, 3,136 non-mirror games, W 92.1 %: c0 92.7 / c1 93.2 / c2 86.0 / c3 96.4 %):
  c0 losses are mostly early pass-1 trades (44 / 57); in 27 of them we had as much WEZ time as the foe and lost on
  the damage tier (opening-geometry ATA asymmetry; no nose oscillation in the aim scans). Narrow wins (HP < 50):
  c0 31 %, c2 26 %, c1 24 %, c3 13 % of games, mostly the same pass-1 trades - the HP lever is pass-1 geometry, and
  every c0 change so far (B, cycle 40, C) was mirror-only or failed blind. c3 deck losses (9) come from two start
  geometries (post-pass-1 steep dive; four earlier fixes failed).
- Still open after cycle 54: large-error approaches (most of the ~4 deg mean window-entry error; the pull is needed
  there) and drift inside the gun window; real opponents that hold ~1 deg to the merge (The_Chase scrim 11-16: 1-3,
  losses by 0.2 / 11.0 / 5.3 HP with c42_dl; no real scrim yet with the final); c0 post-merge re-fire (tdo / tdv,
  user decision); deck margin in c2 gate wins (1,747 ft minimum in one real win); runner pool c2 on fresh seeds
  42 -> 40; the reused runner seeds overstated the anti-runner gain (+30 vs +19 fresh).
- The R4 tree must still be checked in neutral / perch / butterfly before the 11-18 league round (it changes global
  doctrine nodes only through the b2b branches, but this was not re-measured).

## 5. Reproduce

```text
python lab/r2_tools/r4final.py get final              # the current pick
python lab/r2_tools/r4final.py select                 # A / B / C verdicts (re-reads lab/results)
python lab/league.py --fast --scenario back_to_back --workers 8 --out lab/results/vbroad3.jsonl \
    --opps lab/archetypes/vbroad3.txt --seeds lab/_chk/vb3c0_12.txt my_agents/_sweep/r4/c23_dl2dn.yaml my_agents/_sweep/r4/c36_tdo.yaml
python lab/r2_tools/mk_r4.py --r4c42 | --r4c43 | --r4c44 | --r4c52 | --r4c53   # regenerate the cycle twins (c54 is in --r4c53)
python lab/r2_tools/r4final.py finalize c54_sk35rgh   # rewrite the submission from the sweep file
python lab/r2_tools/battery.py my_agents/SUBMIT_r4_final.yaml b340d_final_c54 --workers 3   # lab battery, expect == dl2dn
```

## 6. Experiment log

`lab/R4_PLAN.md` (every pre-registration, result, review and rejected candidate, timestamped KST).
