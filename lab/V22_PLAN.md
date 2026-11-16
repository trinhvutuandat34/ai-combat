# V22 plan - defense first, real-field opponent families (2026-10-13)

Next-round format is not announced. Priority set by the user: fix ApexV20's defensive weaknesses, then build stronger,
more diverse opponent archetypes from all available replays, without overfitting to any single opponent or scenario.

## 1. What the real R2 replays say (lab/results/real_r2_league.jsonl, real_r2_feat.jsonl)

236 stage-1 games (59 teams x 2 seeds x 2 roles) + 6 live games, parsed by lab/r2_tools/r2real.py / r2feat.py.
ApexV20: offense 117-1 (one 300 s no-contact vs a runner), defense 83-35 (70 %; lab FINALs had said 77-85 %).

Attack styles seen when they attacked us (observable only: speed, afterburner, Nz, pitch, ATA):

| style | share | our defense | notes |
|---|---|---|---|
| press (no AB, 442-466 KCAS) | 64 % | 57-18 | all go extend -> reverse at 16 kft -> head-on passes at 54-62 s and 67-80 s; losses = they enter the window better pointed (median ATA 7.7 vs 12.2 deg in our wins) |
| ab_cap (AB then ~490-540 KCAS) | 14 % | 5-12 | reach 3 kft in ~10-26 s, follow our break at Nz 5-6, dive 4-11 kft |
| ab_full (AB to 550-650 KCAS) | 22 % | 21-5 | nose-low, overshoot more often |

Seed 4158868406 (start 6.5 kft, +114 kt) is the killer: the extension abort (>390 KCAS, closing >= 150 fps inside
5.5 kft) fires at ~4.5-5 s, def_break_lag turns ~60 deg, then hands over to press_always (pure) at nose_far 120: the
two alternate 3-7 times, nose-low (-40..-80 deg) at 305-375 KCAS, and the attacker shoots one-sided at ATA 15-26
(50 one-sided bursts, ~1,500 HP over the league). Live final (seed 2018016635, 5.4 kft start): extension to 4 kft at
11 s, lag break, tracked at ATA 6-7 -> 100 HP in 2.7 s.

When THEY defended against our afterburner rundown: AB straight extension (pitch -2..-7) survived longest (median 92 s),
dive-extension 58 s (one 300 s escape), zoom 25 s, hard break 24 s.

## 2. Opponent families (lab/r2_tools/mk_realfam.py)

Hand-written DSL style families; every parameter drawn from a range bracketing the observed aggregate (no tick or
per-team fitting - rulebook 11). Attack {press, ab_cap, ab_full} x defense {break, zoom, extend, dive} x head-on
{stable, lead, aimoff}, stratified (equal counts), plus deck floor 2.5-5 kft, gun node 3-4.5 kft, optional overshoot
control. Real-field weights (press .64 / ab_cap .14 / ab_full .22) are applied when SCORING, not when generating.

| set | seed | use |
|---|---|---|
| rf_dev | 20261013 | screens and tuning |
| rf_val | 20261014 | validation of the screen winner(s) only |
| rf_test | 20261015 | one-shot release gate only |

Calibration (not a target): ApexV20 vs rf_dev on the four real seeds (lab/seeds/r2real4.txt, 144 games,
lab/results/calib_rf.jsonl): press 38-10 (79 %), ab_cap 34-13-1D (71 %), ab_full 33-15 (69 %); real-weighted 75.7 %
vs the real league's 70.3 % (old lab FINAL sets: 77-85 %). The final's seed 2018016635 is reproduced (ab_cap 2-9);
rf_02 on 4158868406 replays the real KF-1 / The_Chase sequence almost tick for tick (abort 4.5 s, break, press handoff
8.5 s, first hit 10.9 s at ATA 24, our speed pinned at 375 KCAS by the doctrine power schedule while the attacker
holds 460-500). The older RL-style families (rlfam/rltt) reproduce the live-final death (rlf_04 18.3 s vs real
18.1 s) but not the 4158868406 deaths (23/24 lab wins vs 9 real losses).

