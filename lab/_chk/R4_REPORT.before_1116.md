# Round 4 (back_to_back) final report

Status: DRAFT 11-15 05:20 KST. Pending results are marked PENDING; the decision rules were all
pre-registered in `lab/R4_PLAN.md` before their data existed. Engine = SDK v3.13.0 (env c7f2f552dbe1c590,
Earth rotation off = the R4 competition engine). Development freeze 11-16 21:00 KST.

## 1. Recommendation

| Role | Agent | File | Why |
|---|---|---|---|
| Submit | c23_dl2dn for now (test 2 rejected c36_tdo); cycles 42 / 44 may add a c2 change | `my_agents/SUBMIT_r4_final.yaml` | written mechanically by `lab/r2_tools/r4final.py`; currently byte-identical to the fallback |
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
| Cycle 42 V / T | c2 turn-gate twin vs pick | vbroad6 x c2v16 / vbroad7 x c2t16 | PENDING | | | | PENDING |
| Cycle 43 | c0 tdf twin vs pick | vbroad8 (332) x c0x16 | - | | | | skipped (registered: dl2dn has no c43 twin) |
| Cycle 44 | c2 < 6,200 ft no-delay twin vs pick | vbroad10 x c2lo16 (+ boundary c2b8) | PENDING | | | | PENDING |
| Cycle 45 (blind) | final pick vs dl2dn, NI per start band (< / >= 6,200 ft) | test3 (168, non-lineage) x c2s45 (fresh) | PENDING | | | | PENDING (only if 42 / 44 adopted something) |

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
- Cycle 42: end the c2 delay when the foe turns toward us (one_circle). PENDING.
- Cycle 43: keep the re-fire only while the foe is >= 20 kt faster (smoke: 43 / 60 of tdo's regressions recovered,
  38 / 40 of its gains kept, in-sample). PENDING.
- Cycle 44: the A gate at 6,200 ft. PENDING.
- Cycle 45: whatever cycles 42 / 44 adopt also holds on a blind non-lineage pool (the check that caught c36_tdo).
  PENDING.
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
- The R4 tree must still be checked in neutral / perch / butterfly before the 11-18 league round (it changes global
  doctrine nodes only through the b2b branches, but this was not re-measured).

## 5. Reproduce

```text
python lab/r2_tools/r4final.py get final              # the current pick
python lab/r2_tools/r4final.py select                 # A / B / C verdicts (re-reads lab/results)
python lab/league.py --fast --scenario back_to_back --workers 8 --out lab/results/vbroad3.jsonl \
    --opps lab/archetypes/vbroad3.txt --seeds lab/_chk/vb3c0_12.txt my_agents/_sweep/r4/c23_dl2dn.yaml my_agents/_sweep/r4/c36_tdo.yaml
python lab/r2_tools/mk_r4.py --r4c42 | --r4c43 | --r4c44   # regenerate the cycle twins
```

## 6. Experiment log

`lab/R4_PLAN.md` (every pre-registration, result, review and rejected candidate, timestamped KST).