## 3. Candidates (lab/r2_tools/mk_r4.py gen_v22*, ApexV20 base, one change each first)

x_dfe15 / x_dfe0 (extension aim -1,500 / 0, V20 +1,000), x_noab (no fast-closure abort), x_nab_dfe (both),
x_bn90 / x_bn60 (def_break_lag held until nose within 90 / 60 deg - break hysteresis).

### 3.1 Screen results (lab/results/v22_scr1.jsonl, defense, rf_dev x perch_screen10, 360 cells each)

ApexV20 base: ab_cap 45/120, ab_full 73/120, press 96/120.

| cand | ab_cap | ab_full | press | wins +/- | verdict |
|---|---|---|---|---|---|
| x_dfe15 (ext aim -1,500) | +15.8 % | -3.3 % | -8.3 % | +54/-49 | press cost |
| x_dfe5 (+500) | +8.3 % | -0.8 % | -5.0 % | +30/-27 | press cost |
| x_dfe0 (0) | +12.5 % | +5.8 % | -0.8 % | +40/-19 | lead, but see below |
| x_dfem5 (-500) | +8.3 % | -1.0 % | -8.3 % | +27/-27 | press cost |
| x_noab (no fast-closure abort) | +3.3 % | -5.0 % | 0 | +7/-9 | no |
| x_bn90 (break held to 90 deg) | +1.7 % | -1.7 % | 0 | +12/-12 | no effect |
| x_pab60 (max-thrust press) | -1.7 % | -5.0 % | 0 | +21/-29 | no |
| x_cdfe (dive only > 420 KCAS & closing) | +0.9 % | -1.0 % | 0 | +5/-5 | gate fires too late |
| x_brd (afterburner break) | -8.3 % | -4.3 % | 0 | +9/-17 (206 cells) | no |

Every lower extension aim wins 8-16 % against capped-AB attackers, but the press column is non-monotonic (+500 -5 %,
0 -0.8 %, -500 -8.3 %, -1,500 -8.3 %): on average ~-5.6 % on the 64 %-weight style, so x_dfe0's press result is most
likely a lucky draw of a chaotic post-reversal fight. Screen 3 (chain92) therefore changes the extension ONLY against
an afterburner attacker - `foe faster than ~470 KCAS`, impossible for a non-AB pursuit (power schedule cap ~465; real
press attackers <= 466 KCAS in the first 30 s): x_abx0 / x_abx15. Press games are identical by construction (checked
on 3 press cells: same winner and end time).

Screen 3 result (rf_dev_ab, 240 cells): x_abx0 ab_cap +10.8 %, ab_full +4.2 %, wins +30/-12 (press identical by
construction) = perch-defense candidate; x_abx15 +33/-18 (ab_full -0.9 %). 2026-10-13 23:00 the user announced a
provisional round 3 in neutral_duel (lab/R3_PLAN.md), so this perch work is PARKED: x_abx0 has not been validated
(chain88 -cands x_abx0 would do it: rf_val x v22_val10 both roles + rltt_val).

## 4. Pre-registered decision rule

Screen (chain86): defense vs rf_dev x perch_screen10 (360 games per candidate). Score = style-weighted defense
points per game vs ApexV20 (paired), plus per-style W counts; a candidate advances only if no attack style loses more
than 5 % of its games net. Combinations of advancing changes are screened the same way.

Validation: rf_val x 10 fresh seeds (lab/seeds/v22_val10.txt, Random(20261016)), BOTH roles, plus rltt_val; weighted
points/pair vs ApexV20 with 2-way bootstrap 90 % lower bound > 0.

Release gate (one shot, untouched data): rf_test + a fresh unseen/zoo set (unseen10 seed 20261100, r2final10 seed
20261101) x lab/seeds/final10_20.txt (Random(20261102)), both roles: weighted points/pair >= +0 with the bootstrap
lower bound > -0.05 and no style worse by > 5 %; neutral_duel 620 games: wins lost <= wins gained; training-centre
battery >= 111. Real-seed cells (r2real4) are reported, never gated on.
