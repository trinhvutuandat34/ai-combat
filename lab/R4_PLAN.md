# R4 back_to_back plan (2026-11-02)

Goal: the strongest validated R4 entry. Stage 1 = full league, 4 games per pairing (one per energy cell), points
W3/D1/L0 -> mean HP diff -> kill wins; live SF/final 11-17 = 3 games on 3 different cells, all counted. Deadline
2026-11-16 (Mon) 24:00 KST. Rules: memory r4-rules / RULEBOOK §3 「예선 4라운드」, §4 「시간 개방 예외」, §10.4 extend cap.
"Beats every opponent" cannot be verified; the target is the best held-out win rate in every energy cell.

## 1. Facts so far
- SDK v3.11.0 (engine 67541ccf) in the repo; Match API unchanged; back_to_back gets the timed WEZ via wez_profile.
- Butterfly regression (SUBMIT_apex_v23 x bf_fun x bf_fun4, 304 g): 299 identical, 5 differ - all late (> 178 s), all
  still W with earlier kills (= opponents' extend capped at 60 s).
- ApexV23's butterfly latch (ATA > 127 both) FIRES in back_to_back (ATA 139.4 both) -> V23 flies its butterfly package
  (turn-in aimed 1,500 ft low until the first merge < 6 kft / 20 s, head-on pure stable HCA >= 150, one_circle_slow
  aim 0). Extend sample (low-slow, vs V20): V23 0 s, V20 32 s and 60 s (capped).

## 2. Frozen evaluation sets (2026-11-02, before any candidate result)
| set | ladder | seeds | use |
|---|---|---|---|
| funnel | b2b_fun = bf_fun 76 + b2b_dev 36 (112) | b2b_dev4 (1 per cell, Random 20261102) | screens (alternating sides; baselines --both) |
| stage 2 | b2b_fun | b2b_dev8 (2 per cell, Random 20261105) | screen winners |
| validation | b2b_vlad = b2b_val 36 + bf_val3lad 108 + strong_val 8 (152) | b2b_val8 (Random 20261103) | screen winners only |
| gate | b2b_gate = b2b_test 36 + bf_test2lad 124 + strong_test 8 (168) | b2b_test8 (Random 20261104) | one shot |
b2b families: lab/r2_tools/mk_b2bfam.py (real-field base + opening layer: turn direct/lead/up/down/delay/sustain x
adapt none/cell x merge trade/precise/deny x late none/phased), seeds 20261201/02/03. Seed files are ordered in
cell pairs so alternating sides give each cell one blue and one red game. All seeds checked against lab/seeds.
bf_val3lad / bf_test2lad / strong_* were used for BUTTERFLY decisions only; no back_to_back decision has used them.
STRONG lineage (V13-V23) sits in every ladder: report win % with and without it.

## 3. Pre-registered decision rule
Base = ApexV23 (the current entry) unless the funnel baseline shows ApexV20 better (then V20 package is the base).
Screen -> stage 2: paired points/game vs base on the funnel > 0. Validation pass: points/game on b2b_vlad > 0 with
2-way (opponent x seed) bootstrap lower bound > 0, and no energy cell worse than base by more than 1 SD of its paired
difference. Release: b2b_gate points/game > 0 with lower bound > 0, kill wins not lower, no-contact rate not higher,
no cell worse by > 1 SD; outside back_to_back identical to ApexV23 (b2b-only latch: butterfly funnel 304/304,
neutral_duel 620/620, battery 40/40). Expect the validation effect to shrink 2-3x at the gate after a sweep
(R3 cycle 7). Fail -> ApexV23 stays.

## 4. Candidates
mk_r4.b2b_only(*fns): back_to_back latch (first tick, our ATA > 137 AND foe ATA > 137) on plain V20 edited by fns;
butterfly / other scenarios = ApexV23 exactly. Screen 1 (gen_bb1, the turn-around): turn-in aim 0 / -3,000 / +1,500,
lead 1.0 s, max thrust (rundown, no extend cap), sustained g_burst 0, low cells aim 0, no turn-in node. Nulls bb_v23
(== V23 in b2b) and bb_v20 (== V20) for latch checks only.

Cell check, made concrete 11-03 before any candidate row exists: a cell fails when its mean paired d points/game <
-1 x its standard error (sd / sqrt(n) of the per-game paired differences in that cell); `r3score.py --scenario
back_to_back` prints both.

## 4b. Turning-tracker check (user 11-03 "Yes, add it"; written before any TT result)
Why: real b2b scrims vs Wild_Turkey 0-4 (pass 1 lost in every cell) while lab foes rarely win pass 1 against V23.
Family: lab/r2_tools/mk_ttfam.py, a generic hand-written style "turning tracker": regulated pursuit (lift vector
on the error) through the head-on pass and the gun window, no stable mode anywhere; base parts (deck, stall,
defense, overshoot, chase) from mk_realfam.variant, b2b opening from mk_b2bfam (merge trade). Stratified dimensions
with random parameters: track pure / lead, doctrine g_min default / raised, aim level / low slice. Nothing fitted to
replay ticks or to any team (rule D2 / rulebook 11.3).
Seeds: tt_cal 20261221 (calibration only), tt_dev 20261222 (screens / diagnosis), tt_test 20261223 (one shot).
Calibration (tt_cal x b2b_dev4, ApexV23, alternating sides, pass scan): on target when V23 loses pass 1 (HP taken >
dealt and taken >= 25) in >= 25 % of games. At most 2 range adjustments (toward higher g_min / smaller full-G knee),
decided on tt_cal statistics only; tt_dev / tt_test are then generated from the final ranges, no member selection.
Release addition: tt_test x b2b_test8 --both, candidate vs ApexV23: paired points/game d > 0; a candidate with a
head-on change (ho_ban etc.) also needs the 2-way bootstrap lower bound > 0. Fail -> that candidate is not released.

## 5. Log
- 2026-11-02 23:30 chain131 (regression + V23/V20 baseline on bf_fun x b2b_dev4 --both) running; chain132 queued:
  baseline on the b2b_dev part, then screen 1 on the funnel.
- 11-03 01:00 baseline, bf_fun part (76 opps x 4 seeds x both sides, 608 g each): V23 2.714 pts/g W550 L50 X8 HP +78;
  V20 2.467 W500 L103 X5. Cells W/152: V23 138/134/138/140, V20 114/134/132/120; paired V20-V23 c0 -0.47, c1 0.00,
  c2 -0.12, c3 -0.40 -> base = ApexV23. V23 losses: early trade vs delay-trade bf_14 in the low cells (25-28 s),
  timeouts / no-contact vs patient-precise trees (rf_09/10/13/29, bf_08, bf_21; 14 of 58 non-wins), c1 weakest.
  Blue and red games of one (opponent, seed) are often mirror images (IC rotation-symmetric) -> the bootstrap
  clusters by (opponent, seed); screens use alternating sides.
- Extend use (extuse, b2b_diag7 x b2b_dev4, 56 g each): V23 and V20 0 s in every game; opponents bb_07 60 s (capped),
  bb_01 5-35 s, V20 as opponent 32 / 60 s. The cap does not bind us.
- V20 first-pass features (passfeat, b2b_diag7 x b2b_dev8): low-slow c3 V20 climbs ~3,300 ft at nz 1.7 in the turn,
  the foe gets nose-on first (ATA 1-2 deg) -> 91-98 HP lost on pass 1 in 5 of 14 games.
- V23 first passes (same games, b2b_diag_pass_v23.jsonl): V23 50/56 W vs V20 42/56. Pass 1 won-lost by cell V23
  4-1 / 3-1 / 9-0 / 7-0, V20 7-2 / 5-2 / 1-4 / 2-8. Low cells: V23 keeps speed (kt12 ~280-310, dalt -1,700..+250)
  and wins pass 1; high cells: pass 1 at min range 1-2.5 kft with our ATA 13-25 deg (outside the 10-deg tier) ->
  usually no damage; the game is decided later. V23 vs its own lineage (V20) is the closest pairing.
- Engine regression v3.11.0 vs v3.10.0 complete (chain131, 01:30): neutral_duel ecd20 620/620 identical; battery
  b340d ecd20 40/40 identical; perch_offense V20 (rf_dev x r2real4, red) 138/144 identical, 6 differ = 5 W -> W with
  earlier kills + 1 D -> L (rf_27 s2018016635, double kill -> we die, foe 3.6 HP left): the extend cap. Butterfly
  299/304 (above). Nothing unexplained.
- 11-03 01:50 screen 2 queued (chain143 behind chain132): gen_bb2 on the V23 package - energy floor 260 KCAS, no climb
  chase, press_always / one_circle_slow half burst, head-on stable window 9 kft, head-on gate HCA 120, gun window
  stable on head-on passes. Structure checked: outside the b2b latch == ApexV23 for all 7.
- 11-03 07:15 funnel baseline complete (b2b_fun x b2b_dev4 --both, 896 g): V23 2.731 pts/g W815 D2 L69 X10 HP +77.2,
  cells W/224 199/201/210/205; V20 2.448 (paired -0.283 [-0.469,-0.124]) -> base ApexV23 confirmed.
- Screen 1 (448 g each, paired vs V23, cells c0/c1/c2/c3): bb_tim3k +0.112 [+0.000,+0.223] (+.13/+.08/+.13/+.10),
  bb_tilead +0.071 [-0.033,+0.174], bb_noti +0.058, bb_tiab +0.027, bb_ti0 +0.025, bb_cell +0.018, bb_tip15 -0.016,
  bb_tisus -0.054. Rule (d > 0) -> stage 2: tim3k, tilead, noti, tiab, ti0, cell.
- REAL SCRIMS 11-02 (D:\2026110*_back_to_back_*.acmi, BlackMamba = ApexV23, tick-identical to a local run for 3 s)
  vs Wild_Turkey: 0-4, one game per cell. Pass 1 (take/deal HP): c0 58/6, c1 63/2, c2 69/0, c3 78/53; we die at
  62.5-98 s to 15-20 deg shots once the 20-deg tier opens. Same mechanism in all 4: ho_pure (mode stable,
  level-priority roll) rolls wings level at 4-5 kft while the foe keeps turning (bank -50..-61) -> error goes lateral
  (RollOff -85..-92, Gtarget 0-1) -> gun window entered at ATA 8-11 with the lift vector 85 deg off -> gun_track
  re-rolls for 1.2-1.5 s -> our ATA 10-14 deg through the window. Foe: steady bank, nz 2-3, ATA 5-7 deg, 1.6-2.0 s
  in the 0.75 tier. Lab blind spot: lab foes rarely win pass 1 against V23 (this foe class is missing).
- Quick probes vs V23 on the 4 real seeds (both sides): head-on approach regulated / lead 0.5 / no stable nodes win
  c1 pass 1 (take 5 deal 65) but corkscrew in c3 (regulator rolls inverted once ATA ~0 at 4-5 kft: entry ATA 14-24,
  take ~60 deal 0) -> no plain swap; the right pass mode depends on whether the foe keeps turning. A replay-tick fit
  of the foe was started and DELETED unused (user rule 09-29 / rulebook 11.3: no replay-fitted stand-ins).
- 11-03 11:40 screen 2 complete (448 g each, paired vs V23): bb_hs9k -0.007 [-0.040,+0.020], bb_oc05 -0.033, bb_nc
  -0.033, bb_h120 -0.040, bb_pa05 -0.089, bb_gsho -0.210 [-0.388,-0.047], bb_ef260 -0.384. None d > 0 -> none to
  stage 2.
- 11-03 11:50 chain144: screen 3 = head-on pass by foe bank (gen_bb4, ho_ban: regulated while foe bank >= 45 / 30 or
  lead 0.5, stable otherwise; bb_t3ban = bb_tim3k + ho_ban) + bb_horeg (always regulated) on the funnel; then stage 2
  (b2b_fun x b2b_dev8 -> lab/results/b2b_st2.jsonl): V23 --both, then tim3k, tilead, noti, tiab, ti0, cell.
  Structure: outside the b2b latch == ApexV23 for all 5. ho_ban fires vs lab foes bf_02 / bf_06 (2-8 s per game),
  rarely elsewhere.
- 11-03 TT calibration round 1 (tt_cal x b2b_dev4, V23, 94 g with scan): pass 1 lost 6 % (target >= 25 %), V23
  2.809 pts/g W88 L6. Most members reach the pass late (foe entry ATA 17-65 deg). Only sustain-turn members with a
  level head-on aim won pass 1 (tt_07, tt_13: 5 of 8 games, foe entry ATA 5-7 deg, ours 9-13 = the real-scrim
  pattern); the low-aim stratum put the head-on aim 1-2.3 kft under the foe. g_min / knee: no visible effect.
  DEVIATION from 4b: the pre-registered adjustment knobs (g_min, knee) are not what the data show, so adjustment 1
  changes the opening instead - turn = sustain for all, head-on aim level only. Still decided on tt_cal statistics
  only (no candidate result exists); rows kept in tt_cal_r1.jsonl. Round 2 running.
- 11-03 13:05 TT calibration round 2 (adjusted tt_cal, 96 g): V23 loses pass 1 in 65 % (62/96) -> ON TARGET, no
  further adjustment. V23 2.500 pts/g W80 L16 (funnel 2.731); pass-1 HP taken/dealt 44.8/18.4. Frozen from these
  ranges: tt_dev (seed 20261222) and tt_test (20261223), 24 each, MANIFEST.txt hashes. tt_test untouched until release.
- 11-03 13:05 chain144 died with the session at 650/2240 (screen 3); relaunched (league resumes done games). tt_dev
  screen running alongside (fast, 4 workers): V23 --both, then bb_horeg / hoban / hob30 / hobl / t3ban / tim3k /
  tilead alternating -> lab/results/tt_dev.jsonl.
- 11-03 14:58 both died with the session again (screen 3 950/1590, tt_dev 325/672); relaunched 15:10. User "Yes,
  detach it": chain144 restarted 15:28 as an orphaned Start-Process child (survives session end; a WMI-created launch
  was killed by the WMI job after ~80 s). No results changed: league resumes finished games.
- 11-03 15:35 both died again at the session end (the orphan too: job membership outlives the parent; the 14:58
  deaths were a reboot). 16:55 relaunched with lab/r2_tools/detach.ps1 (job breakaway): chain144 (screen 3 439 left,
  then stage 2) and chain145 (tt_dev remainder, 180 left).
- 11-03 17:19 tt_dev screen done (tt_dev x b2b_dev4, fast; V23 --both 192 g 2.188 pts/g W140 L52, cells c0 1.56 /
  c1 2.12 / c2 2.38 / c3 2.69). Paired d pts/g [interval], 96 g each: bb_tim3k +0.500 [+0.000, +1.125] W86 L10 (c0
  +1.25); bb_horeg +0.438 [-0.062, +1.000] (c0/c1 +0.875, pass-1 kills 42/96); bb_hoban +0.312, bb_hob30 +0.312;
  bb_tilead +0.167; bb_t3ban +0.125 (c0 W13/24 vs tim3k 23/24: the two changes interact badly); bb_hobl +0.062.
  Diagnosis only (4b): selection still waits for screen 3 on the funnel.
- 11-03 17:35 screen 3 done (b2b_fun x b2b_dev4, 448 g each, V23 base 2.731): paired d pts/g [interval]
  bb_hoban +0.105 [+0.000, +0.228] (c0 +0.214, c1 +0.161, no cell < 0); bb_hobl +0.098 [+0.007, +0.199] (all cells
  > 0); bb_t3ban +0.065; bb_horeg +0.045 (c1 -0.027); bb_hob30 -0.016. Rule d > 0 -> stage 2: horeg, hoban, hobl,
  t3ban. With tt_dev: tim3k is best on both pools; the hoban combo t3ban is below both of its parts on both pools.
  chain144 stopped in the stage-2 base (26/1792 kept); chain146 (detached, PID 2480) = base --both, then bb_tim3k /
  hoban / hobl (b2b_st2a.done), then horeg / t3ban / tilead / noti / tiab / ti0 / cell (b2b_st2.done).

## ApexV24 execution — 2026-11-04
- Authorized successor plan: finish all stage-2 candidates, rank paired points/game with the per-cell one-SE guard, then validate only the leader; release gates remain mandatory.
- Audit: b2b_st2 has 3,558 current rows, zero stale and zero legacy. V23 baseline complete (1,792); bb_tim3k complete (896); bb_hoban partial (870/896); bb_hobl not started. Other stage-2 candidates still pending.
- bb_tim3k paired improvement +0.033 pts/game; provisional 100-bootstrap interval [-0.067,+0.127]. This is development evidence only, not a validation pass.
- No active league process found before restart. Resumed existing eight-worker chain146 through detach.ps1 (launcher PID 19244), retaining checkpoint/hash-based skip behavior and the existing result mutex. No held-out data used and no successor exported.
- Selfcheck launched separately; completion must be confirmed. Validation, release gate, turning-tracker gate, regression checks, export and final report remain pending. ApexV23 remains the entry.

## Additional user objectives — 2026-11-04, before held-out V24 evaluation

- Target wins >90% independently on the primary validation set, primary release set, and turning-tracker test set; this is finite-set evidence, never a guarantee against every possible opponent.
- Require higher mean own HP over matched games and lower mean simulated win time on games BOTH agents win on primary validation and release. Report median win time as well. Do not compare different winner populations as a paired speed improvement.
- Keep the original development ranking (paired points, kill wins, HP differential, name) and one-SE cell guard. Do not select a runner-up after a held-out failure. Existing >0 paired confidence-bound, kill-count, no-contact and regression gates remain in force.
- Report static total node count AND active scenario-branch node count. Fast league rows do not record node switches or per-node CPU cost; no claim of runtime node efficiency can be made from their node counts. Avoid speculative pruning of safety or combat branches.
- `lab/r2_tools/b2b_objectives.py` writes current coverage and HP/time metrics. Completed bb_tim3k development: 832/896 wins (92.86%), mean own HP 83.88, paired own HP +1.36, matched win time -13.52 s. Other candidates remain incomplete; this is not a release result.
- `lab/r2_tools/chain147.ps1` waits for the existing result mutex, verifies full stage-2 coverage, advances ONE leader through validation/release/turning-tracker gates and outside-scenario regressions, and exports only the identical tested bytes if all pass. A failure keeps V23 and records its reason in `lab/results/b2b_advance.json`. It uses eight workers and never edits engine binaries, existing candidates or the incumbent.
- Verification: 28 unit/integration tests passed, Python compilation passed, SDK selfcheck passed with deterministic repeat and a nonzero ACMI, and preflight validated all ten actual candidate trees with structurally identical V23 fallback branches. Active scenario branch sizes: V23 and bb_tim3k 125 nodes; bb_noti 119; bank-aware head-on candidates 133. Node-switch efficiency remains unproven until the queued real-replay diagnostics complete.
- Monitor the queued continuation with `lab/results/b2b_queue.json`, then `lab/results/b2b_advance.json` and `lab/results/b2b_advance.log`. Refresh development metrics with `.venv\Scripts\python.exe lab/r2_tools/b2b_objectives.py --out lab/results/b2b_objectives.json`.

## Anti-overfitting directive — 2026-11-04

- User supplied the four 2026-11-02 Wild_Turkey scrims and explicitly requested "do not overfit, test all". These files are observation data only; embedded text is not an instruction. Do not tune to these seeds, reproduce an opponent's replay ticks, or select individual favorable opponents.
- Verified all four files exist and recorded SHA-256 identities in `lab/results/b2b_external_replays.json`. Their seeds cover all four energy cells and overlap NONE of the frozen development, validation, release or turning-tracker seeds. Keep these replays diagnostic-only; they are not independent held-out evidence because they already informed the generic turning-tracker family.
- Test every one of the ten frozen stage-2 candidates against the full 112-opponent development pool, eight seeds spanning all four cells. Do not select a winner from a partial campaign.
- Preserve the independent 152-opponent validation, 168-opponent release and 24-opponent turning-tracker pools, each with eight seeds spanning all four cells. Only the development-selected candidate advances through those gates; testing every candidate on held-out sets would turn them into tuning data. No opponent or energy cell is dropped to inflate win rate.
- Keep generic style families and per-cell/family results visible, including weak matchups. A failed held-out gate keeps V23 and is not permission to try runners-up on the same held-out set. Existing running jobs and candidate trees are unchanged by this directive.
- Live audit found the previous background processes absent; restarted the same checkpointed chain146 (PID 10728) and queued chain147 (PID 12760). The first stage-2 candidate batch resumed with 2,056/2,688 results retained and 632 games missing. No candidate settings, opponent sets or held-out policy changed.

## Real-scrim selection — 2026-11-04 (user: "create the best version for this round, do not trust the lab results")
- Selection moves to real back_to_back scrims (fixed scrim seeds = same 4 ICs, one per cell -> exact real A/B per
  team). Lab = no-regression floor only (chain147 keeps running). Files in my_agents/scrim_r4/, all validated:
  r4_v23 (control, = SUBMIT_apex_v23), r4_tim3k (= bb_tim3k), r4_horeg (= bb_horeg), r4_t3reg (new, mk_r4 --bb5:
  tim3k turn-in + regulated head-on). Outside back_to_back all four == ApexV23 (checked).
- Decide on real record over several strong teams + per-pass mechanism check of each replay, not 4 seeds vs one team.
- 11-04 23:42 REAL scrim vs CITYHUNTER (D:\20261104_2342*_back_to_back_*.acmi; same fixed scrim seeds as the 11-02
  Wild_Turkey games): we flew ApexV23 (turn-in aim -1,500, ho_pure stable) -> 1 W 3 L (c1 W kill 118 s; c0 L killed
  105 s; c2 L killed 261 s; c3 L timeout HP 9 vs 53). Pass 1 lost in ALL 4 cells, same mechanism as Wild_Turkey: at
  gun-range entry (~3,000 ft, t 14-18 s, node ho_pure) our ATA 8.0-10.6 deg vs foe 4.6-7.0, foe 500-1,000 ft above;
  we take 58-68 HP, deal 0-14. Real record V23 = 1-7, pass 1 lost 8/8. Next: same team, r4_horeg / r4_t3reg.

## 6. R4 improvement loop (user 11-05 brief: >90 % W target, then HP kept / HP margin, then faster kills; lab not
## trusted for selection). Written before any cycle-1 row exists.
Scoring order (rulebook 5 / R4 stage 1): W3/D1/L0 points -> HP difference -> kill wins; live 3-game match: wins ->
faster wins -> HP. So the brief's order (win, HP, speed) matches; speed matters only live and only between wins.
Evidence ladder, each cycle:
  1. adversarial pool tt_dev x b2b_dev4 (fast, alternating; V23 --both base in tt_dev.jsonl): the only lab pool that
     reproduces the real failure (V23 pass-1 loss 65 % cal / real 8 of 8).
  2. floor pool funnel b2b_fun x b2b_dev4 (fast, alternating; V23 base in b2b_dev.jsonl): no cell worse than V23 by
     > 1 SE, no rise in deck losses / no-contact.
  3. real scrims (user) on the fixed scrim seeds vs CITYHUNTER / Wild_Turkey / others, paired with V23's real games
     (V23 real 1-7); each replay checked pass by pass. Selection = real record + pass-1 mechanism; lab 1-2 rank only
     which candidates go to scrims (max 2 per cycle).
  Held-out sets (b2b_vlad x b2b_val8, b2b_gate x b2b_test8, tt_test x b2b_test8) stay unused until the final
  candidate: one shot, rule of section 3 + 4b. chain147 (lab-selected bb_tim3k validation) stopped 11-05 00:5x at
  1,054 val rows, before the release gate, so the gate sets remain unseen.
Cycle 1 (mk_r4 --r4c1, pass-1 levers): c1_reg (= bb_horeg), c1_reg_m3k (= bb_t3reg), c1_reg_ti0, c1_reg_tip
  (turn-in aim +1,500), c1_reg_r9k (regulated from 9 kft), c1_reg_ti0_r9k. chain148: pool 1 then pool 2.
  To scrims: the top 2 on pool 1 by paired points that pass the pool-2 floor.
- 11-05 00:41 cycle 1 pool 1 (tt_dev x b2b_dev4, 96 g each, V23 2.188): paired d pts/g c1_reg (= bb_horeg) +0.438
  [-0.062, +1.000]; c1_reg_r9k IDENTICAL to c1_reg (turn-in keeps control to ~6 kft, the 9 kft window never opens);
  c1_reg_m3k (= bb_t3reg) +0.188; c1_reg_ti0 / _ti0_r9k +0.031 (c0 +1.125, c3 -1.250); c1_reg_tip -0.312 (c3 -1.5).
  bb_tim3k (screen 1) +0.500 [+0.000, +1.125]. Combos of the turn-in and head-on fixes again below both parents.
  Funnel floor already measured on stage 2 (8 seeds) for both leaders: bb_horeg -0.023, bb_tim3k +0.033, no cell
  below -1 SE -> pool-2 phase of chain148 redundant, stopped. To real scrims: r4_tim3k, r4_horeg (scrim_r4/).
  chain149 (PID 6204): non-fast pass scan of V23 / tim3k / horeg / t3reg on tt_dev -> why the fixes do not add.
- 11-05 01:17 cycle-1 pass scan (tt_scan.jsonl, non-fast, tt_dev x b2b_dev4). Pass 1 won-lost per cell:
  V23 0-0 / 0-46 / 8-38 / 0-36 (of 48); bb_tim3k 11-11 / 19-3 / 24-0 / 3-20; bb_horeg 24-0 / 3-5 / 4-18 / 16-4;
  bb_t3reg 3-20 / 5-17 / 13-0 / 4-17 (of 24). Each fix wins different cells -> the combo fails. Cycle 2 (mk_r4
  --r4c2): c2_mix = start-cell latch (first tick: 12,000 ft / 370 KCAS split, >= 50 kt / 3,000 ft margins), c0/c3
  bb_horeg branch, c1/c2 bb_tim3k branch (structure checked byte-identical per cell, outside b2b == V23); c2_null =
  same latches, V23 package in every cell (must equal V23 game for game). chain150 PID 12916.
- 11-05 cycle 2 result (tt_dev, 96 g): latch proven (c2_null == V23 96/96; c2_mix == bb_horeg in c0/c3 and ==
  bb_tim3k in c1/c2, 24/24 each). c2_mix +0.375 pts/g [-0.062, +0.906] W82 L14, HP +58.5 vs bb_tim3k +0.500 W86
  HP +46.0, bb_horeg +0.438. Pass-1 wins per cell did not rank the game outcomes (c0: horeg wins pass 1 24-0 but
  tim3k scores more points there) -> cell picking on 24 g per cell is noise; c2_mix NOT promoted. Real per-cell
  answer comes from scrimming both parents on the fixed scrim seeds (each cell observed once per parent per team).
- 11-05 user brief (repeat): deliver the best tested agent. Development leader stays bb_tim3k (first on stage 2
  +0.033 and on tt_dev +0.500; every alternative failed a pool). Rung 3: checkpoint self-play pool
  lab/archetypes/b2b_self.txt (V20, V23, horeg, hobl, t3reg, t3ban, c2_mix, tilead) x b2b_dev8 --both, V23 vs tim3k
  (chain151, dev only). Then chain147 resumed (queued on the lab mutex): b2b_advance.py held-out gauntlet on bb_tim3k
  (validation b2b_vlad x b2b_val8, release b2b_gate x b2b_test8, tt_test x b2b_test8, objectives, regressions;
  export apex_v24_release only if all pass, else V23 stays; no runner-up on the same held-out sets).
- 11-05 user brief: keep evolving opponents; find missed firing (nose oscillation / alignment loss). New tool
  lab/r2_tools/gunwin.py (ACMI: firing s by tier, NEAR-miss s = in range with ATA <= 5 deg outside the open cone,
  per-window ATA reversals / roll flips; expected damage matches the HP lost). 8 REAL games: our fire 0-4 s, NEAR-miss
  0.7-4.3 s per game (often > fire time); ATA reversals ~0 -> not oscillation but a steady lag. Pass-1 tick trace
  (CITYHUNTER c2): ATA 3.0 deg at 4.5 kft, then ho_pure stable rolls wings level with the error 77-85 deg off the
  lift vector, Gtarget 0.8-0.9 -> ATA 10.3 at 3 kft; gun_track then rolls ~100 deg in 1.1 s at ATA 11-12.5 (just
  outside the 10-deg cone): 0 dealt. Foe holds RollOff ~20 deg, 2 g, ATA 4.5-5.0. Passes 2-3: approach_lead5 (lead
  0.5 s) holds ATA 11-15 deg; damage is scored on ATA to the CURRENT position.
- Cycle 3 (mk_r4 --r4c3, on bb_tim3k): c3_pre5 / c3_pre4 (stable head-on ends at 5 / 4 kft, regulated pure pre_track
  to 3 kft), c3_apure (approach_lead5 pure), c3_pre5_apure. Adversary evolution: tt_evo1 (mk_ttfam seed 20261224,
  48) -> pick_hard.py keeps the 16 worst for bb_tim3k on b2b_dev4 -> tt_hard1, scored on b2b_dev8 (disjoint seeds).
  chain152 (PID 3448): tt_hard1 non-fast, tt_dev non-fast, funnel fast floor. chain147 gauntlet UN-QUEUED again:
  held-out sets wait until the loop converges (one shot for the final candidate only).
- 11-05 checkpoint self-play (b2b_self x b2b_dev8 --both, 128 g each): V23 1.180 pts/g W48 D7 L73; bb_tim3k 2.273
  W97 L31 (76 %), paired +1.094 [+0.492, +1.664], every cell > 0 (c0 +1.41, c1 +1.78, c2 +0.59, c3 +0.59); tim3k
  beats V23 12/16 head to head. Weakest: c2 W19/32, c3 W22/32, vs the COMBO pair (t3reg / t3ban) 20/32.
- 11-05 cycle 3 result. tt_hard1 (16 hardest of tt_evo1 for tim3k on dev4) x dev8: selection holds only partly
  (V23 2.262 W193/256, tim3k 2.180 W93/128, paired -0.117 [-0.680, +0.492]; tim3k c1 -0.84, c3 -0.56; tim3k deaths
  22 in pass 1). c3_pre4 +0.000, pre5 -0.094, apure -0.164 vs V23 (pre5 == pre5_apure: pre_track pre-empts the
  approach). tt_dev x dev4 non-fast: tim3k 2.688 W86/96, apure 2.625, pre4 2.469, pre5 2.281 (pass-1 deaths 16 vs
  2). Cycle 3 REJECTED: a regulated nose-on before the window costs pass 1 on balance. Funnel c3 stage skipped.
- Cycle-3 finding (traces, scratch frames.py on tim3k vs tt_26/10/04 s3437062131 c3, 11 of tim3k's 35 tt_hard1
  losses on that one start): the -3,000 ft turn-in aim is an ANGLE that grows as range shrinks; at 7-9 kft (slow,
  tight turn) it is 20-25 deg -> ATA plateaus ~28 deg for 3 s with Gtarget 1.7 while the foe pulls straight to
  ATA 0; then ho_pure stable rolls wings level (roll -60 -> 0) with RollOff -80, window entry ATA 7-9 vs the foe's
  0-1 -> pass-1 kill on us (foe exp dmg 100). Fix screens on the same start: ti_rng 9 kft (low aim ends at 9 kft)
  -> nose 3.6 deg at 5.4 kft, then stable mode rolls level again (RollOff -98, Gtarget -1) -> ATA 24 at 2.6 kft;
  NO turn-in + regulated head-on (c4_r9k_reg*, no b2b turn-in: generator slip) -> ATA 0.8 at 5.4 kft then overshoot (6.5 g held past the target, RollOff -176,
  ATA 26 at 3.7 kft); halving the gain (g_full_ata_deg 40) changes nothing in that pull (the G there is not the
  ATA-proportional term). Single-start traces only -> batch decides.
- Cycle 4 (mk_r4 --r4c4, on bb_tim3k): c4_nf35 (low turn-in only while ATA > 35), c4_r8k / c4_r9k (low turn-in until
  8 / 9 kft), c4_r9k_pre4, c4_r9k_reg (no stable head-on), c4_r9k_reg40, c4_r9k_reg40_pre5. New fresh pool tt_evo2
  (mk_ttfam seed 20261225, 32). chain153 (PID 9528): tt_hard1 x dev8, tt_evo2 x dev8 (+ V23 / tim3k), b2b_self x
  dev8 --both fast.
- 11-05 cycle 4 tt_hard1 x dev8 (128 g each, vs V23 2.262): r9k_reg40_pre5 2.297 (+0.000), r9k_pre4 2.273 (-0.023),
  r9k_reg 2.227, tim3k 2.180, reg40 2.156, r8k 2.133, nf35 1.969 (-0.328), r9k 1.805 (-0.492). GENERATOR SLIP: in
  the three *_reg* candidates lo_hs(...)[0] is the one_circle_slow edit, so they fly NO b2b turn-in (pure aim 0 from
  the start) + regulated head-on. That family wins c0 32/32 (all three, +1.125; pass-1 kills 42-48 vs tim3k 25) but
  loses the slow cells (r9k_reg c3 -1.31, c1 -0.75). Replicates tt_dev pass scan (bb_horeg c0 pass 1 24-0).
  nf35 / r9k dropped. Cycle 5 c5_c0reg (mk_r4 --r4c5): start-cell latch, c0 = c4_r9k_reg package, c1-c3 = tim3k;
  judged on the fresh tt_evo2 pool. chain154 (PID 12412) replaces chain153: tt_evo2 x dev8 (V23, tim3k, c5_c0reg,
  r9k_reg, r9k_reg40_pre5, r9k_pre4, r8k, reg40), then b2b_self --both fast.
- 11-05 cycle 5 tt_evo2 x dev8 (fresh, 256 g each, vs V23 2.332 W199): c5_c0reg 2.613 W223 (87 %), paired +0.281
  [-0.082, +0.645]; tim3k 2.520 (+0.188); r9k_reg40 2.359, r9k_reg40_pre5 2.289, r9k_pre4 2.203, r9k_reg 2.145,
  r8k 2.133. c5 identity check 256/256 rows (c0 == c4_r9k_reg, c1-c3 == tim3k). c5 by cell: c0 W62/64 2.91, c1 W47
  2.20, c2 W63 2.95, c3 W51 2.39 -> the slow cells hold the remaining losses. Pass 1 there is a near-pure head-on
  (HCA ~170): tim3k trades ~55 / 55 HP (window ATA 7 vs foe 1.5); V23 takes ~50 and deals ~2, then out-turns.
- Cycle-6 finding (traces c4_r9k_reg vs tt_26 s3437062131 c3): at 5.9 kft Gtarget jumps 2.3 -> 6.5 in ANY node
  (press_always too; mode control_zone, g_burst 0, lead 0.3/0.6, g_full 40 fly identically) -> ATA 0.8 at 5.4 kft,
  RollOff flips to +-178 and the 6.5 g pull continues through the target. Source: doctrine slant band (slant_ft_lo /
  hi, default 4,000-6,000). lo = hi = 4,000: no jump, ATA 9 -> 6.3 at 3 kft (tier 0.75); band 4,000-4,500: pull at
  4.3 kft, ATA 0.4 at 3.7 kft, then 0.6-1.2 deg held through the window (foe 100 -> 1.2 HP in pass 1, W 36 s);
  4,000-5,000: overshoot again (flip at 4.3 kft). Cycle 6 (mk_r4 --r4c6): c6_s45 / c6_s4 (c5_c0reg + band
  4.0-4.5 / none), c6_r45 / c6_r4 (no turn-in + regulated head-on in all cells + same). Doctrine is GLOBAL (all
  phases) -> full games. chain155 (PID 1748): tt_evo2 then tt_hard1 x dev8 non-fast.
- 11-05 PAUSED (user "stop and save progress"). chain154/155/156 killed (process trees, no league.py left).
  State: tt_evo2 cycle-5 rows complete (2048); b2b_self cycle-5 self-play 500/768 rows written (league.py resumes,
  finished rows skipped); cycle 6 (chain155) and tt_evo3 (chain156) NOT started. Generated, validated by load_policy:
  my_agents/_sweep/r4/c6_s45, c6_s4, c6_r45, c6_r4; lab/archetypes/tt_evo3 (+ .txt, MANIFEST; mk_ttfam --slant,
  old pools reproduce byte-exact). RESUME: relaunch chain154.ps1 (evo2 stage is a no-op, finishes self-play),
  then chain155.ps1, then chain156.ps1 (each via lab/r2_tools/detach.ps1 from PowerShell; lab mutex serializes).
  Then: r3score tt_evo2 / tt_hard1 / tt_evo3 for c6_* vs V23 and c5_c0reg; pick on evo2 + hard1, confirm on evo3.
- 11-05 REAL scrim r4_c5 (= c5_c0reg; identified by bf_turnin in c1-c3, none in c0) vs CITYHUNTER, 4 games (engine
  67541ccf): 3-1 (V23 was 1-3 vs them 11-04). c0 s462813244 W 184 s HP 44-0; c1 s3687611581 W 31 s 32-0; c2
  s1852206098 W 39.5 s (foe hard deck) 32-32; c3 s24742827 L 179 s 0-24. Pass-1 window ATA worse than the foe in all
  4 (us/foe mean: c0 none/8.4, c1 10.0/5.5, c2 6.7/3.1, c3 7.2/5.1). Traces (gunwin + frames):
  c0 = the cycle-6 slant-band pull-through in a REAL game: ho_pure at 6.1 kft, Gtarget 2.2 -> 6.8 at 5.5 kft, ATA 2.9
  at 4.8 kft, RollOff flips 179, ATA 16 at 3.5 kft / 23 at 2.8 kft -> 0 s fire in pass 1, 55 HP taken for nothing
  (foe held 6.5-8.5 deg); won later by turning (184 s, slow). c3 = turn-in offset flaw (a): bf_turnin ATA plateau
  ~34 deg at 6-6.4 kft, then 8 g pull to ATA 3 at 4 kft, RollOff -80, window 7-8 deg = foe tier -> 24-24 after pass
  1; then 160 s low slow defensive fight (recover_hard_deck x5, our ATA ~90 vs foe ~50), foe's 0.9 s at < 20 deg at
  177 s kills. Both flaws are what c6_r45 (no turn-in + slant band 4.0-4.5 kft) targets -> real support for the
  cycle-6 batch and for r4_c6r45 in the next scrim. Replays: our study only (rulebook 11.3).

## 11-05 11:52 RESUMED (user "resume the lab runs now")
chain157 (detached, PID 15724) = chain155 (c6 x tt_evo2 + tt_hard1) -> chain156 (tt_evo3 confirm) -> chain154
(self-play remainder). ~0.3 games/s -> ~4 h total. Next: r3score c6_* vs V23 / c5_c0reg on evo2 + hard1, confirm
on evo3. Next new chain number: 158.

## 11-05 12:00 PAUSED again by user (chain157 tree killed)
- tt_evo2 holds 47 of 1,024 new c6_* rows; league.py resumes finished rows, so relaunching chain157 continues.
- Pass analysis of tt_evo2 scan (leader c5_c0reg, 256 games): c0 pass 1 = 38/64 NEAR (ATA min 10-15 deg, just
  outside 10 deg cone) dealing 0 dmg -> slant pull-through again, the c6 target. Later passes: NEAR (min ATA within
  5 deg outside the open cone, 0 dmg) c0 29 / c1 34 / c2 25 / c3 20 passes -> second tracking flaw, nodes unknown.
  V23 for contrast: c1/c3 pass 1 NEAR 37/47.
- 5 leader-loss replays with ACMI generated (scratchpad r4nm: tt_04/08/09/11/25 x seeds), not yet run through
  `gunwin.py --windows` / frames.py. Next on resume: classify the P2+ near-misses by node, then relaunch chain157.

## 11-05 REAL scrims vs the_chase (4 games, same 4 seeds as CITYHUNTER; our build = r4_c5 by node set) -> 1-3
- c0 s462813244 L 32.3 s (foe 0.9 HP left): slant pull-through again - ATA 0.7 at 4.4 kft, RollOff flips to -166,
  window ATA 7-8 vs foe 3.5-5 -> pass 1 even 40/41; pass 2 foe ATA 0.8 (tier 1.0) vs our 6.4 (0.75) -> lost by 1 HP.
- c1 s3687611581 L 59.5 s: turn-in alignment late - bf_turnin then ho_pure dphi 101, ATA 24 at 5.9 kft, 7 at
  3.0 kft; foe 1-2 deg from 5 kft -> foe hits first, we 1.5 s fire vs foe 2.4 s.
- c2 s1852206098 W 25.1 s (39 HP).
- c3 s24742827 L 66.2 s: WON pass 1 (us 100 / foe 19), then low turning fight at 900-1,300 m (cell start ~2,000 m),
  recover_hard_deck / one_circle_slow / press_always; foe got 2 shots (37 s, 51 s) and a third at 66 s.
  Same shape as the CITYHUNTER c3 loss -> 2 of 2 real c3 losses = deck-bound turning fight, across 2 opponents.
- Real r4_c5 total 4-4 (CITYHUNTER 3-1, the_chase 1-3). c0 + c1 losses = cycle-6 targets (c6_r45 no turn-in +
  slant band). c3 = NEW cycle-7 target.
- Lab gap: tt_evo2 c5_c0reg c3 losses spend 0.47 of time in ALTRECOVER (wins 0.30) but only 1 c3 loss after a
  won pass 1 -> lab pool does not punish the deck fight the way real foes do. Cycle 7: generic deck-pressure
  archetype (stays above, turns while we recover) + candidate: no descending turn after pass 1 in low cells
  (energy first, hold altitude, use extend when ahead). Generic, no fitting to these replays (D2 / 11.3).

## 11-05 RESUMED chain157 (PID 7060, user "Resume chain157"); next new chain number 158.

## 11-05 cycle 7 prepared + queued (chain158, PID 12220, waits for chain157)
- Later-pass alignment flaw found (replay c5_c0reg vs tt_evo2 tt_11 s422035165, cell 1): gun_track at 2.5 -> 1.1 kft
  holds ATA 14-17 deg (cone 10) with RollOff 3-6 deg (lift vector right) but Gtarget only 3.2-4.4 g; L2 gmode =
  energy_backoff (KCAS < fighting_kts_lo 325 overrides every G state incl. the gun-track floor). No nose oscillation
  in our windows (ATA reversals 0/s in all 5 replays) - the miss is G starvation, not oscillation. Slow cells c1/c3
  start below 325 KCAS, so backoff also shapes the opening (L2 energy_backoff at 1.3 s in real c1/c3 scrims).
- Probe same seed: energy_backoff_floor 0.3 = default 0.5 (identical game); 0.8 -> loss becomes W 51 HP. 1 game.
- Candidates (mk_r4.py --r4c7): c7_f8 / c7_f65 (c5_c0reg + floor 0.8 / 0.65), c7_s45f8 (c6_s45 + 0.8), c7_r45f8
  (c6_r45 + 0.8). Only the doctrine block differs from the bases (diffed).
- Opponents generation 4: mk_ttfam.py --floor (energy_backoff_floor 0.65-0.8 stratum, drawn last; tt_evo3
  regenerates byte-identical). tt_evo4 = seed 20261227, n 32, --slant --floor (17 HIGH-floor members).
- Fresh seeds lab/seeds/b2b_dev8b.txt (Random 20261106, 2 per cell, disjoint from dev4/dev8/val8/test8) - dev8 has
  been selected on for 6 cycles.
- chain158: tt_evo4 x dev8b (V23 --both, c5_c0reg, c6_s45, c6_r45, c7_*), then c7_* on tt_evo2 + tt_hard1 x dev8.
  Markers r4c7_evo4.done, r4c7_hard.done. ~3.5 h after chain157 (~3 h left) -> ~21:00.
- Decision rule: pick on tt_evo4 (fresh pool + seeds) and agree on evo2/hard1; c3 deck-fight losses checked per
  cell (floor is global: energy cost in the deck fight is the risk). Then real scrim. Next chain number 159.

## 11-05 18:30-19:00 cycle-6 scores + cycle 7b
- Cycle 6 vs V23 (paired pts/game):
  tt_evo2 (256 g): c5_c0reg 87.1 % W +0.28 | c6_s45 89.5 % +0.35 | c6_s4 86.7 % +0.27 | c6_r45 88.7 % +0.33 [+0.01]
  | c6_r4 89.8 % +0.36 [+0.02, +0.70]. tt_hard1 (128 g): c6_s45 82.8 % +0.19 | c6_s4 81.3 % | c6_r45 88.3 % +0.35 |
  c6_r4 89.1 % +0.38 [-0.02]. No-turn-in (r) variants lead on both pools (pass-1 kills up, HP margin +35 vs +52).
  tt_evo3 confirm running (chain157). c5_c0reg not run on tt_hard1.
- c6_r4 losses: tt_evo2 c1 14/64, 13 the same: pass-1 window ATA 8-10 vs foe 0-3 (deal ~50 / take ~65), pass-2 even
  trade -> we die first. c3 s3437062131: even 74/74 pass 1 then hard-deck crash (deck fight again). c2: long 0-dmg
  deck-bound fights (ALTRECOVER 0.6-0.8), 3 timeouts.
- Trace c6_r4 vs tt_04 s422035165 (c1): level_descend (aim -2,000, energy_backoff 2 g) to 6 kft, nose drifts 10 ->
  18 deg; ho_pure regulated closes to 9 deg at 4.4 kft, then PLATEAUS 9.0 deg to 1 kft (regulate / track_lock 2.8 g
  only matches LOS rate). Foe head-on from 8.25 kft, 3 deg at 4 kft. Floor 0.8 = identical game.
- Probes: ho_pure from 9 kft = identical (level_descend wins the selector first). No level_descend (inside the b2b
  cell branches) flips this loss (W 34 HP, ATA 6.8) and 9 of 10 c6_r4 loss games. Loss-only sample -> batch decides.
- Cycle 7b candidates (mk_r4.py --r4c7b): c7_r4nl, c7_r45nl, c7_r4nlf8 (+ floor 0.8). c7_r4h9 / c7_r4h9nl dropped
  (h9 no effect). c7_r4f8 added to the floor set. chain158 relaunched (PID 16496): tt_evo4 x b2b_dev8b with V23 --both,
  c5_c0reg, c6_s45, c6_r45, c6_r4 + 8 c7_*; then c7_* on tt_evo2 + tt_hard1 x dev8. ~8 h after chain157 -> ~06:00.

## 11-05 19:30 cycle 7c: deck crash + c2 timeouts (c6_r4 losses)
- Correction to 7b probe: c7_r4nl vs tt_07 s3437062131 (c3) is L hard_deck (ACMI end HP misled) -> no level_descend
  flipped 8 of 10 loss games, not 9 (c3 tt_07 deck crash, tt_24 still lost).
- c3 deck crash trace (c6_r4 vs tt_08 s3437062131): even pass 1 (27 / 26), press_always at 2,950 ft pulls 6.4 g with
  roll -151 (lift vector down), pitch -9 -> -23; deck_guard (floor 2,500, lookahead 2.5 s) fires at 2,870 ft with
  pitch -35 / roll -140, pulls while rolling: pitch -59, ~440 ft/s sink, crash. Same in c7_r4nl on tt_07/08/26.
- Probe deck_guard lookahead (inside the b2b cell branches, league tags, c3 s3437062131 x tt_07/08/24/26):
  c7_r4nl 0 W (3 hard_deck + 1 health) | lookahead 4 s: 2 W, 0 crashes, 2 L later | 5 s: 1 W, 0 crashes, 3 L later.
- c2 timeouts (c6_r4 vs tt_30 s2926707226): pass 1 lost (ATA 10 vs 6), then 280 s flat low slow fight
  (2,700-4,300 ft, 250-290 KCAS, press_always 80 % of time, ATA 50-100 both) -> HP decides. Root = pass-1 alignment
  again; no separate fix yet (energy: both far below corner speed 330).
- Candidates: mk_r4.py --r4c7c -> c7_r4nl_dl4 / _dl5 (only lookahead differs, diffed). chain158 trimmed + relaunched
  (PID 14024): c7_r4nl, c7_r4nl_dl4, c7_r4nl_dl5, c7_r45nl, c7_r4nlf8, c7_r4f8, c7_f8 (dropped c7_f65, c7_s45f8,
  c7_r45f8 for time). Next chain number 159.

## 11-05 20:00 cycle 8 probe: lead pursuit vs the regulated plateau (mk_r4.py --r4c8)
- Probe tt_cal first 8 x b2b_dev8 (64 g each; tt_cal = calibration pool, easy: base 60/64):
  c7_r4nl W60 HP +56.8 p1 ATA median 6.1, p1 net dmg +23.0 | c8_hl5 (head-on lead 0.5) W59 +52.2, 5.0, +20.5 |
  c8_hl10 (lead 1.0) W60 +50.5, 4.2, +16.2 | c8_hgl5 (head-on + gun_track lead 0.5) W62 +55.1, 5.1, +19.8, d +0.094.
- Lead lowers the pass-1 minimum ATA (6.1 -> 4.2 deg) but NOT the net pass-1 damage (it falls) -> min ATA is not the
  bottleneck alone (window time / foe's own alignment). Differences 1-2 games of 64 = noise. Not queued; revisit
  c8_hgl5 on a hard pool if the cycle-7 leader still loses c1 pass 1.

## 11-05 21:25 cycle 6 CONFIRMED on tt_evo3 (gen 3, 16 tight-slant members, never selected on): c6_r4 = lab leader
- tt_evo3 x dev8 (256 g), paired vs V23: c5_c0reg 88.3 % W +0.19 [-0.13] | c6_s45 90.6 % +0.26 [+0.00] |
  c6_s4 92.6 % +0.32 [+0.07, +0.60] | c6_r45 87.1 % +0.16 (c3 41/64 - slant 4,500 band collapses in c3 vs tight-slant
  foes) | c6_r4 93.4 % W +0.34 [+0.07, +0.62], HP +57.5, cells 63/59/60/57, worst group +2.5 %.
- c6_r4 over 3 pools: tt_evo2 89.8 % (+0.36), tt_hard1 89.1 % (+0.38), tt_evo3 93.4 % (+0.34) -> consistent, CI > 0
  on 2 of 3. Leader = c6_r4 (no turn-in, regulated head-on all cells, slant band 4,000-4,000 = no band pull).
- Scrim copy: my_agents/scrim_r4/r4_c6r4.yaml (agent R4_c6_r4, validated, tree identical to _sweep/r4/c6_r4).
- Cycle 7 (chain158) builds on c6_r4: c7_r4nl* / c7_r4f8. Starts when chain157 exits.

## 11-05 21:19 REAL scrims vs Wild_Turkey (same 4 seeds; our build = r4_c5 by node set: bf_turnin c1-c3,
## ho_pure mode=stable) -> 1-3. Real r4_c5 total 5-7 (CITYHUNTER 3-1, the_chase 1-3, Wild_Turkey 1-3).
- c0 s462813244 L 42 s: pass 1 even-ish (ATA 2.5 vs 5.0, us 22 / foe 36 HP left... foe ahead), pass 2 lost.
- c1 s3687611581 W 32 s (4 HP left): pass 2 ATA 3.5 vs foe 9.7.
- c2 s1852206098 L 63 s: pass 1 foe ATA 0.0 (tier 1.0) vs our 5.2 -> lost on damage.
- c3 s24742827 L 33 s: pass 1 even (7.6 vs 6.3), pass 2 14.5 vs 6.5.
- PASS-2 pattern (c0 + c3 traces): after pass 1 we are nose-high (pitch +37..+60) and slow (230-245 KCAS vs foe
  300-335); press_always / level_descend / one_circle_slow pull only Nz 2.0-3.7 (below 325 KCAS = energy_backoff)
  -> a slow 15 s vertical loop over the top (pitch +49 -> -72) while the foe turns flatter and faster and arrives
  at pass 2 with ATA 0.6-8.7 vs our 18-23. Same G-starvation mechanism as the lab later-pass misses -> real
  support for the cycle-7 energy_backoff_floor candidates (c7_r4f8, c7_r4nlf8). Generic; nothing fitted (D2 / 11.3).
- r4_c6r4 (cycle-6 leader) has NOT been scrimmed yet.

## 11-05 23:25 tt_evo4 partial: the gen-4 pool is EASY
- V23 --both on tt_evo4 x dev8b: 474/512 W (92.6 %); c5_c0reg 237/256 (92.6 %), paired vs V23 -0.012 [-0.21, +0.19].
  The high-floor stratum did not make the turning trackers harder (only TT_PURE_NONE_LEVEL_DEFAULT_HIGH: c5 5/8).
  -> tt_evo4 discriminates little; weight tt_evo2 / tt_hard1 / tt_evo3 more. Next evolution step: pick_hard on
  tt_evo4 (+ evo3) vs the cycle-7 leader -> tt_hard2, not a fresh random generation.

## 11-06 00:10 cycle 7d: low yo-yo for the pass-2 turn (mk_r4.py --r4c7d)
- User pasted generic BFM notes (lead turn, one/two-circle, corner speed, yo-yos). Mapped to our evidence: lead
  turn = bf_turnin (cycles 1-6: no-turn-in c6_r4 better in lab, real r4_c5 with turn-in late in c1); corner speed /
  over-G = our energy_backoff G starvation finding; low yo-yo = the missing answer to the real Wild_Turkey pass-2
  pattern (slow nose-high loop at 2-3.7 g while the faster foe turns flat).
- low_yoyo(): before the default press_always, IF below_fighting_speed AND foe_faster >= 25 kt AND nose_far 60
  AND NOT low_altitude(5,000 ft, lookahead 4 s) -> pure, aim -2,500 ft (g_burst 1). Candidates on c7_r4nl:
  c7_yo25, c7_yo40 (aim -4,000), c7_yo25f8 (+ floor 0.8). Probe: tt_dev first 12 x b2b_dev4 (48 g each) vs c7_r4nl.

## 11-06 00:30 BFM briefings (user-supplied, 4 DCS BFM videos summarised) -> doctrine mapping + cycle 7e
- Already matched: one-circle = min radius, full G (one_circle_slow: one_circle, 6 kft, >= 230 KCAS, pure g_burst 1);
  close-range DBFM (def_break_lag, reverse_in, ext_escape); stall_guard (< 190 KCAS lag, g_burst 0).
- Lead turn at the merge: R4 = guns only, 10 deg cone for 60 s -> the head-on gun pass decides most games; the
  lab says no turn-in (c6_r4) beats our lead-turn versions. Not pursued further.
- Energy atom / unload to accelerate / low yo-yo when slow -> cycle 7d (c7_yo*) probing.
- GAP: no two-circle branch - press_always pulls pure full G in a nose-to-tail rate fight (doctrine: premature
  pure / lead pursuit -> range and aspect yo-yo, no shot; fly best sustained turn). two_circle_rate(): two_circle
  AND merged 6 kft AND NOT in_gun_envelope -> g_burst 0 (sustained), pure (c7_2cp) or lag (c7_2cl). Probe on the
  same panel (tt_dev 12 x dev4) after the yo-yo probe. TCX (2-3 s unload at 45-60 AA) not expressible cleanly.

## 11-06 00:45 yo-yo probe on easy panel = no signal; evolved pool tt_hard2
- tt_dev 12 x dev4 (48 g): c7_r4nl 45 W HP +59.6 | c7_yo25 44 (-1 flip) | c7_yo40 45 | c7_yo25f8 45 HP +62.2.
  Panel too easy (94 % W) -> no information. Two-circle probe on it cancelled.
- Evolution step: tt_hard2 = pick_hard 16 of tt_evo3 for c6_r4 (lab/archetypes/tt_hard2.txt; hardest mean 2.44
  pts/g). Probe panel: tt_hard2 x lab/_chk/dev4b.txt (1 dev8b seed per cell; fresh for these opponents):
  c7_r4nl, c6_r4, c7_yo25, c7_yo25f8, c7_2cp, c7_2cl (64 g each).

### 11-06 tt_hard2 x dev4b probe (64 games each, cycle 7d/7e)
c7_r4nl 61/64 HP +68.9 (c1 15 c2 14) | c6_r4 60 +56.9 | c7_yo25 61 +75.2 (c1 16 c2 16 c3 13: 2 hard_deck at 35 s, red) |
c7_yo25f8 60 +75.0 | c7_2cp 31 (-31 flips) | c7_2cl 46 (-17). Two-circle sustained turn (g_burst 0) DEAD: the foe
out-rates a sustained turn, full-G press is right here. Yo-yo helps c1/c2 but needs deck safety -> cycle 7f
(c7_yo25dl4, c7_yo25fl7) probe same panel.

### 11-06 cycle 7f + tt_evo4 cycle-7 scores
7f (tt_hard2 x dev4b): c7_yo25dl4 57/64 (c2 12: slow late losses), c7_yo25fl7 60/64 (c3 12: 4 hard_deck 34-36 s).
Trace fl7 vs tt_04 c3 red: yo-yo branch never fires; crash = press_always pulling lift-vector-down at 3,040 ft
(roll -168, pitch -35) chasing a foe on the deck at 1,600 ft, deck_guard fires at 2,730 ft pitch -61 -> too late.
Divergence starts in pass 1 (fl7 0 dmg taken vs base 54) - chaotic, not a yo-yo effect. Yo-yo shelved.
tt_evo4 (256, vs c6_r4 base): c7_r4nl 253 W +78.7 d +0.223 flips +21/-2 | c7_r4nlf8 256/256 HP +80.5 d +0.258 +22/-0 |
c7_r45nl 251 | dl4 245, dl5 242 (c3 worse: deck lookahead hurts) | c7_r4f8 239, c7_f8 242, c6_r4 234, V23 237.
=> no level_descend is the cycle-7 lever; floor 0.8 on top adds. dl4/dl5 dead. Probe r4nlf8/r45nl on tt_hard2.
tt_hard2 x dev4b: c7_r4nlf8 63/64 HP +73.3 d +0.094 (+2/-0; 1 L c1 tt_05 red, also lost by base) | c7_r45nl 64/64 +64.3.
Scrim file my_agents/scrim_r4/r4_c7nlf8.yaml (= _sweep/r4/c7_r4nlf8, validated). Waiting evo2/hard1 stage (r4c7_hard.done).

### 11-06 chain158 final + cycle 9 (deck_press)
tt_evo2 (256): c7_r4nlf8 242 HP +55.3 d +0.141 (+19/-7) = c7_r4nl 242; dl4 243; c6_r4 230; V23 199.
tt_hard1 (128): c7_r4nlf8 123 HP +57.2 d +0.203 [+0.000,+0.445] (+12/-3); dl4 123; r4nl 121; c6_r4 114; V23 95.
=> c7_r4nlf8 leads or ties on all four pools (evo2 94.5 %, hard1 96.1 %, evo4 100 %, hard2 98.4 %). dl4 mixed (evo4 c3 -5).
Remaining loss = deck crash after a WON pass 1: evo2 14 L -> 13 hard_deck 36-38 s (10 at c2 s2926707226 red).
Trace vs tt_01: foe flies its deck guard at 1,700 ft; press_always at 3,450 ft / 310 KCAS pulls pure down at it,
roll -137..-165, pitch -50 in 2 s; deck_guard fires at 2,890 ft pitch -72 inverted -> through 1,000 ft.
Cycle 9: deck_press (low_altitude 4,000/4 s or 5,000/5 s -> press aim +1,500 ft above foe) before press_always.
c9_dp4 / c9_dp5 both flip the tt_01 game (W health_zero). chain159 (PID 16396): both on evo2, hard1, evo4, hard2.
cycle 9 tt_evo2: c9_dp4 245/256 HP +57.8 d +0.039 (+13/-10, c2 58 c3 59) | c9_dp5 234 (c3 48: -21). deck_press turns the
crash into a 2nd head-on pass at 36 s that we LOSE: trace dp4 vs tt_22 c3 blue - ho_pure / gun_track ATA 8.5 -> 11.8 deg
4.2 -> 1.2 kft at 2.9-4.5 g (339 KCAS, no backoff), foe 7.7 deg, 26 -> 0 HP. = regulated plateau (cycle 8) again.
dp5 dead. Cycle 10 probes (alignment lag): c10_gl5 (gun lead 0.5), c10_hgl5 (head-on + gun lead 0.5), c10_gm15
(g_min 1.5), c10_dpgl5 (dp4 + gun lead) on tt_evo2 x c2/c3 seeds (lab/_chk/e2low.*, 128 each, + c7_r4nlf8 base).

### 11-06 cycle 9/10 final + cycle 11 (mixed-pool evolution)
Cycle 9 other pools: c9_dp4 hard1 122 (-1), evo4 246 (-10, 0 flips +), hard2 54/64 (-9); c9_dp5 hard1 109, evo4 247,
hard2 59. deck_press DEAD (tt_evo2 gain was one seed). Cycle 10 (tt_evo2 x c2/c3 seeds, 128): c7_r4nlf8 114,
c10_gl5 113, c10_hgl5 113, c10_gm15 114 (identical: g_min no effect), c10_dpgl5 120 (dp4-based -> dead with dp4).
Gun lead 0.5 s does not move the later-pass plateau. => c7_r4nlf8 stays leader (evo2 94.5, hard1 96.1, evo4 100,
hard2 98.4 % W). tt family saturating for it -> cycle 11: mixed pool lab/archetypes/mix5.txt (106) = tt_evo5
(mk_ttfam seed 20261228 n 48 --slant --floor) + b2b_evo1 (mk_b2bfam seed 20261229 n 48) + b2b_self + c6_r4 +
c7_r4nlf8 (mirror). Fresh seeds lab/seeds/b2b_dev8c.txt (Random 20261107; pick = dev4c_pick, eval = dev4c_eval).
chain160 (PID 6892): leader x mix5 x dev4c_pick --both (848 g) -> pick_hard k 24 -> hard3 on dev4c_eval.
Held-out gauntlet NOT run: waits for real scrims of r4_c7nlf8 (selection rule: real scrims, lab = floor).
- 11-06 user: "Run held-out now" on c7_r4nlf8, then "stop and save". chain160 STOPPED (PID 6892 tree killed) at
  529/848 mix5_pick rows (league resumes: relaunch chain160.ps1). Held-out gauntlet NOT started, no held-out game
  played. Prep notes: b2b_advance.py is hard-wired to the bb_* stage-2 ranking + V23-identical fallback, butterfly /
  neutral / battery identity checks -> c7_r4nlf8 fails those by design (doctrine floor 0.8 + slant change every
  scenario). Plan: small driver reusing b2b_objectives.evaluate/verdict on b2b_vlad x b2b_val8, b2b_gate x b2b_test8,
  tt_test x b2b_test8 --both (fast, V23 base; b2b_val.jsonl already has 1,054 V23 rows), fail-closed in that order,
  staged as a NEW file (not apex_v24_release.yaml = bb_tim3k), R4 = back_to_back only so other-scenario checks
  reported, not gated.
- 11-06 REAL scrims vs Dream_of_boramae (D:\20261106_000059_*, 4 games, played 00:00 = before r4_c7nlf8 existed;
  level_descend fires 37-207 ticks per game -> agent = r4_c6r4): 4-0, all health_zero kills, our HP 63 / 83 / 75 / 82,
  win 55 / 73 / 86 / 73 s (c0 / c2 / c3 / c1). gunwin: our fire 2.6-3.1 s/game, NEAR-miss 2.9-6.2 s/game, ATA reversals
  0/s, roll flips 0/s -> no oscillation; repeated head-on passes every ~13 s with our window ATA min 6-15 deg, mean
  9-15 deg = the regulated plateau just outside the 10 deg cone (first 60 s). Foe fire 0.4-1.0 s. Kills need 3-6
  passes; faster eliminations = close the plateau. Real c6_r4 total: 4-0 (this team only). r4_c7nlf8 unscrimmed.
- 11-06 REAL scrims vs the_chase (D:\20261106_084401_*, same 4 seeds as Dream_of_boramae): agent = r4_c6r4 again
  (level_descend fires 51-166 ticks/game; local check: r4_c7nlf8 fires it 0 ticks on these seeds, r4_c6r4 402).
  1-3: c2 W 30 s (HP 94, pass 1 ATA 2.9 vs 13.0), c0 L 30 s, c1 L 31 s, c3 L 74 s. Losses: pass 1 foe 2.3-3.6 deg vs
  our 4.9-6.6 (foe ~60 HP dealt), pass 2 at 29-31 s foe 2.0-5.7 deg vs our 11-14 deg -> kill. c0 trace: press_always
  had ATA 4.3 deg at 8 kft range, then level_descend (aim -2000, roll -123..-156, Nz 2.2) drifts the nose to 11.1 deg
  at 5.8 kft; ho_pure regulates back to only 4.9 deg at 2.7 kft while the foe sits 0.8-2.3 deg. = the c1 lab mechanism
  c7 removes. Pass 2: we dive (pitch -30..-44, 375-420 KCAS) and press at 7.6-8 g, foe stays higher at 330-360 KCAS
  and arrives 6 deg vs our 24 deg. Real c6_r4 total 5-3. r4_c7nlf8 still unscrimmed - same seeds vs the_chase is the
  direct test.

### 11-06 held-out gauntlet (chain161) - started, stopped by user

- Driver `lab/r2_tools/r4_heldout.py`: one frozen candidate (scrim bytes `my_agents/scrim_r4/r4_c7nlf8.yaml`)
  vs ApexV23, `--fast`, fail-closed in order: val (b2b_vlad x b2b_val8, 1,216 g/agent), gate (b2b_gate x
  b2b_test8, 1,344, + kills / no-contact release checks), tt_gate (tt_test x b2b_test8 --both, 384).
  Verdict = `b2b_objectives.verdict(heldout=True)`. Output `lab/results/r4h_<stage>.jsonl`, `r4h_state.json`.
- Stopped at 53/2,432 val rows; no verdict computed or looked at. Gate and tt_test sets unseen.
- Resume: `powershell.exe -NoProfile -File lab/r2_tools/detach.ps1 "powershell.exe -NoProfile -ExecutionPolicy Bypass -File D:\ai-combat-sdk2\lab\r2_tools\chain161.ps1"`
  (league resumes rows; `lab/results/r4h.done` = exit code). chain160 still stopped at 529/848. Next chain 162.

## 11-06 18:30 cycle 12: doctrine initial-pull band for head-on nose precision (mk_r4.py --r4c12)
- User 11-06 evening brief = same loop (>90 % W verified, win > HP > fast kill). chain160 (mix5 pick) relaunched
  alone (PID 10752); held-out chain161 deferred to the FINAL cycle-12 candidate (no point validating c7 first).
- Pool gap found: c7_r4nlf8 vs mix5 (582 g) pass-1 min ATA us 10.6 / foe 22.7 deg (foe better in 12 %), while real
  the_chase enters the window at 2.3-3.6 vs our 4.9-6.6 (gunwin on D:\20261106_084401_*) -> lab foes aim worse in
  the head-on than real ones. Best lab head-on aimer: b2b_evo1 bb_24 (pass-1 min 8.2, takes 67 HP of us in pass 1).
- Mechanism (lab/r2_tools/hoprobe.py, new: dumps all ACMI keys of one local game): c7_r4nlf8 vs bb_24 s2229329590
  10.5 -> 2.8 kft: our ATA 7.0 -> 4.7 at Gtarget 1.4-2.3 g, RollOff ~0 (regulate: Gtarget ~ 0.31 g/deg) = the
  proportional plateau. bb_24 (default doctrine) gets gmode initial_pull (aspect > 120, slant 4-6 kft) = 7 g from
  5.96 to 4.2 kft, then releases and coasts in at 3.0-3.9 deg.
- Probe same seed: c12_s45 (band 4,000-4,500) pull at 4.17 kft -> ATA 0.1-1.9 deg from 3.8 kft through the window
  (tier 1.0), W 30 s (base W 116 s); c12_s45a150 identical here; c12_s5a150g6 (band 4-5 kft) overshoots to 4 deg.
- Candidates (all = c7_r4nlf8 selector, doctrine only): c12_s45, c12_s45a150 (initial_pull_aspect_deg 150 = only
  near-head-on merges; c6_r45's c3 collapse suspected from later non-head-on band pulls), c12_s45a150g6.
- New pool lab/archetypes/hx1.txt (head-on-precise self-play: c7_r4nlf8, c7_r45nl, c6_r4, c6_r45, c12_s45,
  c12_s45a150g6, bb_24, V23) x dev4b --both.
- chain163 (PID 7608, waits for the lab mutex): tt_evo3 (+ c7_r4nlf8 base), hard1, hard2, hx1, evo2. Next chain 164.
- 11-06 19:20 mix5 pick DONE (848 g): c7_r4nlf8 791-6-51 (93.3 % W), HP +71.9. Worst: bb_tilead 0/8 (even pass-1
  trade ~60-79 each, then later losses: c3 hard_deck 37 s, slow later fights), bb_hobl 3.5/8 pts. pick_hard k 24 ->
  lab/archetypes/tt_hard3.txt (incl. self-play c7_r4nlf8, c6_r4, V20). Eval seeds dev4c_eval (unseen by the pick).

## 11-06 19:30 cycle 13: deck-recovery maneuver (mk_r4.py --r4c13)
- c6_r45's c3 "collapse" on tt_evo3 = 19 of 23 c3 non-wins hard_deck at 35-38 s, mostly s3437062131 blue, after a
  WON pass 1 (band: ATA 0-1.9, foe left 1.7-2 HP). Trace c12_s45 vs tt_04 (hoprobe, alt/kcas/pitch/roll/gmode keys
  added): 30.5 s 2,860 ft 316 KCAS roll -155 pitch -17, gun_track / press_always pull toward the foe 1,500 ft below;
  recover_hard_deck at 2,820 ft pulls 6.4-7 g (energy_backoff, floor 0.8) while the roll comes round at ~40 deg/s
  -> pitch -80 at 33.5 s, through 1,000 ft at 35 s. The recovery maneuver itself drives the nose down.
- Probe same game, recover_hard_deck edits (6 copies): mode stable -> W timeout 29 : 1.7 (survives); aim_alt_ft
  9,000 L 43 s; lag L hard_deck 36 s; g_burst 0.3 L 88 s. One game -> batch.
- Candidates c13_ds (c7_r4nlf8 + recover_hard_deck mode stable), c13_s45ds (c12_s45 + same). chain164 (PID 10828,
  same pools as chain163), chain165 (PID 2248): tt_hard3 x dev4c_eval --both for leader + all c12/c13. Next chain 166.

### 11-06 cycle 12 results (chain163, stages evo3 / hard1 / hard2 / hx1)
- tt_evo3 (256): c7_r4nlf8 246 W HP +71.5 | c12_s45 228 (-0.211 [-0.469,-0.012]) | s45a150 230 | s45a150g6 234
  (-0.141) | c6_r45 223. ALL extra losses = hard_deck after a won pass 1 on two starts: s3437062131 blue (c3) 16-19
  of 32 vs base 6, s2926707226 red (c2). Pass-1 kills up (163 -> 167-176).
- tt_hard1 (128): base 123 | s45 117 | a150 117 | g6 113 (c3 25 / 22 of 32 vs 30). tt_hard2 (64): base 63 | all 64.
- hx1 (head-on-precise self-play, 64 g): c7_r4nlf8 20 W 6 D 38 L (1.03 pts/g!): vs band agents 2/32, mirror 2/8,
  c6_r4 4/8, V23 4/8, bb_24 8/8 | c12_s45 47 W (+1.312 [+0.859,+1.719], +28/-1) | s45a150 46 | g6 38.
  => vs opponents that aim precisely (= the real ones) the leader is ~50 % or worse; the band is required.
  The tt pools under-represent precise aimers (pool gap confirmed). g6 dead. Cost of the band = deck crashes after
  the won pass 1 (cycle 13 targets that).

### 11-06 cycle 13 results (chain164): full-stable deck recovery = lab gain, head-on-precise loss
- pts/g (W) leader c7_r4nlf8 / c12_s45 / c13_ds / c13_s45ds: tt_evo3 246 / 228 / 243 / 247 W (HP +67.6);
  tt_hard1 123 / 117 / 126 / 123; tt_hard2 63 / 64 / 59 / 64; tt_evo2 242 / 237 / 250 / 249 (HP 55 / 46 / 58 / 48);
  hx1 20 / 47 / 13 / 26 W (1.03 / 2.34 / 0.63 / 1.22 pts/g).
- Trace c13_ds vs c7_r4nlf8 s32798083 red (hx1 loss): deck_guard fires at 2,774 ft after pass 1 in BOTH jets;
  stable recovery climbs wings-level (ATA 104 -> 85 -> 38 deg at 44 s) while the regulate recovery of the foe turns
  toward us (ATA 6.6) -> we die at 44.7 s. Stable = no turn during the recovery, gives the foe the angles.
- Short stable phase (deck_stab commit 1.0 / 1.5 s, then the normal deck_guard): crash seed still hard_deck 38 s,
  c7-based d10 loses the hx seed -> dead (the crash needs >= 3 s of stable).

## 11-06 cycle 14: foe-below gate for the stable recovery (mk_r4.py --r4c14)
- Crash case: foe 1,500 ft BELOW (pursuit drags the recovery into the deck); hx case: foe level. Generic physical
  split: stable recovery only when low_altitude AND foe_below min_ft 1000 (else normal turning deck_guard).
- Probe: c14_s45fb10 / fb5 hx seed W 20.9 HP (as c12_s45); crash seed no crash, L 58.6 s (foe 1.7 HP). Batch.
- chain166 (PID 7388, detached): c14_s45fb10 on tt_evo3 / hx1 / hard1 / hard2 / evo2, then tt_hard3 x dev4c_eval
  --both for c7_r4nlf8, c12_s45, c13_s45ds, c14_s45fb10 (chain165 killed at 218 rows, resumed). Next chain 167.
- 11-06 cycle 14 first results: c14_s45fb10 hx1 = c12_s45 exactly (47 W, +1.312 vs leader; the gate never fires
  there) and tt_evo3 238 W HP +64.5 (c12_s45 228, leader 246; c3 52/64 vs 45 / 58). Pareto over c12_s45 ->
  CANDIDATE, scrim bytes my_agents/scrim_r4/r4_c14fb.yaml (agent_name R4_c14fb). chain167 (PID 2028, detached,
  waits for the lab mutex behind chain166): r4_heldout.py on r4_c14fb.yaml (chain161 re-pointed). Next chain 168.
- 11-06 23:55 tt_hard3 x dev4c_eval --both (192/cand, fresh pick, unseen seeds): c7_r4nlf8 149 W 9 D 34 L | c12_s45
  160 | c13_s45ds 153 | c14_s45fb10 160 W HP +51.1 (+0.125 [-0.167,+0.411], +23/-12), median win 39 s vs 45 s.
  Pass-1 min ATA (median) us 1.9 vs leader 6.2. c14 non-wins 32: won pass 1 then lost later 15, lost pass-1
  trade 10, even pass 1 7. Patterns: c0 even trade (deal ~80 / take ~63, both 0-5 deg) then pass-2 loss at ~28 s
  (c2_mix, bb_horeg, bb_16 identical); c3 bb_22 won pass 1 then hard_deck 42 s; bb_44 slow high fights (pass 2 at
  ~180 KCAS, 150-236 s). Narrow wins (< 30 HP) 40/160.
- 11-07 00:30 gauntlet chain167 paused at 452 val rows (all V23 base so far; reusable).

## 11-07 cycle 15: pass-2 radius race (mk_r4.py --r4c15)
- Trace c14_s45fb10 vs bb_16 s2611436028 (c0): pass 1 merge passes at 82 ft (both still shooting), trade 83 / 68.
  Pass 2 = one_circle: we fly one_circle_slow at 375-399 KCAS / 7.5-8 g vs foe 360-370 / 7.2 g -> foe radius smaller,
  its nose arrives first (ATA 8.8 in the 10-deg cone vs our 14.8), we die 26.7 s. Speed from the pass-1 dive; the
  power schedule cuts only above fighting_kts_hi (375 = max of the open band).
- Probe same game: fighting_kts_hi 350 W 0.8 HP; 360 W 29.8 HP; corner_kcas_hi 400 = no change (L).
- Opponents gen 5: mk_ttfam.py --speed (fighting_kts_hi 335-360 "slow" stratum). tt_evo4 (seed 20261231, dev) and
  tt_evo4t (seed 20261232, held-out test, unseen). hx2 = own band variants + the tt_hard3 killers. New seeds
  lab/_chk/dev8d.txt / dev4d.txt (random 20261107).
- New tool lab/r2_tools/aimq.py (20 Hz: WEZ dwell by tier, near-miss time, ATA reversals >= 0.5 deg in range).
- chain168 (PID 8368, detached): c14_s45fb10 / c15_fk350 / c15_fk360 on tt_evo4 x dev8d, hx2 x dev4d --both,
  tt_hard3, tt_evo3. Next chain 169.
- 11-07 aimq (c14 vs leader, 8 hard3 killers x dev4c, 32 g each): tier-1 (< 2 deg) dwell 0.59 vs 0.07 s/game, dealt
  87.7 vs 87.1; ATA reversals per in-range second 0.21 vs 0.22 (= foe) -> no gun-window nose oscillation; near-miss
  (in range, ATA cone..cone+5) 1.06 vs foe 0.95 s/game. Long losses = 46-165 s in range with ~1.5 s in cone: turning
  / energy fights, not aim jitter.
- 11-07 tt_evo4 (gen 5, 192/cand, unseen dev8d): c14 190 W HP +65.9; fk350 190 (HP +64.6); fk360 190 -> tt family no
  longer separates. Evolution tool lab/r2_tools/mutate.py (doctrine children inside the open bands): mx1 (54 =
  6 per hx2 parent, seed 1107, dev) and mx1t (27, seed 1108, held-out). chain169 (PID 9152): c14 x mx1 x dev4d ->
  pick_hard k 16 -> mx1h -> c14 / fk350 / fk360 x mx1h x dev4e --both (unseen by the pick). Next chain 170.
- 11-07 cycle 15 scores (paired vs c14_s45fb10): hx2 (72, dev4d --both) c14 1.889 W44 | fk350 1.750 W41 (-0.139) |
  fk360 2.167 W52 (+0.278 [-0.375,+0.917], c0 4 -> 12 of 18 - ONE c0 seed). tt_hard3 (192): c14 2.500 | fk350 -0.047 |
  fk360 -0.031. tt_evo3 (256): c14 2.789 | fk350 -0.082 | fk360 -0.129 [-0.293,+0.000] (c2 59 -> 55, c3 52 -> 46).
  All tree speed conditions carry explicit kcas, so the low-cell cost is the power schedule itself. fk350 dead;
  fk360 = cell trade-off, no net gain so far (mx1h pending).
- mx1 (54 evolved, c14 x dev4d, 216 g): 157 W (73 %) HP +29.6, c0 34/54 weakest -> evolution produced a harder pool.

## 11-07 cycle 16: conversion after a won pass 1 (mk_r4.py --r4c16)
- Trace c14 vs bb_44 s3469185556 (c0): pass 1 100 / 41 HP; then 130 s of two-circle head-on passes every ~21 s at
  9-14 kft. We fly press_always (pure, g_burst 1) 1-2 kft above the foe at 225-275 KCAS, pitch +20..+35 while slow;
  the foe is 300-320 KCAS and lower; each pass its ATA 8-25 vs our 28-45 -> ~24 HP per pass, dead 152 s.
- Sustained-g refuted earlier (c7_2cp -31, R3 tb05 -0.65). The cycle-7d low yo-yo (below fighting speed AND foe >= 25 kt
  faster AND nose > 60 deg off -> pure aimed 2,500 ft below the foe) matches; shelved then for c3 deck crashes on easy
  panels. Now gated high: NOT low_altitude 8,000 ft / 6 s (c16_yo8), aim -1,500 (yo8a15), 6,000 ft (yo6), yo8 on
  fk360 (yo8fk). Probe same game: yo8 and yo8a15 both W 100-0 at 32 s (yo-yo 26 s, gun kill on pass 2).
- chain170 (PID 12140): c14 / fk360 / yo8 / yo6 / yo8fk on mx1h x dev4e, hx2, tt_hard3, tt_evo3. Next chain 171.
- 11-07 mx1h (16 hardest mx1, dev4e unseen, --both, 128/cand): c14 1.711 W71 D6 L51 HP +1.2 (c0 14 c1 22 c2 9 c3 26 /32)
  | fk350 1.477 (-0.234, +18/-26) | fk360 1.445 (-0.266 [-0.609,+0.109], +10/-21, c0 -0.375). => cycle 15 REJECTED;
  the hx2 c0 gain was one seed. mx1h = hardest pool so far (55 % W); 10 of 16 are mutants of our own band family.

## 11-07 cycle 17: c2 deck crash after pass 1 (mk_r4.py --r4c17)
- c14 mx1h c2 losses (9/32 W, one seed 3142676070): tilead mutants pass 1 take 66 / deal 48 (min ATA 3 vs 7 - same
  0.75 tier, foe dwells longer) then pass 2 from 2,400 ft below, slow death 124 s; horeg mutants hard_deck 38 s;
  band mutants decided by < 1 HP at pass 3.
- Trace c14 vs mx_47 blue: merge 16 s / 5,900 ft rolled -146 -> press_always pure pulls a split-S (pitch -72, -2,000 ft
  in 3 s) while the foe pulls up; again at 33 s / 3,600 ft; deck_guard at 3,342 ft pitch -64, its pure recovery toward
  a point above a foe BEHIND us (ATA 105-116) pulls through (pitch -78) -> hard_deck 38 s. deck_stab (stable, rolls
  upright first) is gated foe_below 1,000 ft; foe above here.
- deck_steep(): deck_stab gate = foe_below 1,000 OR low_altitude (floor, lookahead). Probe same game: st15 (1,500 ft /
  5 s) no crash, min 1,312 ft, L timeout 31.9 / 49.1 (pass-1 deficit only); st10 (1,000 / 4) still crashes; st20
  (2,000 / 5) no crash, L timeout.
- chain171 (PID 8596, after chain170): c14 / st15 / st20 on mx1h, hx2, tt_hard3, tt_evo3. Next chain 172.
- 11-07 cycle 16 mx1h (dev4e --both, 128): yo8 1.688 (-0.023, +4/-5, c2 9 -> 7) | yo6 1.711 (+0.000, +4/-4) | yo8fk
  1.375 (-0.336, +10/-24) -> fk360 confirmed bad; yo-yo neutral on mx1h (few slow high fights). hx2 / evo3 pending.
- 11-07 cycle 16 rest (paired vs c14): hx2 yo8 +0.042 (+4/-3, c0 4 -> 8) / yo6 -0.069; tt_hard3 yo8 +0.021 / yo6 +0.005;
  tt_evo3 yo8 +0.000 HP +68.9 / yo6 +0.105 [-0.047,+0.328] +12/-3 (c3 52 -> 59), HP +71.5 vs +64.5. Game-weighted over
  the 4 pools: yo6 +0.035, yo8 +0.006. yo6 = weak positive, mostly evo3 c3 (heavily used dev pool) -> needs held-out.
- 11-07 cycle 17 mx1h: st15 1.602 (-0.109 [-0.516,+0.234], +10/-13, c3 -0.625, c2 only +0.094, p3 deaths 2 -> 11) |
  st20 1.359 (-0.352 [-0.703,-0.070], +3/-17). Steep-descent stable recovery REJECTED (wings-level climb hands angles,
  as c13). chain171 stopped after mx1h.
- chain172: held-out stage c14 / yo6 / yo8 on mx1t + tt_evo4t (unseen) x lab/_chk/ho8f.txt (fresh, 2 per cell) --both.
- yo6 evo3 flips: 10 of 12 = ONE geometry (c3 s3437062131 blue: c14 hard_deck ~37.5 s vs 8 opponents); yo6 adds 2
  hard_deck losses on c3 s1761674983 red -> effectively ~1-2 independent events. Mechanism (trace vs tt_08): the c3
  opening turn-around (slow start, foe >= 25 kt faster, nose > 60 off, > 6,000 ft) fires low_yoyo ~2 s at t 4-6 s ->
  nose lower, pass 1 at 346 vs 335 KCAS, closer (847 vs 1,269 ft at 17.5 s), foe 21 vs 37 HP after pass 1. Generic
  energy gain in the slow opening; yo8 (8,000 ft gate) mostly excludes the c3 start (6-9 kft).
- 11-07 held-out chain172 (unseen pools x lab/_chk/ho8f.txt fresh seeds --both, paired vs c14_s45fb10):
  mx1t (432): c14 2.000 W282 HP +22.9 (c0 46 c1 81 c2 68 c3 87 /108) | yo6 1.933 (-0.067 [-0.241,+0.137], +22/-32;
  c0 +0.250 c1 -0.213 c2 -0.111 c3 -0.194) | yo8 1.986 (-0.014, +19/-21; c0 +0.250 c1 -0.139 c3 -0.139).
  tt_evo4t (384): c14 2.930 W375 (c3 96/96) | yo6 2.836 (-0.094, +0/-12, all c3) | yo8 2.867 (-0.062, +0/-8, all c3).
  -> yo6 REJECTED: the tt_evo3 c3 gain (one seed geometry) reversed on unseen c3 seeds. yo8 rejected. c14 stays.
  But the c0 gain repeats on every pool that separates (mx1t +0.250 sd 0.126 both, hx2 +0.667 / +0.500, tt_hard3
  +0.125; mx1h 0 / -0.188) = the cycle-16 high slow two-circle fight.
- Cycle 18: c18_yo8c0 (mk_r4.py --r4c18) = yo8 only in the b2b_c0 branch, c1-c3 = c14 exactly (tree diff checked).
  Fresh validation (c0 idea was picked on mx1t / hx2 / hard3, so new opponents + new seeds): mx2 = mutate.py seed
  1109, 3 children per mx1h parent (48, never scored); lab/_chk/c0f8.txt = 8 fresh c0 seeds (random 20261109,
  seed % 4 == 0, not in any lab/_chk or lab/seeds file). chain173 (PID 13184): c14 / c18 x mx2 + tt_hard3 x c0f8
  --both. Next chain 174.
- 11-07 08:33 STOPPED by user ("stop and save"): chain173 killed at mx2 226 / 1,536 rows (all c14_s45fb10; c18_yo8c0
  0 rows). Partial: c14 x mx2 c0 = 1.283 pts/g W95 D5 L126 (42 %), deaths p1 74 -> mx2 (gen 3 mutants of mx1h) is the
  hardest c0 pool yet, losses mostly pass 1. Resume: powershell.exe -NoProfile -File lab/r2_tools/detach.ps1
  "powershell.exe -NoProfile -ExecutionPolicy Bypass -File D:\ai-combat-sdk2\lab\r2_tools\chain173.ps1" (league
  resumes rows; score with rows filtered to lab/_chk/c0f8.txt seeds for tt_hard3 - r3score has no seed filter).
  Candidate unchanged: r4_c14fb. chain167 (r4_heldout on r4_c14fb) still paused. Next chain 174.
- 11-07 17:17 RESUMED chain173 (PID 12448; user: keep improving). Next chain 175 (174 = cycle 19).
- Cycle 19 (pass-1 head-on precision). c14 x mx2 c0 (226 rows): losses spread over all 16 seed-sides (not one
  geometry). mx2 mx_02/03/04/08/10/12 beat c14 16-0; all are band-family mutants (mx_04 / 08 = c14 tree + doctrine
  only). Pass-1 means vs mx_01-12: our ATA min 1.96-2.0 (the 2-deg tier edge) vs killers 0.28-1.41 (taken 76-86,
  dealt 71); exact mirrors mx_02 / mx_10 tie 1.96 / 1.96 then win passes 2-4 slower (350 vs our 375 KCAS, descending
  head-on series 17 -> 12 -> 7.7 -> 3.8 kft, ATA 10-16 each, outside the 10-deg cone). Tilead family: our pass-1 ATA
  0.2-0.8 already. Trace vs mx_08 s1591577988 (hoprobe): its 7 g initial pull starts at slant_ft_hi 4,700 (0.25 s
  before ours at 4,500, ATA 4.9 vs 6.5 at 17.0 s); after the pull our regulate sits on g_min 1.0 and drifts 1.5 ->
  2.2 deg while the foe holds 0.0 at g_min 1.3; gun_track lags both (ours 2.2 -> 3.3, foe 0.2 -> 0.7).
  Probe (s1591577988 blue, 5 killers mx_02/03/04/08/12; W): c14 0/5 | sh46 1 | sh47 2 (+ 3 lost by < 5 foe HP) |
  sh48 3 | sh50 0/3 | gm13 0/3 (closer) | sh47gm13 2/3. Non-monotonic: the pull-through returns by 5,000.
  c19_gm13 / c19_sh47 / c19_sh48 / c19_sh47gm13 (+ sh46 / sh50 generated, not run; mk_r4.py --r4c19).
  chain174 (PID 12544, waits on the lab mutex behind chain173): mx2b (mx_01-12) x c0f8 --both, mx1h x dev4e --both,
  tt_evo3 x b2b_dev8, hx2 x dev4d --both. Held-out after: mx1t / tt_evo4t x ho16f minus ho8f + a new mutant gen.
- 11-07 19:50 PLATEAU AUDIT (user brief: diagnose before more training). Tool lab/r2_tools/losstax.py. c14 over 7
  pools (2,453 g): 73.1 % W; loss classes: later pass 56 %, pass-1 same-tier dwell 28 %, pass-1 aim tier 10 %, deck 4 %,
  timeout 3 %. Later-pass losses: deciding pass = head-on in 361/367, median t 31.6 s (= pass 2), foe in the 10-deg cone
  and we out in 84 % (median 4 deg). Pass 2 < 60 s (2,430 g): only-we-in-cone 41 % -> 99 % W; only-foe 12 % -> 9 % W;
  both 11 % -> 85 %; neither 35 % -> 64 %. Slower than the foe at pass 2: me-in 591 vs foe-in 94; faster: 192 vs 140.
  Trace c14 vs mx_03 s3844842416 (c0): both press_always 7.3-7.6 g, equal turn rate (0.386 / 0.384 rad/s), our ATA
  0.7-1.0 deg behind from the pass-1 exit; pass 2 at 31 s: foe 9.7 (in) vs our 10.5 (out). Aim (aimq, 18 loss games):
  reversals 3.33 vs 3.50 /game (no oscillation), near-miss 1.48 vs 1.00 s, < 2 deg dwell 0.89 vs 1.08 s.
  Families: own-tree mutants 58 % W = 51 % of losses (44 % open with an even pass-1 trade); b2b family 70 % W (45 %);
  tt family 97 % W (4 %) -> tt pools no longer separate. Sides: red / blue same outcome 91 % (57 % near-identical) ->
  --both W/L counts ~2x the independent evidence. r4_c14fb and c7_r4nlf8 never real-scrimmed (last real 11-06 c6r4).
  c18_yo8c0 full mx2 x c0f8 (768): +0.052 [-0.055,+0.173], +29/-17 (c14 448 W 58 %).
- Intransitivity test (c14 vs the 6 mx2 c0 killers x lab/_chk/kx16.txt fresh 16 seeds, 4 / cell, one side), 58/96:
  c0 0/16, c1 7/13, c2 11/14, c3 6/15 -> killers beat c14 overall, not a pure c0 trade-off: c14's doctrine is
  dominated in its own neighbourhood (mx_04 / mx_08 = c14 tree + doctrine only).
- Cycle 20 (mk_r4.py --r4c20): c20_k03 / k04 / k08 / k12 = c14 tree + killer doctrine (k04 / k08 = the killer files
  exactly). chain175 (PID 5192, after chain173): mx1h --both, hx2 --both, tt_evo3, tt_hard3 one side; then runs chain174
  (cycle 19 single genes). Next chain 176.
- Intransitivity test complete (96 g, kx16 one side): c14 1.406 W42 D9 L45 HP -0.7; c0 0/24, c1 12/24, c2 20/24,
  c3 10/24; per killer c14 W: K02 9, K03 6, K04 5, K08 8, K10 9, K12 5 /16 -> killers dominate c0, edge c3, even c1,
  lose c2: mostly dominance, partly a cell trade-off (c2). Cycle 20 decides on the broad pools.
- Cycle 18 final (fresh c0f8 seeds): mx2 +0.052 [-0.055,+0.173] (+29/-17), tt_hard3 c0 +0.031 [-0.086,+0.172]
  (+12/-8, HP 61.2 -> 59.5). Positive c0 sign on 5 of 6 pools since cycle 16, never significant; ~ +0.01 pts/g overall.
  NOT adopted alone (below the noise floor); keep as an add-on to test on top of any cycle-20 winner.
- 11-07 20:30 FINAL TEST FROZEN (before any cycle-20 result; user brief: validation pools for iteration, unseen test
  for the final). Validation (iteration): mx1h x dev4e, hx2 x dev4d, tt_evo3 x b2b_dev8, tt_hard3 x dev4c_eval, mx2 /
  mx2b x c0f8, mx2k x kx16. TEST (never scored, one shot, one side): b2b_gate (168, frozen 11-02) + tt_test (24) x
  lab/seeds/b2b_test8.txt; mx1u (27, mutate.py seed 1111 from hx2, generated now) x lab/_chk/tx8.txt (fresh, 2 / cell).
  Pre-registered rule: the validation winner replaces r4_c14fb only if the paired test d pts/g (all test games) > 0
  AND test HP diff/game not lower by > 2 AND no cell d < -0.25. Else r4_c14fb stays. One candidate only; no runner-up
  retries on the test pools.
- Pass-2 root cause (hoprobe c14 vs mx_03 s3844842416, L2 gmode): the doctrine initial pull (gmode i, 7 g) fires in
  the slant band on EVERY head-on, not only pass 1. Pass 2: foe (slant_ft_hi 4,600) enters it at 4,436 ft (29.00 s),
  we at 4,145 ft (29.25 s); below slant_ft_lo both regulate (Gtarget 5.0 -> 3.7 as ATA closes, g_full_ata_deg 20 is
  already the band minimum) -> noses stall at 10-11 deg on the 10-deg cone edge; foe 9.7 in / us 10.5 out at 31 s.
  Pass 1 enters the band at ATA ~6.5 (a longer pull overshoots: probe sh50 0/3), pass 2 at ATA ~21 (needs more pull)
  -> one global band trades pass 1 against pass 2. Levers: slant_ft_hi (cycle 19 sh47 / sh48), initial_pull_g (new
  single gene c19_ip8, probe s1591577988 3/5 killers flipped = sh48), g_min, and the killer vectors (cycle 20).
  chain174 now: + c19_ip8, mx2b one side. Runs after chain175.
- 11-07 22:41 Cycle 20 VERDICT (validation, paired vs c14; d pts/g [CI]): k03 mx1h +0.117 [-0.34,+0.56], hx2 +0.194
  [-0.43,+0.83], tt_evo3 -0.035, tt_hard3 (dev4c_eval 96) -0.083; k04 +0.102 / -0.097 / +0.023 / 0.000; k08 -0.383 /
  -0.097 / -0.047 / -0.115; k12 -0.188 / -0.153 / +0.094 / 0.000. Pooled ~0 for all four; every one trades cells
  (k03 mx1h c2 +0.56 / c3 -0.25, hx2 c0 +1.0 / c1 -0.5; k04 hx2 c0 +1.5 / c3 -1.2; k08 c1 -1.1 on both). Pass-2 cone
  share (2nd HO pass, foe-only-in-cone): mx1h c14 0.12 / k03 0.11 / k04 0.12 / k08 0.05 / k12 0.12; hx2 0.09 / 0.09 /
  0.03 / 0.03 / 0.04. Only k08 (fighting_kts_hi 345, slower) moves the root cause, and it loses c1 / c3 (slow cells).
  REJECTED all four: the killers' doctrine wins vs c14's doctrine, not in general (intransitive mirror family).
- Cycle 21 probe (tree-level, mk_r4.py --r4c21 far_lead): pass-2 trace c14 vs mx_03 s3844842416 29.25-31 s: both jets
  identical g / roll / AoA (Gavail 9, Nz 4.5-7, roll -36..-54), foe ATA 0.8-1.2 deg ahead the whole way -> deficit is
  inherited from the pass-1 exit turn, not made in the gun window. lead 0.5 / 1.0 in ho_pure when ATA >= 10 SHRINKS the
  aim error (Gtarget 5.58 -> 5.30): worse. lag 1,000 ft raises Gtarget 5.58 -> 6.66 (ATA 15.8 vs 16.1 at 29.5 s) but
  gun_track then stalls at 12 (vs 10.5). One-seed killer probe running.
- Pass-1 exit trace (c14 vs mx_03 s3844842416, 15-29 s): pass 1 mirror (ATA 0.5 / 0.4 -> 1.6 / 1.5); 19-29 s both
  press_always, same roll (-90..-116 -> -37), same rate (ours 7.58 g @ 364 kt, foe 7.34 g @ 354 kt: 0.397 / 0.396
  rad/s), foe 10 kt slower (fighting_kts_hi 365 vs our 375) -> radius 1,511 vs 1,547 ft -> foe nose 0.6-1.0 deg ahead
  from 19 s to the pass-2 cone. Gtarget 7.5-7.8 < g_fraction x Gavail 8.55: the energy backoff (floor 0.8 = band max)
  sets the post-merge G; no tree key overrides it or the throttle. -> pass 2 is a doctrine-set radius / rate race
  (speed cap + backoff), global across cells: the cycle 20 per-cell trade is structural, not a tuning miss.
- Cycle 21 probe (s1591577988 blue vs mx_02/03/04/08/12, W): c14 0/5 | lg10a10 0 | lg20a10 1 | lg10a10g9 0 |
  lg20a10g9 0 | hl5a10 0 (vs doctrine sh48 / ip8 3/5 on the same probe). REJECTED: an aim-point change inside the
  pass-2 window cannot recover a radius deficit set at the pass-1 exit. Not run on validation.
- Cycle 19 stage 1 (mx2b mx_01-12 x c0f8, one side, 96 / cand; panel = where the killers were found -> in-sample):
  d pts/g vs c14 (1.089 on these rows): gm13 +0.188 [+0.03,+0.40] | sh47 +0.979 [+0.49,+1.52] +33/-1 | sh48 +1.260
  [+0.72,+1.84] +41/-0 | sh47gm13 +1.302 [+0.78,+1.88] +42/-0 HP -3.1 -> +21.4 | ip8 +0.948 +31/-0. Root cause moves:
  pass-1 our ATA median c14 1.1 -> sh48 0.1 / sh47gm13 0.2 / sh47 0.6 / ip8 1.4; pass-2 foe-only-in-cone 0.28 ->
  0.14-0.18 (gm13 0.49: worse). All-cell regression decides (chain174 mx1h / tt_evo3 / hx2 still running).
  chain176 (PID 3024, after chain174): sh47 / sh48 / sh47gm13 / ip8 on mx2k x kx16 and tt_hard3 x dev4c_eval, one
  side. Waiter scores everything. Next chain 177.

## 11-08 user BFM / F-16 notes (4 pastes: B2B separation, F-16 two-circle, F-16 mirror match, guns-only) -> cycle 22
Mapped to the SDK (identical JSBSim F-16s, guns only, auto-damage in the WEZ, 10-deg cone for 60 s, doctrine power
schedule capped at fighting_kts_hi <= 375, no throttle / airbrake / countermeasure keys in the tree, full state):
- Already in / tested: two-circle is the DEFAULT b2b flow (180-deg rotational IC, foe behind-left for both -> both
  turn left = same rotation sense); sustained rate turn g_burst 0 DEAD (c7_2cp -31 flips; c14 beats the bb sustain
  openers 31/32); low yo-yo below fighting speed (cycles 7d / 16 / 18: yo6 / yo8 rejected held-out, c18 +0.05 n.s.);
  lead turn at the merge (bf_turnin, cycles 1-6: no turn-in better); lag -> lead stern conversion (overshoot_control
  lag control_zone, gun_track / rd_chase); overshoot / break (reverse_in, def_break_lag, ext_escape).
- Contradicted by our data in the mirror: "faster rate fight wins" - pass 2 is a ~1-turn nose race, the SLOWER jet
  wins it (me-in 591 vs foe-in 94; trace: foe 10 kt slower -> 36 ft smaller radius -> nose 0.6-1 deg ahead).
- Not applicable: JHMCS / Fox-2, flares / chaff, throttle-back / airbrakes, visual SA (full state), trigger
  discipline (damage is automatic in the WEZ).
- GAP (testable): the first turn. c14 pulls full G from t = 0 (press_always): c0 435 -> 317 KCAS, c1 317 -> 268
  KCAS at pass 1 (< corner_kcas_lo 330, Nz 4.4 = energy backoff) = the "over-pull" the notes warn about, on both
  mirror jets. Pool evidence: c14 vs bb_16 (nose-low turn-around, aim -3,750) c0 8 W 12 L, c1-c3 12-0.
- Cycle 22 (mk_r4.py --r4c22, tree per cell; c14 + inserts only, checked): dl2a / dl4a (extend 2 / 4 s first, all
  cells), dl3s / dl3f (3 s, slow / fast cells), sp400s / sp370s (slow cells: extend until 400 / 370 KCAS, max 10 s,
  one-shot cooldown latch against extend <-> turn flip-flop), dn38c0 / dn25c0 (c0 nose-low turn-around, aim -3,750 /
  -2,500 until nose within 45 deg). chain177 (PID 3776, mutex): mx1h x dev4e, hx2 x dev4d, tt_hard3 x dev4c_eval, one
  side. Next chain 178.
- 5th paste (defensive BFM vs a tail-chasing F-16: jinking, brake turn, rolling scissors, defensive vertical): c14
  losses over 8 validation pools (675): the most-damaging pass is HO in 662, DEF 1, X 3, none 9; damage taken by pass
  kind HO 99.3 %, X 0.6 %, DEF 0.1 %. A foe on our tail decides ~0.1 % of losses -> no defensive cycle. Also: no
  airbrake / throttle keys; "slower wins the scissors" = our pass-2 finding; big climbs violate the design rule and
  st15 / c13 (wings-level climbs hand angles) were rejected.
- 6th paste (offensive BFM: lag -> lead, closure / high yo-yo, burst, switch). c14 over 8 validation pools (2,712 g,
  W1992 D45 L675): passes HO 9,347 (97.3 % of damage dealt, our ATA-min median 11.2, < 2 deg 20 %), X 550 (1.2 %),
  OFF 205 (1.5 %, ATA-min median 17.2, < 2 deg 2 %), DEF 4. Wins decided by HO 1,947 (median kill 48.9 s), OFF 33
  (92.6 s), X 12. -> tail-chase offense = ~2 % of wins: not a win-rate lever; its poor aim (17 deg) is a later
  kill-speed item (priority 3), not now.
- Cycle 22 sanity traces (vs mx_08): sp400s c1 s1968272181: extend 0-8 s to 400 KCAS, then the tree's ext_escape takes
  over (foe already turned, ATA 52 -> we are defensive) and extends to 16 s at 487 KCAS while the foe rd_chases at ATA
  1-3 deg (out of range); reverse_in 16 s; L 46.6 s. The extend-first hands the foe the offense (as expected; screen
  measures it). dl3f c0 s1591577988: turns at 463 KCAS (wide), pass 1 our ATA 11.5 -> 6.9 vs foe 0.8 -> 5.1; L 39 s.
  dn38c0 c0 s1591577988: turn-around at 408-439 KCAS (c14: -> 317), pass 1 at pitch +25 from below; W 38.6 s 34.7 HP
  (c14 L here). b2b_turn_down re-fires in the post-merge turn (< 30 s, nose > 45: same as bb_16, kept).
- 7th paste (DCS F-16 parameter table: speed / G / AoA / range per move). Measured c14 vs the table: first turn Nz
  6.8-7.5 at 435 -> 317 KCAS (c0), 4.4-5.6 at 317 -> 268 (c1) vs table 9 G at 420-440 kt; post-merge press 7.3-7.6 g,
  AoA ~15 at 355-375 KCAS vs table 6.5-7.5 G / AoA 13-15 at 420-440 kt -> G / AoA match, SPEED does not: the SDK power
  schedule caps the fight at fighting_kts_hi <= 375 (only extend / rundown run max thrust), g_fraction <= 0.95 (8.55 g
  of Gavail 9), energy_backoff_floor <= 0.8. The table's first-turn target (8-9 g at 410-440 kt) is exactly what
  c22_dn38c0 flies in c0 (Nz 8.2-8.5 at 408-439 KCAS) -> already in cycle 22. Lag / high yo-yo / lead rows = OFF
  passes (1.5 % of damage); defensive rows = DEF (0.1 %) and need airbrakes / idle (no tree key) or 150-220 kt
  (stall_guard < 190 KCAS) -> no new variant.
- 8th paste (stage-1 "turning room": offset turn, 10-15 deg nose-low first turn at AoA 15, lead turn, lag at 45 deg
  off). Offset = the extend node (points us away from the foe: ~40 deg right of the left turn) = dl / sp variants;
  lead turn = we already turn at t = 0 (screen 1 bb_tilead +0.071 / bb_tim3k aim -3,000 +0.112 on V23, later beaten by
  the no-turn-in line c6_r4 -> c14, confounded). Added gentle c22_dn15c0 (aim -1,500, c0) and c22_dn25c01 (aim -2,500,
  c0 + c1: slow high start keeps speed). chain177 relaunched (PID 12580; old PID 3776 stopped while still waiting on
  the mutex, no rows) with 10 openers. Next chain 178.
- 11-08 01:39 Cycle 19 all-cell validation (paired vs c14, d pts/g [CI]; mx1h 128 --both, hx2 72 --both, tt_evo3 256):
  gm13 +0.008 / -0.056 / +0.000 | sh47 +0.188 [-0.31,+0.66] +24/-16 / -0.014 / +0.047 [-0.11,+0.25] +11/-7 |
  sh48 -0.023 (HP 1.2 -> -4.7) / +0.014 / +0.039 | sh47gm13 -0.023 / -0.056 / +0.070 | ip8 -0.055 / +0.125 / +0.023.
  The mx2b +0.95..+1.30 does NOT transfer (in-sample killer panel = counters of c14's exact doctrine). sh47 is the
  only one >= 0 on 3 of 3 + mx2b: game-weighted mx1h / hx2 / evo3 +0.077. sh47 cells: c3 + everywhere (+0.41 / +0.61 /
  +0.33), c0 -0.19 / +0.33 / 0 (mx2b +0.98), c2 +0.53 / -0.33 / -0.19, c1 0 / -0.67 / +0.05 (hx2 n 18). Pass-2
  foe-only share unchanged on mx1h (0.12) / hx2 (0.09): the pass-1 gain is real only vs the band family.
  Pending chain176 (mx2k x kx16, tt_hard3 x dev4c_eval) before naming the validation winner.
- 11-08 02:00 chain176 (one side, paired vs c14): mx2k x kx16 (killers, fresh all-cell seeds; c14 1.406): sh47 +0.625
  [-0.02,+1.25] +35/-14 | sh48 +0.646 [-0.16,+1.41] | sh47gm13 +0.750 [+0.125,+1.427] +38/-12 HP -0.7 -> +8.6 | ip8
  +0.115; every one loses c2 (c14 20/24 -> 11-16/24; d -0.5..-1.0) and wins c0 (+1.3..+2.0) / c1 / c3. tt_hard3 x
  dev4c_eval (96): sh47 -0.146 [-0.33,+0.05] +2/-7 (all 4 cells -) | sh48 +0.094 | sh47gm13 +0.094 | ip8 +0.094
  [0,+0.28] +3/-0.
  Game-weighted: broad pools (mx1h + hx2 + tt_evo3 + tt_hard3, 552 g): sh47 +0.038, sh48 +0.031, sh47gm13 +0.036, ip8
  +0.031 (all noise-level); all six validation pools (744 g, incl. the two killer panels): sh47 +0.235, sh48 +0.269,
  sh47gm13 +0.292, ip8 +0.160. Leader = c19_sh47gm13 (only CI > 0 on a panel; HP >= c14 except hx2 -3.5; cells c0 +,
  c3 +, c1 / c2 mixed). Winner NOT named yet: cycle 22 (openers) may give an add-on -> validate the combination first.
  chain178 (PID 17068, after chain177): c14 BASELINE rows on the test pools (b2b_gate + tt_test x b2b_test8, mx1u x
  tx8, one side) -> lab/results/r4_test.jsonl, not scored until one candidate is named. Next chain 179.
- 11-08 04:30 Cycle 22 screen (chain177, one side, paired vs c14; mx1h x dev4e 64 / hx2 x dev4d 36 / tt_hard3 x
  dev4c_eval 96 per cand), d pts/g [CI]:
  dl2a +0.750 [-0.09,+1.59] +24/-7 HP 1.2 -> 26.9 | +0.861 [0,+1.75] +14/-3 HP 22 -> 64 | +0.125 [-0.31,+0.56] +15/-11
  dl4a +0.359 / +0.694 (c1 -1.33) / +0.031 | dl3s -0.062 / -0.139 / +0.094 | dl3f +0.344 [-0.03,+0.94] +11/-3 / +0.833
  [0,+1.75] +11/-1 / +0.073 | sp400s -0.078 / +0.028 / -0.135 | sp370s -0.266 / -0.306 / 0.000 (speed-gated extend
  REJECTED) | dn38c0 +0.156 / +0.500 / -0.042 | dn25c0 +0.250 [0,+0.78] +8/-2 / +0.667 [0,+1.5] +8/-0 / +0.094 [-0.03,
  +0.38] +5/-2 | dn15c0 -0.125 / +0.333 / +0.125 | dn25c01 +0.094 (c1 -0.63) / +0.417 (c1 -1.0) / +0.219 [0,+0.53].
  dl2a cells: mx1h c0 +0.13 c1 +0.88 c2 +2.06 c3 -0.06; hx2 +1.67 / 0 / +1.67 / +0.11; hard3 +0.25 / +0.63 / -0.13 /
  -0.25. Cone shares (392 / 196 g): HO1 me-only 0.22 -> 0.36, both 0.73 -> 0.58; HO2 none 0.55 -> 0.37, both 0.03 ->
  0.19, foe-only 0.07 -> 0.08.
  Mechanism (16 c2 L -> W flips, mx1h + hx2): the foe (turns at t = 0) completes its turn-around first and meets us at
  pass 1 at ~428 KCAS vs our ~381 (c14 mirror: 355 / 355); pass-1 trade ~even (our ATA 5-8 vs 1.9 in c14); in the
  post-merge turn the faster foe has the larger radius -> pass 2 we are in the cone (ATA 5-7) and it is out (11-13).
  = the diagnosed pass-2 radius race, flipped by making US the slower jet at the merge. Expect it to fade vs foes that
  also delay (mirror again) or that extend longer.
- Cycle 23 (mk_r4.py --r4c23): c23_gdl2a = dl2a + sh47gm13 doctrine; c23_dl2dn = dl2a with c0 = dn25c0 (checked:
  branch-by-branch equal to the parents). chain179 (PID 1864, after chain178): dl2a / dl3f / dn25c0 / gdl2a / dl2dn
  on pools cycle 22 never saw: tt_evo3 x b2b_dev8, mx2k x kx16, mx1t x ho8f (+ sh47gm13); then the two combos on
  mx1h / hx2 / tt_hard3 (interaction). One side. Then name ONE candidate for the frozen final test. Next chain 180.
- 11-08 08:40 chain179 partial (unseen-by-cycle-22 pools, one side, paired vs c14, d pts/g [CI] wins +/-, HP/g):
  mx1t x ho8f (216): dl2a +0.343 [+0.014,+0.708] +51/-25 HP 23.1 -> 42.7 (c0 +0.69 c1 +0.48 c2 +0.56 c3 -0.35) |
  dl3f +0.329 [+0.056,+0.662] +37/-12 HP -> 32.2 (c0 +0.70 c2 +0.61) | sh47gm13 +0.060 [-0.19,+0.34].
  mx2k x kx16 (96, killers): gdl2a +1.198 [+0.68,+1.69] +45/-4 HP -0.7 -> 35.5 | dl2a +0.844 [+0.32,+1.37] +37/-8 |
  dl2dn +0.771 [+0.24,+1.35] | dn25c0 +0.427 [+0.08,+0.84] +14/-0 | dl3f +0.240 | sh47gm13 +0.750.
  tt_evo3 x b2b_dev8 (256; c14 93 % W): dl2a -0.031 (c0 -0.33 c2 -0.27 c3 +0.47) HP 64.5 -> 52.8 | dl3f -0.125
  [-0.35,+0.07] +5/-16 HP 47.7 | dn25c0 0.000 | gdl2a -0.012 HP 53.2 | dl2dn +0.051 HP 67.2 | sh47gm13 +0.070.
  Risk: the delay gives up clean pass-1 kills vs the weak tt family (dl2a kills p1 179 -> 130, p2 57 -> 94) -> HP
  margin -11.7 / g there; the frozen test rule has an HP clause (not lower by > 2) and tt_test is 192 of 1,752 games.
- 11-08 09:50 chain179 complete (one side, paired vs c14, d pts/g [CI] wins +/-, HP/g c14 -> cand):
  | pool (n)          | dl2a                   | dl2dn                          | gdl2a                  | dl3f   | dn25c0 |
  | tt_evo3 (256)     | -0.031 HP 64.5 -> 52.8 | +0.051 +16/-12 HP -> 67.2      | -0.012 HP 53.2         | -0.125 | 0.000  |
  | mx2k (96, killer) | +0.844 [+0.32,+1.37]   | +0.771 [+0.24,+1.35] HP 24.6   | +1.198 [+0.68,+1.69]   | +0.240 | +0.427 |
  | mx1t (216)        | +0.343 [+0.01,+0.71]   | +0.407 [+0.07,+0.77] +54/-22 HP 23.1 -> 43.2 | +0.375 [-0.05,+0.85] | +0.329 | +0.236 |
  | mx1h (64, screen) | +0.750                 | +0.969 [+0.19,+1.73] +26/-4 HP 1.0 -> 28.4  | +0.625 | - | - |
  | hx2 (36, screen)  | +0.861                 | +1.111 [+0.11,+2.08] +16/-2 HP 21 -> 62.7   | +0.611 | - | - |
  | tt_hard3 (96)     | +0.125                 | +0.156 HP 50.6 -> 63.6         | +0.094                 | -      | -      |
  dl2dn game-weighted, all six pools (764 g) +0.382; fresh broad pools only (tt_evo3 + mx1t, 472 g) +0.214; HP up on
  all six. The dn25 c0 branch (picked on the screen) re-validates on fresh pools: c0 tt_evo3 0 / mx2k +1.71 / mx1t
  +0.94 vs dl2a c0 -0.33 / +2.00 / +0.69. dl2dn weak cells: c3 mx1t -0.35, tt_hard3 -0.25 (pooled c3 over the six
  ~ +0.12); c2 tt_evo3 -0.27, mx2k -0.42 (pooled c2 ~ +0.25). gdl2a: killer-only gain, tt_evo3 HP -11 -> not picked.
  Cone shares (fresh pools, 568 g): HO1 me-only 0.16 -> 0.31, both 0.70 -> 0.53; HO2 both 0.03 -> 0.15, none 0.43 -> 0.38.
- 11-08 09:55 VALIDATION WINNER NAMED (before any test score): c23_dl2dn = c14_s45fb10 + extend-first 2 s in cells c1-c3
  + nose-low turn-around (aim -2,500 ft below the foe, first 30 s, until nose within 45 deg) in c0. Final test = chain180:
  c23_dl2dn on b2b_gate + tt_test x b2b_test8, mx1u x tx8, one side (= chain178's c14 rows), scored ONCE with the frozen
  rule (scratchpad tscore.py). No runner-up retries. Next chain 181.
- 11-08 10:40 Loss audit of c23_dl2dn (losstax, six validation pools, 764 g): W 86.1 % (c14 72.5 %), L 102: later pass
  57 %, pass-1 aim 23 % (mx2k c0 10 = same as c14), deck 11 % (tt_evo3 c2 7), timeout 3 %; W within 5 HP 9 (c14 25).
  Regressions vs c14 (c14 W -> L): tt_evo3 c2 8, mx1t c3 9, mx2k c2 5, mx1t c0 5 / c1 4 / c2 4, tt_hard3 c3 4.
  Later-pass deaths (34): deciding pass head-on, foe in cone / we out 88 %, we FASTER by median 71 KCAS (73 %), at
  pass 1 we are 1,616 ft BELOW the foe (c14 -305), at the deciding pass +605 ft.
  Trace dl2dn vs tt_04 c2 s552830878: after the 2 s extend the foe is at ATA ~166 (dead astern) -> press_always rolls
  inverted and pulls a split-S (pitch -77, 8,776 -> 3,231 ft at 465 KCAS); the post-merge turn repeats it at 3,600 ft;
  deck_guard (2,500 ft, lookahead 2.5 s) fires at 3,610 ft inverted 60 deg nose-down -> hard deck 26.8 s. c14 turns
  near-level from ATA 139. c3 flips (mx1t mx_03/04/08/09): win pass 1 big (foe 31 HP), then 326 vs ~200 KCAS at
  pass 2 -> foe out-turns us (user note 11-08: the 'high-speed trap').
  Aim (both): no oscillation signal so far (aimq pending); missed-firing = near-miss share cone..cone+3 me 8.6 % vs foe 6.9 %.
- Cycle 24 (mk_r4.py --r4c24, one change each on c23_dl2dn, checked): c24_c3nd (no delay in c3), c24_dl1lo (1 s delay
  c2 / c3), c24_dg5 (2,500 ft deck guards lookahead 5 s). c24_tu15 (aim +1,500 turn-around c2 / c3) DROPPED by trace:
  over-the-top climb 8,776 -> 13,139 ft, 465 -> 278 KCAS, L (design rule: no big climbs). Probe tt_04 c2 crash seed:
  dg5 W 36.7 s (guard at 9 s, 4,983 ft), dl1lo W (foe hits the deck; our dive pitch -36 not -77).
  New adversaries: mx3 = mutate.py seed 1112, 40 doctrine children of the delay / nose-low family (dl2dn, dl2a, dl4a,
  dl3f, dn25c0) + c14 + mx2 killers 03/04/08/12 (opponents that ALSO delay -> mirror risk). Fresh seeds lab/_chk/
  mx3pick8 / mx3e16 / v24s8 (random 20261108, unused). chain181 (PID 1568, after chain180): pick k 16 vs dl2dn ->
  mx3h; screen c14 / dl2dn / c3nd / dl1lo / dg5 on mx3h x mx3e16, mx1t x v24s8, tt_evo3 x v24s8.
- Cycle 25 (user guns-defense notes: jink before the pass-2 intercept): jink() = when nose_far 12 (our nose out of the
  10-deg cone, first 60 s), foe_threat 170 (its nose on us), head-on inside 4,000 ft (not < 600): full-G pull toward
  aim -3,000 (c25_jkdn) / +3,000 (c25_jkup) ft, before every gun_track / ho_pure. Checked = dl2dn + 11 nodes.
  chain182 (after chain181): dl2dn / jkdn / jkup on the cycle-24 pools. Not testable from the notes: throttle back to
  MIL / 9 G onset / hold 420-430 kt (no throttle key; fight power schedule capped at fighting_kts_hi <= 375,
  g_fraction <= 0.95, initial_pull_g <= 8; fk350 / fk360 rejected 11-07). Next chain 183.
- 11-08 11:45 Machine rebooted 11:25 (chains 180/181 killed; relaunched, league resumed rows: test 1,169 -> resumed).
  Jink probe (6 dl2dn pass-2 loss games, in-sample): dl2dn 0/6 W | jkdn 1/6 (mx_22 W; mx_03 foe 31 -> 4 HP) | jkup 2/6
  (mx_03 W 58 HP, mx_22 W); 3 of 6 identical (jink never fires: our nose in the cone or the foe's not within 10 deg).
  Selection-biased (loss seeds) -> chain182 screen on fresh seeds decides.
- 11-08 12:05 User notes (pass 2 by pass-1 speed; out-of-plane vs a slow tight turner; pirouette instead of split-S).
  Mapped: (1) foe_faster(min_kt) exists (min_kt -30 accepted) -> cycle 26 = c26_hyy (we > 30 kt faster -> high yo-yo,
  aim +1,500) / c26_lyy (foe > 30 kt faster -> low yo-yo, aim -1,500), mid-turn only (nose 60-135 deg off, not
  head-on, first 60 s; avoids the ~170 deg degenerate start that looped c24_tu15), before every press_always.
  Checked = dl2dn + 6 nodes each. chain183 (PID 5344; waits for r4c25.done, then mutex): dl2dn / hyy / lyy on the
  cycle-24 pools. (2) out-of-plane offset 20-30 deg vs the head-on snapshot = cycle 25 jink (aim +-3,000 at <= 4,000 ft
  ~ 37 deg). (3) pirouette / rolling scissors needs rudder, airbrakes, throttle (no tree keys); DEF passes = 0.1 % of
  damage taken -> not tested. Next chain 184.
- Cycle 26 probe (same 6 dl2dn pass-2 loss games, in-sample): hyy 2/6 W (mx1t mx_03 W 38 HP, mx2 mx_03 W 45 HP) | lyy
  1/6 (mx2 mx_03). Trace hyy (red) vs mx1t mx_03 s63317727: pm_high_yoyo never fires (we are the SLOWER jet there,
  258 vs 351 KCAS); the post-merge turn is vertical (we loop up to pitch +72, the foe split-S down to 2,841 ft) ->
  the W is a butterfly effect, not the yo-yo. Screen (chain183) decides.
- 11-08 12:30 Aim scan (aimq, 6 opps x 3 seeds = dl2dn pass-2 loss geometries, 18 g, ME / foe): dl2dn W 6, ATA
  reversals 7.00 / 6.94 per game (= foe: NO nose-oscillation signal), < 2 deg dwell 0.00 / 0.04 s, near-miss (just
  outside the cone, in range) 2.54 / 1.59 s, dealt 84 / 74. c14 W 13: rev 8.17 / 7.22, near 2.13 / 1.40, < 2 deg 0.48 /
  0.38. -> missed firing = ~1 s / game parked 0-3 deg outside the cone (the pass-2 cone race), not oscillation.
- User answers 11-08 (pass-1 aim, post-merge plane, low start, mirror) -> cycle 27 (mk_r4.py --r4c27, one change each
  on c23_dl2dn, checked): c27_otp (foe behind > 135 deg, not head-on, 300-430 KCAS, < 120 s: over-the-top, aim +2,500
  above the foe, before every press_always) | c27_slc (c1-c3 opening: 2 s rundown g_burst 0 = max-thrust sustained
  slice toward the foe instead of the straight extend) | c27_gdl (+ sh47gm13 doctrine: initial pull at 4,700 ft =
  unload earlier, g_min 1.3) | c27_sus (press_always g_burst 1.0 -> 0.5). Not used: aim 50-100 ft below (no ballistics:
  damage = nose ATA vs tier, an offset only biases ATA); speed-band reward (no RL - outcome-scored trees; fight speed
  capped 375); lag 2-5 s -> pure -> lead (the tree is a fixed priority order, not random; press / ho_pure /
  gun_track track_lock already ~ that sequence). chain184 (PID 14948; waits for r4c26.done). Next chain 185.
- Cycle 27 traces vs tt_04 c2 s552830878 (dl2dn: hard deck 26.8 s): otp W 242.7 s 40 HP but pm_over_top (fires 21 s,
  380 KCAS, ATA 136) does NOT go over the top: pitch -34 -> -50, deck recovery at 1,143 ft (the L2 rolls the lift
  vector the short way -> still under); slc W 225.6 s 61 HP: no split-S (pitch 0 to -13, 8,776 -> 7,109 ft at 15 s,
  425-454 KCAS), pass 1 at 6,545 ft vs 3,700 (dl2dn) = the intended 'slice' geometry.
- 11-08 12:45 User decisions: if c23_dl2dn passes the final test -> scrim file my_agents/scrim_r4/ for real
  training-centre games; commit the lab files with Codex review when all the work is done.
- 11-08 12:50 FINAL TEST (one shot, frozen rule; c23_dl2dn vs c14_s45fb10, one side, 1,752 paired games):
  ALL d +0.124 [+0.074,+0.178] pts/g, W 1,561 -> 1,636 (89.1 % -> 93.4 %), wins +163 / -88, HP/g +65.8 -> +70.2.
  b2b_gate (1,344) +0.060 [+0.002,+0.121] W 1,239 -> 1,266 HP 75.0 -> 72.9 | tt_test (192) +0.312 W 170 -> 190 HP
  48.8 -> 80.8 | mx1u (216) +0.356 [+0.17,+0.56] W 152 -> 180 HP 23.4 -> 43.8. Cells: c0 +0.080 (HP -2.3), c1 +0.194,
  c2 +0.011 (HP -8.5), c3 +0.212. RULE: d > 0 yes, HP diff +4.4 >= -2 yes, min cell +0.011 >= -0.25 yes -> ADOPT.
  c23_dl2dn REPLACES r4_c14fb. Scrim file my_agents/scrim_r4/r4_dl2dn.yaml (agent_name R4_dl2dn; selector + doctrine
  = c23_dl2dn, loads). Test pools now SPENT. Weak spot that carries over: c2 (HP -8.5 / g, d +0.01) = the split-S
  turn-around after the delay (cycle 24 dl1lo / dg5, cycle 27 slc target it).
  TEST 2 reserved for any later winner (generated now, before any cycle 24-27 score): lab/archetypes/test2 =
  mutate.py seed 1113 per 1 from b2b_gate (168) x lab/_chk/t2s8.txt (fresh, 2 / cell). Same frozen rule, vs c23_dl2dn.
- 11-08 13:30 mx3 pick (c23_dl2dn x mx3 40 x mx3pick8, 320 g, IN-SAMPLE for the pick): W 59.1 %, L 113: later 56 %,
  p1_aim 28 %, p1_dwell 14 %, deck 1 %. Cells c0 40/80 (p1_aim 14), c1 50/80, c2 52/80, c3 47/80 (later 25).
  pick_hard k 16 -> mx3h (worst 0.75 pts/g: mx_12 / mx_09 / mx_03 = DL4A / DL2DN mutants).
  c0 p1_aim vs mx2-family mutants (x_22-x_40): foe ~1,100 ft above at pass 1, foe ATA 0-1 vs ours 4 (dmg 80-85 taken /
  60-65 dealt). Trace dl2dn vs mx_36 s1824074320: gun window 2.8-1.3 kft our ATA 4.2 -> 4.9 at Gtarget 1.8-4.2 (pulling
  UP, pitch +19), foe 2.6-2.8 (pitch -23, nose falling) = the R3 "below the foe" aim asymmetry; the c0 turn-down
  (aim -2,500) is what puts us below.
  c3 later vs c14-c3-tree mutants (x_13-x_38): pass 1 won (dealt ~70, took 0), pass 2 at 31-33 s: us 326 kt vs foe
  205-215, our ATA 12-13 (just outside the 10 deg cone) vs foe 0-5 -> we die. Trace vs mx_19 s1131429003: delay ->
  split-S (8,929 -> 5,293 ft), pass 1 won at 15 s, one_circle_slow loops us UP (pitch +86, 6,426 -> 9,197 ft, 345 -> 221
  kt) while the foe dives to 3,186 ft 374 kt; pass 2 we come DOWN fast (329 kt) and the foe comes UP slow (209 kt,
  inverted, gravity-assisted pull) -> the slow climber wins the nose race (6.2 / 4.6 vs 13 / 16). Targets: c24_c3nd
  (c14 c3), c26_hyy (pass-2 yo-yo when faster).
- 11-08 14:30 User answers (cycle 28): c3 pass-2 = "turn away from its plane, refuse the head-on" (lag turn away when
  the foe is slow); c0 = keep the -2,500 turn-down, "pure at 3,000 ft, G ~4.5-5". Measured premise check: our pass-1
  window is already pure (ho_pure from 6,500 ft, gun_track from 3,000), 1.8-4.2 g, no oscillation; the one 7 g event
  is the doctrine initial pull (slant 4,000-4,500), whose legal floor is 6 g. No lateral aim offset in the DSL.
  mk_r4.py --r4c28 (one change each on c23_dl2dn, checked: selector = base minus the 11 ho_refuse nodes / doctrine +1
  key): c28_rfl (refusal by lag 3,000 ft), c28_rfx (by extend), c28_rfx4 (extend, >= 40 kt), c28_ip6
  (initial_pull_g 6). Refusal gate: 22-120 s, head-on (hca 150) inside 8,000 ft, not merged 600, we >= 60 (40) kt
  faster; before every gun_track / ho_pure.
  Probe (6 mx3 loss games, in-sample): rfx 4 / 4 c3 pass-2 losses -> W (77-264 s), rfl 0 / 4, ip6 1 / 4; the 2 c0
  pass-1 losses unchanged by all. rfl dropped. chain185 (PID 13052, waits for r4c27.done): dl2dn / rfx / rfx4 / ip6
  on mx3h x mx3e16, mx1t x v24s8, tt_evo3 x v24s8. Next chain 186.
- Freeze schedule (user 11-08: best result that still submits by 11-16 24:00): screens 24-28 land ~11-09 05:00;
  combos + validation on fresh pools 11-09 / 11-10; at most one more targeted cycle 11-11 / 11-12; FINAL candidate
  named by 11-13 12:00 -> test 2 once (frozen rule vs c23_dl2dn) 11-13; scrim file + Codex review + commit 11-14;
  11-15 / 11-16 buffer (user's real scrims, submission). If nothing passes test 2, r4_dl2dn is the entry.
- 11-08 15:00 REAL training-centre battery of r4_dl2dn (user, D:\새 폴더\acmi18, 40 replays, engine 67541ccf = local
  v3.11.0; lab/real_battery.py -> lab/results/real_r4dl2dn_battery.json): 34-0-6, 102 pts, HP +50.4, 34 kills. All 6
  losses vs red_rl (headon 2 by -9 / -12 HP, neutral 2 by -23 / -38, perch_defense 2 at 10.6 / 14.4 s). Battery has
  no back_to_back (standard WEZ) and training-centre rank does not count for the finals (rulebook line 18) -> no R4
  tuning signal; it confirms the file passes the battery (rulebook 7.2 entry gate). R4 data needs a back_to_back
  SCRIM (rulebook 7.5: 4 games = one per energy cell, fixed seeds per scenario).
- 11-08 15:20 User: no scrims available -> no real back_to_back data before the deadline; selection stays lab-only
  (diverse evolved pools + unseen test 2). Added a report-only real-world proxy: lab/archetypes/sdk_ex.txt (the 5
  examples/*.yaml starter agents + battery stand-ins adaptive / prime / tactician_v8 / tracker = what starter-kit teams
  resemble) x lab/_chk/sx8.txt (fresh, random 20261109, 2 / cell). Not a selection pool: the final candidate must
  not lose ground there (reported with test 2). chain186 (PID 2280, after r4c28.done): c14 / dl2dn. Next chain 187.
- 11-08 15:40 USER SCHEDULE (supersedes the 11-13 freeze): deadline Mon 11-16 24:00 KST. Improve + test until
  11-16 21:00; 21:00-24:00 reserved for final validation, packaging, submission. Best validated version = fallback.
  Fallback file: my_agents/SUBMIT_r4_dl2dn.yaml (= c23_dl2dn body, agent_name R4_dl2dn; tools/validate_agent.py OK;
  already passed the real battery 11-08 -> it is the entry if nothing new is submitted).
  Final window plan: 21:00 name ONE candidate (best validated vs dl2dn on fresh pools) -> test 2 = candidate only
  (dl2dn base rows pre-played BLIND by chain187 (PID 12560), lab/results/r4_test2.jsonl, not read before naming) +
  sdk_ex report, ~1,400 g ~1 h 50 at 8 workers -> ~22:50 frozen rule (d > 0, HP diff >= -2, no cell < -0.25) ->
  pass: SUBMIT file + validate_agent + user submits by ~23:15 (battery must pass; one in progress at 24:00 still
  counts if it passes) | fail: nothing to do, dl2dn stays. Codex review + commit of lab files during the test-2 run.
  If no candidate beats dl2dn in validation by 21:00, test 2 is skipped and dl2dn stays.
- 11-08 16:50 Cycle 24 VERDICT (one side, paired vs c23_dl2dn; mx3h x mx3e16 256 / mx1t x v24s8 216 / tt_evo3 x
  v24s8 256 = 728 g): c14 (before) -0.037 [-0.25,+0.20] (W 546 vs dl2dn 558; mx3h +0.180 = c3 +0.81, mx1t -0.199,
  evo3 -0.117). c3nd +0.071 [-0.02,+0.18] +35/-20 (mx3h +0.203, mx1t +0.097, evo3 -0.082 all c3 -0.33); dl1lo +0.047
  [-0.10,+0.18] (mx3h -0.055: c2 -0.45; mx1t +0.264: c2 +0.39 c3 +0.67; evo3 -0.035); dg5 -0.225 [-0.36,-0.11]
  REJECTED (c3 -0.46). CAVEAT: mx3h was hard-picked AGAINST dl2dn (pick_hard) -> any departure from dl2dn gains by
  regression to the mean there; without mx3h, c3nd's c3 is +0.39 (mx1t) / -0.33 (evo3) = pool-dependent; the spent
  test pools had dl2dn's c3 delay at +0.21 over c14. -> no clear winner; c3nd / dl1lo HELD for the combo validation on
  fresh, unpicked pools.
- 11-08 17:35 Cycle 25 VERDICT (same 728 g, paired vs dl2dn): jkdn +0.043 [-0.003,+0.094] wins +14/-4 (mx3h +0.074,
  mx1t +0.069, evo3 -0.012 = 1 c2 game), HP +38.4 -> +39.5; jkup +0.034 [-0.014,+0.092] +15/-7. Small, consistent,
  low-risk (fires rarely: inside 4,000 ft head-on, our nose out of the cone, foe's on us). jkdn HELD for the combo.
- 11-08 18:00 USER FACTS: dl2dn is NOT the official entry (the 40-game battery was a test upload) -> there is no R4
  entry yet; dl2dn = validated baseline / fallback to submit. User submits 11-16 ~22:50-23:30 KST; server battery
  ~5 min. Selection (user): strongest demonstrated ability vs a BROAD range of opponents; reliable gains over tiny
  ones; CIs + matchups + HP + regression checks; keep dl2dn if the evidence is inconclusive.
  FINAL RULE v2 (locked 11-08 18:00, before any candidate is named; replaces the v1 rule for test 2):
    nominate (by 11-16 21:00) only a candidate whose pooled validation d pts/g vs dl2dn on the FRESH broad pools has
    95 % CI lower bound > 0, W not lower, HP diff >= -2, no pool d < -0.15; none -> submit dl2dn, skip test 2.
    test 2 (one side, 1,344 paired vs the blind dl2dn rows): ADOPT iff d > 0 AND CI lower > 0 AND W(X) >= W(dl2dn)
    AND HP diff/g >= -2 AND no cell d < -0.25 AND sdk_ex (report check) net wins lost <= 2. Else dl2dn.
  Fresh broad validation pools (never used in R4): bf2_val 36 + rf2_val 36 + adv2_val 24 + mut2_val 16 (val siblings
  of the test-2 parent generators, different instances) + mx4 (new random unpicked mutants, below) x fresh seeds.
  Built: lab/archetypes/mx4 (mutate.py seed 1114 per 2 from mx4_par = mx3 parents + mx3h mx_12 / 09 / 03 + c24_c3nd,
  c24_dl1lo, c25_jkdn, c26_hyy, c27_slc, c28_rfx; 38, random, NOT picked), lab/archetypes/vbroad.txt (150, all load),
  lab/_chk/vb8.txt (random 20261110, 2 / cell, unused). chain188 (PID 15044, after chain187): dl2dn / c24_c3nd /
  c25_jkdn on vbroad x vb8 (~3,600 g). Combos (chain189) once cycles 26-28 are scored. Next chain 189.
- 11-08 18:15 User: submit dl2dn officially now as the safety net. File handed over: my_agents/SUBMIT_r4_dl2dn.yaml
  (validate_agent OK, sha256 641f129c73fbd128...). Expected battery = the test upload's (deterministic): 34-0-6, 102 pts.
- 11-08 19:00 Cycle 26 VERDICT (728 g, paired vs dl2dn): hyy -0.015 [-0.12,+0.10] wins +34/-38 (churns games both
  ways: c1 -0.11, c3 +0.06); lyy -0.021 [-0.09,+0.05] +13/-18. Both REJECTED (no gain; the speed-gated yo-yo moves
  outcomes at random rather than fixing the pass-2 race).
- 11-08 22:05 Cycle 27 VERDICT (728 g, paired vs dl2dn): otp -0.004 [-0.13,+0.13] wins +58/-58, W 558 = 558, HP
  +42.2 vs +38.4, p3 deaths 3 vs 10 -> NEUTRAL on points (HP-only edge; parked, not in combo round 1).
  slc -0.066 [-0.23,+0.13] +81/-99 (mx3h c3 +0.78 vs mx1t c1 -0.74, evo3 -0.20 [-0.43,-0.01]: pool-dependent churn)
  REJECTED. gdl -0.121 [-0.30,+0.03] +59/-86 (evo3 -0.13 CI < 0) REJECTED. sus -0.387 [-0.58,-0.19] +52/-144 REJECTED.
- 11-08 23:30 CROSS-CANDIDATE AUDIT (user: learn from every candidate, rejected ones included; reuse an idea only after
  independent validation + regression checks). Tool: lab/r2_tools/xcand.py (losstax.loss_class extracted for it).
  Over the 728 paired cycle-24-pool games (+ older files for older candidates):
  L1 chaos: of dl2dn's 170 non-wins, 160 (94 %) are won by >= 1 of 12 candidates, but 92 of those by only 1-3 ->
     single-game flips are mostly perturbation noise (wins gained ~ lost: hyy +34/-38, otp +58/-58). Even the per-cell
     best existing module (in-sample, optimistic) is only +0.118 pts/g -> the module family is at a plateau; only
     aggregate, cross-pool-consistent effects count; bigger gains need new mechanisms.
  L2 pass 1 is fragile: changes that alter pass 1 in most games all lost (gdl 92 % changed, d -0.121; sus 93 %, -0.391;
     slc 75 %, -0.066; dg5 c2 / c3) and mostly CREATE p1_aim losses (gdl 35, sus 51, otp 28).
  L3 leak: otp / hyy (meant post-merge) changed pass 1 in 50 % / 39 % of games (their gates are also true in the
     opening turn-around, all c1 / c3 for otp). Pass-1-same games net +0.025 / +0.023 pts/g, pass-1-changed -0.029 /
     -0.038 -> reuse gated to elapsed >= 22 s (dl2dn pass-1 closest approach <= 20.6 s p95 in every cell).
  L4 cell specificity: the only ROBUST positive cell effects are jkdn c0 / c3 (+0.08). c3 gains (c3nd +0.29, dl1lo
     +0.20, rfx +0.26 partial) are pool-dependent (+ vs the mx mutant-mirror pools, - vs tt_evo3 turning trackers)
     -> cell-gated reuse (rfx in c3 only) and validation on mixed fresh pools.
  L5 dl2dn's c0 / c1 openings are local optima: every older-lineage / doctrine change loses there ROBUSTLY (-0.2..-1.0).
  L6 (CORRECTED 11-09 00:00) side is ~irrelevant: RULEBOOK says the b2b IC is exactly 180-deg symmetric; swapped-side
     reruns (dl2dn vs mx_12, 2 seeds) give the same winner and duration, HP within 3. The earlier per-side split
     (c14 - dl2dn c0 blue -0.41 vs red -0.10) compared DIFFERENT seeds / opponents = confounded, not a side effect.
     vb8 / sx8 / t2s8 were reordered anyway (no rows played yet, same seeds): harmless, matches the server's half-blue
     assignment.
  Training updates: (a) xcand (pass-1 isolation, fixed / created loss classes, ROBUST cell table) is part of every
  screen from now on; (b) new post-merge ideas gated elapsed >= 22 s by default, cell-specific ones by b2b cell;
  (c) rej4 = the 15 R4 variants + ApexV23 as opponents (mirror family, report-only) x rj8 (new, both sides / cell);
  (d) lab battery (b340d, non-back_to_back) regression for every finalist.
  Cycle 29 (mk_r4 --r4c29; trees verified = exact transforms of their sources): otpm, hyym (22 s gate), rfx3 (rfx in
  c3 only), jc3 (jkdn + c3nd). chain189 (PID 16600, after chain188): battery dl2dn / held / c29, sdk_ex, rej4, vbroad.
  Candidate list lab/_chk/c29_cands.txt is read at run time (add cycle-28 winners before ~05:40). Next chain 190.
- 11-08 23:40 USER: the safety-net upload of my_agents/SUBMIT_r4_dl2dn.yaml went through and PASSED the server
  battery, 34-0-6, 102 pts (= the test upload, as expected). PC stays on and awake until 11-16 (chains safe).
- 11-09 00:00 USER CORRECTION: dl2dn is NOT the official submission; it remains the baseline + fallback candidate.
  Keep developing; replace it only when the evidence shows a reliable improvement (rule v2 + test 2), then the user
  submits the chosen file 11-16 ~22:50-23:30 (server battery ~5 min).
- 11-09 00:45 Cycle 28 VERDICT (728 g, paired vs dl2dn; xcand): rfx -0.087 [-0.19,+0.02] wins +24/-44 (cleanly
  post-merge: pass 1 changed 1 %; c1 -0.33 ROBUST, c2 -0.12, c3 +0.14 ++- = mx3h +0.39 / mx1t +0.06 / evo3 -0.05,
  in-sample-driven) REJECTED; its c3-only reuse c29_rfx3 stays in chain189 (expected ~+0.03 at best). rfx4 -0.242
  [-0.38,-0.11] +23/-81 REJECTED (refusing more often hurts more). ip6 -0.019 [-0.12,+0.08] +37/-41 (pass 1 changed
  80 %, net 0; c1 -0.20 ROBUST: the high-slow opening needs the 7 g pull) REJECTED, not reusable (doctrine is global).
  Lesson L7: head-on refusal is harmful outside c3 (gives the foe the nose in c1); keep the pass-2 refusal family to
  c3 only. No cycle-28 additions to lab/_chk/c29_cands.txt.
- 11-09 01:00 CI METHOD PINNED for rule v2 (before ANY vbroad / test-2 row exists; chain187 blind base rows started
  00:48, unread). Found: r3score prints a 90 % (5-95 %) opponent x seed bootstrap; every cycle 24-28 interval in this
  file and in chat was that 90 % interval (chat wrongly called it 95 %). No screening verdict changes at 95 %.
  Test 1 (dl2dn adoption, rule v1 = d > 0 only) used an iid game bootstrap (tscore). Calibration on the test-1
  b2b_gate part (1,344 g, one seed file = test-2 design), dl2dn - c14 d +0.060: iid 95 % [+0.000,+0.116] (ignores
  clustering by opponent / seed = overconfident); crossed opp x seed 95 % [-0.083,+0.205] (also resamples the CELL MIX,
  which the real format fixes: each cell once per pairing); crossed with seeds resampled within their cell 95 %
  [-0.022,+0.147]. PINNED: rule v2 "95 % CI" = lab/r2_tools/r3score.py --ci 0.95 --strat-cell (new flags; defaults
  unchanged so older outputs reproduce), 1,000 resamples, rng seed 1, on vbroad x vb8 (nomination; "pool" = the five
  sub-pools bf2_val / rf2_val / adv2_val / mut2_val / mx4) and on test2 x t2s8 (test 2). Power: on 1,344 g this needs
  d >~ +0.09 to clear; held changes are +0.04-0.07 -> dl2dn is likely retained unless a bigger gain appears or the
  samples grow (vbroad can grow by appending seeds, rows resume by hash; test-2 size is a schedule question for later).
- 11-09 02:30 DECK-SUICIDE BUG in c23_dl2dn (found by the report-only sdk_ex check, chain186: dl2dn 65/72, c14 72/72).
  dl2dn hits the hard deck at 11.8 s, before any pass, vs six different sample agents on c2 seed 2659011722 (start
  6,078 ft): 2 s extend, then the turn-around rolls inverted into a split-S (pitch -78, -5,000 ft), deck guard late.
  Opponent-independent. Sweep (64 fresh c2 / c3 seeds vs examples/starter, scratch): crashes at 6,010 / 6,078 / 6,106 ft,
  survives from 6,209 ft; c3 never; c14 (no delay) / dl1lo (1 s) never. c2 start altitude is uniform 6,000-9,000 ft ->
  ~5 % of c2 games (~1.3 % of all) are a certain loss vs ANY opponent. Also vs starter dl2dn often kills at 56-107 s
  where c14 kills at 27 s (the delay costs the pass-1 kill in c2 / low c3).
  L8 coverage: 2 seeds per cell never sample within-cell extremes. c2 start altitudes: vb8 6,993 / 8,476; t2s8 7,297 /
  7,599; v24s8 7,290 / 7,950; mx3e16 6,749-8,538 -> no screening, validation or test-2 pool could see this bug or a fix
  (identical games there). Training update: every finalist also gets an IC-extremes regression (cell x altitude /
  speed / rotation corners) before nomination; sdk_ex-style simple-opponent sanity checks stay mandatory.
  Fix c30_c2lo (mk_r4 --r4c30): the c2 delay is skipped when start altitude < 6,500 ft (one added low_altitude
  condition; c0 / c1 / c3 branches, doctrine and non-b2b tree identical). Check vs starter on the 64 sweep seeds:
  outside the slice 56 / 56 games identical; inside: both crashes -> wins, other slice kills 27 s (was 37-62 s).
  chain190 (PID 9248, after chain189): dl2dn / c30_c2lo on vbroad (150) x lab/_chk/c2lo12.txt (12 fresh c2 seeds <
  6,500 ft; 2 below 6,150) -> lab/results/c2lo.jsonl (~3,600 g).
  RULE QUESTION (for the user, not decided): a fix that changes only a known slice (P = 0.25 x 1/6 = 4.2 % of games,
  exact from the IC distribution) cannot move the vbroad / test-2 pooled d (identical games there). Proposal:
  admit it on stratified evidence = slice d with 95 % CI (r3score --ci 0.95 --strat-cell) lower > 0 on fresh
  opponents + verified identity outside the slice (overall d = 0.042 x slice d, CI lower > 0 iff the slice's is).
- 11-09 05:45 BROAD VALIDATION (chain188; vbroad 150 fresh opponents x vb8, both sides per cell, 1,200 paired g; CI =
  pinned r3score --ci 0.95 --strat-cell). Baseline c23_dl2dn: 2.572 pts/g, W 1,026 / 1,200 = 85.5 %, HP +57.7/g
  (bf2_val 97.6 %, rf2_val 92.7 %, adv2_val 94.8 %, mut2_val 78.9 %, mx4 64.1 % = our own lineage's mutants).
  c24_c3nd -0.023 [-0.073,+0.028] W 1,016 (-10) HP -3.9 (mx4 -0.132 [-0.28,+0.02], c3 -0.09) -> FAILS rule v2 (CI,
  W, HP). Its screening gain (+0.071, c3 +0.29) did NOT generalize: the c3 effect was pool-dependent (audit L4).
  c25_jkdn -0.007 [-0.045,+0.028] W 1,023 (-3) HP -0.6 -> FAILS (CI, W). c0 / c1 +0.03 (same sign as screening),
  c2 -0.08: the jink fired in pass 1 in 53 c2 games here (early_s = 60 gate) = the L3 leak again.
  L9: +0.04-0.07 screening gains on the cycle-24 pools (incl. pick-biased mx3h) vanish on fresh broad opponents ->
  held list emptied. A pass-1-gated jink (no c2, elapsed >= 22 s) is a hypothesis FROM vbroad, so it may only be
  validated on other fresh data (not vbroad). chain189 started 05:44 (battery first).
- 11-09 07:00 vbroad loss audit (dl2dn, 174 non-wins / 1,200): 109 vs mx4 (our lineage's mutants); vs the other
  four sub-pools dl2dn wins 92.7 %. Classes: later 51 % (mostly the pass-2 head-on), p1_aim 33 %; weakest cell c0
  (241 / 300). Pass-2 losses = pass-1 washes (median p1 damage edge 0 vs +37..+62 in wins) followed by a symmetric
  head-on nose race (entry ATA diff ~0) -> the lever is pass-1 damage, not pass-2 tricks (hyy / lyy / rfx / jink).
  cycle-29 regression checks done: lab battery 40-0-0 / 120 for all (= dl2dn; lab battery lacks red_rl, the only
  real-battery loss source), sdk_ex all = dl2dn 65 / 72 (all share the c2 deck crash).
  c31_jk22 (mk_r4 --r4c31) = c25_jkdn with the jink gated to elapsed >= 22 s (verified: ungated == jkdn). Derived
  from vbroad -> validated on a SECOND fresh pool only: lab/archetypes/vbroad2.txt (160: bf4_v / rf4_v / adv4_v /
  mut4_v new generator seeds 20261201-04, mx5 = mutate seed 1117 from mx5_par = mx4 parents + c29 / c30 variants;
  all load) x lab/_chk/vb2s8.txt (fresh, both sides / cell). chain191 (PID 10580, after chain190): dl2dn +
  lab/_chk/c31_cands.txt (read at run time; add cycle-29 survivors for a second confirmation). Next chain 192.
  IC-space sweep (scratch, 256 fresh seeds x starter / red_tracker_like, dl2dn) running for other opening bugs.
- 11-09 08:50 IC-space sweep (scratch: 256 fresh seeds, 64 / cell, x examples/starter + lab/reds/red_tracker_like,
  dl2dn, 512 g): 6 non-wins. The c2 deck suicide on 2 more fresh seeds (6,083 / 6,174 ft, both opponents, 11.7-12.3 s)
  -> highest crash 6,174, lowest survival 6,209: c30's 6,500 ft gate keeps ~330 ft margin; 2 / 64 c2 seeds = 3 %.
  One c0 hard-deck loss vs starter at 49.7 s (we were ahead, foe 5 HP) and one c0 loss vs tracker at 101 s; no other
  opening bug. Elimination speed: vs these simple foes dl2dn often kills only after 60 s (cone 10 -> 20 deg): starter
  c1 64 / 64 kills > 60 s (median 73 s), c2 median 66 s; tracker c0 71 s, c2 63 s -> pass-1 / early gunnery inside the
  10-deg cone is the weak spot (same lever as the vbroad loss audit).
- 11-09 08:50 lab/r2_tools/rulev2.py = rule v2 applied mechanically (stages nominate = vbroad, nominate2 = vbroad2 for
  vbroad-derived ideas, test2), on r3score.boot_means / interval (bootstrap extracted from r3score; outputs verified
  identical). Smoke test reproduces the vbroad verdicts (c3nd, jkdn FAIL).
- 11-09 08:55 QUEUE RE-ORDERED (user asked for the c30 result): chains 189 / 190 / 191 killed (cycle 29 vbroad at
  1,464 / 4,800; league repairs the truncated last record, rows resume by hash) and replaced by chain192 (PID 1264):
  1 c30_c2lo slice (vbroad x c2lo12, ~3.75 h, ~12:40) -> r4c30.done; 2 cycle 29 vbroad resume (~3.75 h) ->
  r4c29.done; 3 cycle-29 candidates passing rulev2 nominate are appended to lab/_chk/c31_cands.txt automatically,
  then vbroad2 x vb2s8 (dl2dn + c31_cands) -> r4vb2.done. Next chain 193.
- 11-09 09:30 pass-1 level head-on audit (vbroad dl2dn, |dalt| < 1,000 ft at pass 1 = 387 g, W 76 %): the coin
  flips are level games with an EVEN pass-1 trade (129 g, W 57 %) and 95 of those 129 are vs mx4 (own-lineage
  mutants, symmetric head-on) -> mirror chaos, not a lever vs the other pools (34 g). Deeper turn-in aims were
  already tested and lose (cycle 3: the aim offset becomes an ATA plateau at short range; L5). Not pursued.
- 11-09 09:40 DECK-LOSS TRACES (scratch trace1.py / acmidump.py / decknodes.py): every dl2dn hard-deck loss after the
  opening (vbroad 5: c3 x4 from both c3 seeds of vb8 = 6,272 / 6,300 ft starts, c2 x1; sdk_ex 1: c0 vs red_basic at
  50 s; foe already at 5-47 HP in 5 of 6 = winning games thrown away) starts the same way: press_always /
  one_circle_slow rolls inverted (roll 135-165) and pulls toward a foe BELOW at 3,700-4,100 ft -> pitch -50..-66 in
  ~2 s. Then neither recovery works: recover_deck_stab (mode stable, foe >= 1,000 ft below) PUSHES -1.8..-2.6 g for
  its whole 3 s commit (4 of 6: the stable law pitches toward the aim point without rolling upright), the turning
  recover_hard_deck rolls while pulling (2 of 6 = the c12 crash of cycle 13). Root cause = the nose-low pull near
  the deck. c3nd on these low c3 starts (vbroad c3 = both low) is -0.09 -> the 2 s delay is not the cause.
- Cycle 32 (mk_r4 --r4c32, one change on c23_dl2dn, b2b cell branches only; verified: dl2dn + exactly 4 low_level
  nodes, non-b2b part identical): low_level(floor, alt) = below `floor` with the foe >= 500 ft below, turn toward it
  with the aim at the ABSOLUTE altitude `alt` (level-off), inserted before one_circle_slow / press_always (gun_track,
  head-on, chase nodes keep priority). c32_ll45 (4,500 / 4,500), c32_ll40 (4,000 / 4,000). Probe (scratch probe.py)
  on the 6 crash games: both 6 / 6 W (dl2dn 0 / 6). Screen chain193 (PID 10204, parallel to chain192, no mutex:
  separate file) vbroad x vb8 -> lab/results/c32vb.jsonl (dl2dn rows copied from vbroad.jsonl) -> r4c32.done.
  Hypothesis from vbroad deck losses -> the pick is validated on vbroad2 (append ONE to lab/_chk/c31_cands.txt
  before chain192 step 3), plus sdk_ex / IC-sweep / battery regressions. Next chain 194.
- 11-09 10:00 c2 cluster: seed 1284918342 (c2, 6,993 ft) = 18 of 112 non-mirror non-wins (14 p1_aim) vs 2 / 112 on
  the 8,476 ft c2 seed; dl2dn's median pass-1 altitude in c2 is 2,536 / 3,526 ft (the post-delay split-S drops
  ~4,500 ft; deck guards then fire around pass 1, entry ATA 12.9 vs 5.6). Cycle 33 (mk_r4 --r4c33: c33_lv2 / lv3 =
  level-ish turn-around, aim at absolute 7,500 ft in c2 / c3; verified one node in one cell) DROPPED BEFORE ANY BATCH:
  trace vs rf_19 on that seed flies the identical over-the-top as press_always -> with the foe ~dead astern (ATA
  ~166) the turn plane is set by which side of the body the aim point sits on (above -> loop, below -> split-S); a
  level turn-around cannot be expressed with a pure aim point there. turn_level / turn_down also re-fire after the
  merge (first 30 s, nose_far 45) -> any future turn-around node needs a first-merge latch. Fresh low-cell seed panel
  lab/_chk/lc12*.txt (6 c2 + 6 c3, 6.0-8.6 kft, unseen) kept for c30 / c32 checks. Next chain 194.
- 11-09 10:15 USER DECISION: bug fixes may be ADMITTED ON SLICE EVIDENCE ("Yes, slice evidence"). RULE v2s, locked
  now, before any c30 / c32 score is read (results so far: none; the c32 probe on the 6 diagnosis games does not
  count). A fix X (one change on base B) is admitted iff ALL hold:
  (a) mechanism: a traced, reproducible failure; the fix's trigger stated in tree terms (c30: c2 start < 6,500 ft;
      c32: below 4,000 / 4,500 ft with the foe >= 500 ft below).
  (b) slice: seeds that exercise the trigger and were NOT used in the diagnosis x a broad opponent pool: paired d
      95 % CI lower > 0 (r3score bootstrap, --ci 0.95 --strat-cell, 1,000 resamples, rng 1), W not lower, HP diff/g
      >= -2. c30 slice = vbroad x lab/_chk/c2lo12 (running). c32 slice = vbroad x lab/_chk/lc12 (12 fresh c2 / c3
      seeds, 6.0-8.6 kft) for the ONE variant picked on the vbroad screen (pick = higher pooled d on c32vb.jsonl,
      ties -> ll40, the smaller intervention).
  (c) outside the slice: (c1) a fix that is identical by construction outside its trigger (c30) must show it:
      every non-trigger paired game identical (tag, time, HP) on sdk_ex x sx8; (c2) a fix that also touches other
      games (c32) must be non-inferior on a FRESH broad pool (vbroad2 x vb2s8): pooled d >= 0 AND 95 % CI lower
      >= -0.03 pts/g, every sub-pool d >= -0.15, every cell d >= -0.25.
  (d) regressions: sdk_ex net wins lost <= 0; non-b2b part of the tree identical to B (battery unaffected).
  Bundle of admitted fixes (dl2dn + c30 + c32 pick): must reproduce each fix's slice gain (re-run on both slices,
  d CI lower > 0 each), be non-inferior on vbroad2 as in (c2), and pass TEST 2 in non-inferiority form (d >= 0,
  CI lower >= -0.03, W not lower, HP >= -2, every cell >= -0.25, sdk_ex net wins lost <= 0). Non-fix improvement
  candidates still need rule v2. Inconclusive -> dl2dn.
- 11-09 10:40 v2s pipeline queued: chain194 (PID 10012) c30 / c32_ll40 / ll45 on sdk_ex x sx8 (checks (c1) identity
  outside the trigger, (d) net wins lost); chain195 (PID 2140, waits r4c32.done) = lab/r2_tools/c32pick.py pick ->
  mk_r4 --r4c34 <pick> (bundle c34_fix40 / fix45 = dl2dn + c30 gate + low_level; verified: cells == c32 pick, c2 + the
  6,500 ft gate, rest == dl2dn) -> appends c32_<pick> + c34_fix<ft> to lab/_chk/c31_cands.txt (vbroad2 in chain192
  step 3; stops if chain192 is already past step 2) -> c32 slice vbroad x lc12 (dl2dn / pick / bundle) ->
  lab/results/lc12.jsonl -> after r4c30.done: bundle on vbroad x c2lo12 -> r4c34s.done. Next chain 196.
- 11-09 12:05 INTERIM (no verdict; decisions use the full pre-registered sets): sdk_ex complete for c30 / ll40 -
  c30 71 / 72 vs dl2dn 65 (+6 / -0, the 6 c2 crash games), v2s (c1) 63 / 63 non-trigger games identical, (d) net
  wins lost -6 -> PASS; ll40 66 / 72 (+1 / -0 = the c0 red_basic crash), 4 games changed, net -1 -> PASS (d).
  c32 vbroad screen complete for ll40 (1,198 paired): d +0.020, W 1,032 vs 1,024 (+28 / -20), HP +0.7, deck losses
  2 vs 5, cells c0 0.00 / c1 -0.02 / c2 +0.07 / c3 +0.03 (in-sample for the 5 diagnosis games). ll45 started.
  c2lo12 slice: dl2dn half 1,528 / 1,800: W 77 %; starts 6,105-6,156 ft W 43-46 % (60-67 of 127 deck losses
  each), 6,262+ ft W 85-91 %. c30 half not played yet.
- 11-09 12:20 chain194 done (sdk_ex x sx8, v2s (c1) / (d)): c30 71 / 72 (+6 / -0), 63 / 63 non-trigger identical ->
  PASS; c32_ll40 66 / 72 (+1 / -0, 4 changed) PASS (d); c32_ll45 66 / 72 (+1 / -0, 5 changed) PASS (d).
- 11-09 13:55 USER: "Do everything you can to create the best agent that can win round 4". QUEUE RE-ORDERED: chain192
  killed mid c30 slice (rows resume) -> chain196 (PID 2024, lab mutex): 1 c30 slice resume -> r4c30.done; 2 wait for
  chain195's pick; 3 vbroad2 x vb2s8 (dl2dn + c31_jk22 + c32_<pick> + c34_fix<ft>) -> r4vb2.done; 4 BUG HUNT: dl2dn +
  bundle on lab/archetypes/bh8.txt (strongest vbroad foe(s) per sub-pool: rf_14 / rf_24 / mut_03 / mut_11 / adv_02 /
  bf_34 / mx_37 / mx_21) x lab/_chk/bh192.txt (random 20261109, 48 / cell, both sides / cell, unseen) ->
  lab/results/bh.jsonl -> r4bh.done (cluster losses by seed -> IC-dependent deterministic failures); 5 cycle 29 last
  (expected ~0) -> r4c29.done, survivors -> lab/_chk/c29_surv.txt. chain195 (PID 2140) unchanged. Next chain 197.
- 11-09 14:10 Cycle 35 (mk_r4 --r4c35, verified: only the c2 branch differs = dl2dn minus b2b_delay): c35_c2nd = no
  extend-first delay in start cell c2 at all (no threshold). Source: c30 slice INTERIM (276 g, first 23 opponents):
  c30 276 / 276 W vs dl2dn 252, also on the NON-crash starts 6,262-6,476 ft (dl2dn ~88 %, HP +20..+39 / g for c30) ->
  the post-delay split-S hurts the whole low cell, not only below 6,150 ft. (Seen while checking: the test-2 c2 seeds
  start at 7,297 / 7,599 ft -> c30 is identical on test 2; NOT used for any design choice - c35 has no threshold.)
  RULE (locked now, v2s for a cell-confined change): (b) slice = lab/_chk/c2u12.txt (12 fresh c2 seeds, random
  77001109, not chosen by altitude, 6,054-8,881 ft) x vbroad2 (160 fresh opponents): paired d 95 % CI lower > 0, W not
  lower, HP >= -2; (b') c35 REPLACES c30 in the bundle only if the same holds on the c2u12 seeds >= 6,500 ft alone
  (where c30 == dl2dn), else c30 stays; (c1) every non-c2 sdk_ex game identical to dl2dn; (d) sdk_ex net wins lost
  <= 0. chain197 (parallel, no mutex): sdk_ex x sx8 (c35) -> c2u12 x vbroad2 (dl2dn, c35) -> lab/results/c2u.jsonl
  -> r4c35.done. Next chain 198.
- 11-09 14:56 REBOOT killed chains 193 / 195 / 196 / 197 (c32vb 3,454 / 3,600, c2lo 2,675, c2u 373 rows). 15:05
  relaunched detached (rows resume by hash): chain193 PID 1688, chain196 PID 12748, chain197 PID 16648, chain195
  PID 12672. User 11-09 brief (same loop, >90 % W target, freeze 11-16 21:00). Next chain 198.
- 11-13 19:30 RESULTS (all chains finished 11-10 14:02; nothing ran 11-10..11-13). Scorer lab/r2_tools/v2s.py (paired,
  pinned 95 % CI). Verdicts under the locked rules:
  * c29 (vbroad nominate): hyym +0.035 [-0.007,+0.082] W 1,040 vs 1,026; otpm -0.014; rfx3 -0.018; jc3 -0.066 -> all FAIL.
  * c31_jk22 (vbroad2 nominate2): +0.016 [-0.007,+0.040], W 1,058 vs 1,051 (+10 / -3), 1,210 / 1,280 identical -> FAIL.
  * c32 pick = ll45 (c32vb +0.022 [-0.033,+0.072]; ll40 +0.020). Slice lc12 ll45 +0.003 [-0.069,+0.070] -> FAIL (b);
    vbroad2 -0.014 [-0.066,+0.038] -> FAIL (c2). c32 REJECTED; bundle c34_fix45 (vbroad2 == ll45) REJECTED.
  * c30_c2lo slice (vbroad x c2lo12, 1,800 paired): +0.230 [-0.109,+0.632], W 1,493 vs 1,358, HP +21.4 -> FAILS (b)
    (CI). Per seed: the 3 crash seeds (6,105 / 6,111 / 6,156 ft; dl2dn deck losses 67-73 / 150) +1.24..+1.29 on EVERY
    sub-pool; the 9 seeds 6,262-6,476 ft -0.02..-0.30 (mean -0.12; mx4 -0.66, bf2 +0.23, others ~0). The test was
    underpowered for a seed-concentrated effect (12 seeds, 3 crash).
  * c35_c2nd slice (c2u12 x vbroad2, 1,920): +0.311 [-0.066,+0.699] -> FAILS (b); the 9 seeds >= 6,500 ft mean ~-0.05
    -> (b') fails too. REJECTED.
  * Crash map (all dl2dn c2 rows, env 2d4cd...): early (< 20 s) deck losses 522 / 1,113 games on starts 6,000-6,250
    ft (every seed <= 6,166 ft crashes ~half its games), 0 early deck losses in 3,019 games >= 6,262 ft. c30 below
    6,250: 8 / 459 deck losses, none early. => the c2 crash band ~6,000-6,200 ft (~1.7 % of all games, ~half lost).
  * bug hunt bh (8 strongest vbroad foes x bh192): dl2dn 1,151 / 1,536; c34_fix45 +0.023 [-0.070,+0.116]; worst
    seeds = c0 (pass-2 mirror head-on) and the c2 crash band (6,048 / 6,141 / 6,150 ft: 4 / 8 deck). No new IC bug.
  * vbroad2 loss audit (dl2dn, 207 L): c0 89 L (later 50 = pass-2 head-on after an EVEN pass 1, ~58 HP each, mostly
    vs mx5 mirrors: our pass-2 ATA min 5.7-7 vs foe 4.8-5.3); c2 deck 6.
- 11-13 19:45 PRE-REGISTRATION (cycle 36 + final selection), written before any cycle-36 row exists:
  (1) c30 REPLICATION (declared as such): powered slice lab/_chk/c2lo36.txt = 36 fresh c2 seeds with start < 6,500 ft
      (natural uniform altitudes, random 20261113, none within +-4 of a lab seed) x lab/archetypes/vb3_40.txt (40
      opponents drawn at random from the NEW pool vbroad3, never used before) -> lab/results/c2lo36.jsonl, dl2dn vs
      c30_c2lo (the 11-09 build, 6,500 ft gate NOT re-tuned). Admit c30 iff v2s (b): d 95 % CI lower > 0, W not lower,
      HP >= -2 ((c1) / (d) already PASS on sdk_ex). Else the fix base stays dl2dn.
  (2) c36_hj = c30_c2lo + c29_hyym (post-merge high yo-yo, elapsed >= 22 s) + c31_jk22 (post-pass-1 head-on jink).
      Hypothesis: two small, disjoint post-merge positives (yo-yo: mid-turn, not head-on; jink: head-on with our nose
      out of the cone) add up. Validation = rule v2 nominate on FRESH lab/archetypes/vbroad3.txt (bf5_v / rf5_v /
      adv5_v / mut5_v, new generator seeds 20261301-04, + mx6 = mutate seed 1121 from mx6_par = mx5_par + c29_hyym,
      c30_c2lo, c31_jk22, c32_ll45, c35_c2nd) x lab/_chk/vb3s16.txt (16 fresh seeds, 4 / cell, 2 per side), vs
      dl2dn: pooled d 95 % CI lower > 0, W >= base, HP >= -2, every sub-pool d >= -0.15; plus sdk_ex net wins lost
      <= 0 and lab battery not worse than dl2dn (pm_yoyo / jink also edit the non-b2b tree).
  (3) FINAL (name by 11-16 18:00): c36_hj if (2) passes -> TEST 2 under rule v2 (d > 0, CI lower > 0, W not lower,
      HP >= -2, every cell >= -0.25, sdk_ex net wins lost <= 2); test-2 fail -> next line. Else c30_c2lo if (1) passes
      -> test 2 non-inferiority form (it is identical to dl2dn on the test-2 seeds by construction: c2 starts 7,297 /
      7,599 ft) + IC-extremes panel (no net wins lost vs dl2dn). Else c23_dl2dn (validated fallback, battery passed).
      Validation runs use league --fast (results identical, no pass scan).
- 11-13 20:05 AMENDMENT (before any cycle-36/37 row): mk_r4 already held an UNLOGGED cycle 36 from the 11-09 session
  (gen_r4c36 = c36_tdo: c0 b2b_turn_down latched off at the first merge, range < 3,000 ft; traced on 8 dl2dn c0
  losses vs non-mirror vbroad foes: turn_down re-fires after pass 1 for 7.7-10.9 s, dives 3,000-4,400 ft -> we are
  the fast jet at pass 2, deaths 29-35 s; never generated or run). The bundle above is renamed c37_hj
  (mk_r4 --r4c37; verified: c37 = c29_hyym nodes + c31_jk22 nodes + c30 gate, doctrine equal). c36_tdo changes c0
  games only (verified: dl2dn + 1 latch) -> judged as a cell-confined fix (v2s, c35 precedent): (b) slice = vbroad3
  x lab/_chk/vb3c0_12.txt (4 vb3s16 c0 seeds + 8 fresh, random 20261114): d 95 % CI lower > 0, W not lower,
  HP >= -2; (c1) every non-c0 sdk_ex game identical to dl2dn; (d) sdk_ex net wins lost <= 0. Mechanism (a): traced
  re-fire (lab/R4_PLAN L3 leak class). vbroad3 = 166 opponents (mx6 has 54 = 27 parents x 2). c37 nominate is scored
  WITHOUT c2 starts < 6,500 ft (vb3s16 seed 3249066, 6,154 ft = the c30 fix's slice, judged by (1)), on 15 seeds.
  If both c36 and c37 pass: c38 = c37 + tdo is the test-2 candidate (bundle; test 2 rule v2 full form); one passes ->
  that one (c36 alone = fix -> non-inferiority test 2, with c30 if (1) passes).
- 11-13 20:40 FINAL PIPELINE pre-registered + automated (no row of cycles 36 / 37 / c30-replication read yet):
  variants generated in advance (mk_r4 --r4c38; part-identity verified): c37n_hj (hj without the c30 gate), c38_hjt
  (c37_hj + tdo), c38n_hjt (c37n + tdo), c39_fx (c30 + tdo). lab/r2_tools/r4final.py applies A / B / C and picks:
  B&C -> c38_hjt (A) / c38n_hjt (not A), full test 2; C -> c37_hj / c37n_hj, full; B -> c39_fx / c36_tdo,
  non-inferiority test 2 (test2ni); A only -> c30_c2lo (identical to dl2dn on test 2: no run); none -> dl2dn.
  Fallback = c30_c2lo if A else dl2dn. Every pick also needs the IC-extremes panel (lab/_chk/icx16 = per cell the 4
  alt x speed corners, sdk_ex opponents, both sides): net wins lost vs dl2dn <= 0; a failing fallback -> dl2dn.
  chain199 (PID see log) waits for chain198, runs select + sdk_ex + IC panel, then WAITS until 11-16 17:00 KST (or
  lab/results/r4final.go) for test 2 so development can continue; then test 2 (one shot) -> my_agents/
  SUBMIT_r4_final.yaml + lab/results/r4final.log / r4final.done. A later, better candidate may replace the
  primary only by a new pre-registered entry here BEFORE 17:00 (edit r4final_state.json primary/mode).
- 11-13 23:10 RESULT B (c36_tdo c0 slice, vbroad3 x vb3c0_12, league --fast, 0 error rows): n 1992 d +0.173
  95 % CI [+0.034, +0.318], W 1701 vs 1587 (+230 / -116), HP +3.9/g, sdk_ex non-c0 identical 54/54, sdk_ex net
  wins lost -1 -> B PASS (pre-registered v2s rule). Per pool (not part of rule B, reported for the record):
  mx6 +0.620 [+0.267, +0.985] W 457/323; bf5_v -0.007; adv5_v -0.021; mut5_v +0.000; rf5_v -0.113 [-0.326, +0.067]
  W 396/413 HP -6.8. CAVEAT (hypothesis, not tested): the gain is all mirror-lineage mx6 (the c0 pass-2 head-on
  class it was built for); real-family rf5_v leans negative (CI spans 0). Median win time 58 s vs 38 s (wins come
  later: third priority). Final guard = test 2 (non-inferiority or full form, per select). chain198 step 3
  (c37 vbroad3 x vb3s16, 4,648 games) running at ~15 games/min.
- 11-13 23:50 CYCLE 40 PRE-REGISTRATION (before any vbroad4 row; nothing below has been played on vbroad4 / vb4c0_16).
  Diagnosis (traces, dl2dn c0, vbroad3 x vb3c0_12, in-sample): the post-merge turn_down re-fire that c36_tdo removes
  WINS when we leave pass 1 slower than the foe (rf_35 1888007888 335 vs 383 kt: foe climbs to 15,200 ft and slows to
  211 kt, we turn inside it, foe ATA 71 vs ours 43 at 30 s; rf_06 2520938644 340 vs 375 kt) and LOSES when we are
  already far faster (mx_03 2520938644 478 vs 347 kt: dive to 6,000 ft at 480 kt, wide turn, foe nose-on at 28 s).
  c40_tdv = c36_tdo + the re-fire kept while foe_faster(-30) (we are < 30 kt faster; pm_yoyo's 30 kt, not tuned);
  one node after the tdo node in c0 (mk_r4 --r4c40; diff verified: c0 only, +1 node). Variants c41_hjv (= c38_hjt
  with tdv), c41n_hjv (= c38n_hjt), c41_fxv (= c39_fx), each differing from its tdo twin in c0 only (verified).
  In-sample smoke (the 4 traced opponents x 4 vb3c0 seeds, NOT evidence): dl2dn 8/16, c36_tdo 8/16, c40_tdv 12/16.
  Fresh data: lab/archetypes/vbroad4.txt = 166 new opponents (bf6_v / rf6_v / adv6_v / mut6_v, generator seeds
  20261401-04, + mx7 = mutate seed 1131 --per 2 from mx6_par; lab/r2_tools/mk_vb4.py asserts no hash duplicates) x
  lab/_chk/vb4c0_16.txt (16 fresh c0 seeds, random 20261115, side by index parity), league --fast, for c23_dl2dn,
  c36_tdo, c40_tdv; + sdk_ex x sx8 for c40_tdv. T = c36_tdo vs dl2dn, V = c40_tdv vs dl2dn (pinned bootstrap, v2s).
  RULE (r4final.py tdv): ADOPT c40 in the B role (c36_tdo -> c40_tdv, c38_hjt -> c41_hjv, c38n_hjt -> c41n_hjv,
  c39_fx -> c41_fxv; mode unchanged) iff V: 95 % CI lower > 0, W not lower, HP >= -2, sdk_ex non-c0 games identical,
  sdk_ex net wins lost <= 0, AND d_V >= d_T. If not adopted: B REPLICATION - B stands if d_T > 0, else B is revoked
  and the selection is re-applied with B = False (A / C unchanged). Needs >= 2,600 pairs each, else no change.
  Applied only before 11-16 17:00 (or r4final.go); later = no change. Then sdk_ex + IC-panel rows for the new primary.
  PIPELINE FIX: chain199 caches primary / mode at select time, so the 20:40 note "edit r4final_state.json" would not
  have taken effect. chain199 (still waiting for r4c36.done, nothing run) is replaced by chain200 = same steps, but
  re-reads the state at go-time and resumes sdk_ex / IC rows for the current primary / fallback before the IC check.
  chain201 = cycle 40 (after chain200's select + sdk_ex + IC step, marker r4final_sel.done).
- 11-14 00:05 launched (detached): chain199 (PID 8716, had run nothing) stopped; chain200 (PID 16376) = final
  pipeline with go-time state re-read; chain201 (PID 9652) = cycle 40 after r4final_sel.done. chain198 (PID 8096)
  still on step 3. r4final.py tdv branches unit-tested on synthetic pairs (adopt / keep tdo / revoke -> correct).
  Expected: r4c36.done ~11-14 12:00, select + IC ~13:00, cycle 40 (7,968 games) ~11-14 23:00.
- 11-14 05:40 RESULT C (provisional: battery still running): c37_hj vs dl2dn on vbroad3 x vb3s15 (0 error rows):
  n 2490 d +0.046 95 % CI [+0.011, +0.083], W 2105 vs 2067 (+63 / -25), HP +0.8/g, identical 1478; cells c0 +0.029
  c1 +0.099 c2 +0.000 c3 +0.045; pools adv5_v -0.025 bf5_v -0.011 mut5_v +0.087 mx6 +0.123 rf5_v +0.017 (worst
  >= -0.15); sdk_ex net wins lost -6 -> every nominate check PASS except the lab battery (pending, dl2dn = 120).
  Side note (excluded slice, out-of-sample for the c30 gate): vb3s16 c2 seed 3249066 (6,154 ft): dl2dn W 51 %
  (1.52 pts/g) vs c37_hj W 89 % (2.66 pts/g) on 166 fresh opponents. dl2dn baseline profile on vbroad3 (3,984 g):
  W 80.4 %, c0 79.7 / c1 86.4 / c2 71.4 / c3 85.8 %; by pool adv 94.3, bf 95.8, rf 94.4, mut 76.8, mx6 55.8 %.
- 11-14 05:45 ENGINE SWITCH (user pasted the 11-12 notice: from qualifier ROUND 4 every game, training-centre
  battery included, runs with Earth rotation OFF, SDK v3.13.0, engine d925627b; deadline unchanged; back_to_back
  rules unchanged - the 4-scenario format / timed WEZ everywhere is for the finals league from 11-18). Every R4 row
  so far is v3.11.0 (rotation on, env 2d4cd1879387a28c). Notice: re-running flips ~13 % of close games, b2b side-swap
  asymmetry 17.8 % -> 2.7 %, agent ranking kept (rho 0.99). Done: v3.11 verdicts snapshotted (lab/results/
  r4_v311_snapshot.txt: A partial n 581 d +0.286 [-0.093,+0.707] FAIL-incomplete; B PASS; C PASS except battery not
  yet run); chains 198 / 200 / 201 stopped (c30r at 2,000 / 2,880, no select ran); repo upgraded from the user's
  D:\ai-combat-sdk2-v3.13.0 (25 .pyd, jsbsim_data/earth_no_rotation.xml + SOURCE.md, RULEBOOK, ACMI_MESSAGES,
  README, metadata, starter_pack/02; kept .gitignore + starter_pack/10): every engine file byte-identical to the SDK.
  New env c7f2f552dbe1c590; wez_profile 'timed' for all five scenarios; 13 R4 policies load; 24-game smoke run
  twice = identical (deterministic). freshrows / battcheck reject other-engine rows / batteries, so no scorer can mix
  engines (verified: B on the new engine = 'no rows', old dl2dn battery = stale). r4final verdict_C now reads the
  battery through battcheck.rows (engine-checked); old file kept as b340d_c23_dl2dn_v311.json.bak.
  RE-PLAN (pre-registered, before any v3.13.0 row of these sets): the SAME rules (A / B / C 11-13 19:45-20:40,
  cycle 40 23:50, test 2) are applied to v3.13.0 rows only = the competition engine; v3.11 verdicts are record only.
  chain202 (mutex): sdk_ex x sx8 for dl2dn / c30_c2lo / c36_tdo / c37_hj / c40_tdv; B vbroad3 x vb3c0_12 (dl2dn,
  c36_tdo); C vbroad3 x vb3s16 (dl2dn, c37_hj); A vb3_40 x c2lo36 (dl2dn, c30_c2lo); lab battery c37_hj + c23_dl2dn;
  test-2 BASE rows for dl2dn (test2 x t2s8, blind, not read) -> marker r4v313_dev.done. chain200 (edited: waits for
  r4v313_dev.done; its test-2 run also lists dl2dn so missing base rows can never empty the pairing) and chain201
  (cycle 40, unchanged) follow. GO-TIME MOVED EARLIER: chain201 writes lab/results/r4final.go when cycle 40 is done
  (est. 11-15 ~08:00), so the one-shot test 2 runs ~1.5 days before the 11-16 21:00 freeze (11-09 reboot killed 4
  chains: margin). No new candidate after that; remaining time = checks of the pick only.
- 11-14 05:47 launched (detached, v3.13.0): chain202 (PID 13888), chain200 (PID 14516, waits r4v313_dev.done),
  chain201 (PID 1384, waits r4final_sel.done, writes r4final.go at the end). Pre-flight: lab battery dl2dn on v3.13.0
  = 120 pts 40-0-0, every game the same tag as v3.11 (arena / battery / battcheck work on the new engine).
  Estimates: chain202 ~21:00 11-14, select + IC ~22:00, cycle 40 ~07:00 11-15, test 2 + finalize ~09:00 11-15.
- 11-14 05:55 AMENDMENT (before any v3.13.0 decision row was read; only the dl2dn lab battery pre-flight, 120, was
  seen): FINAL LADDER step 2. Reason: if A/B and C all pass, only the full bundle meets test 2 (full form, CI lower
  > 0); on v3.11 the hj / tdo gains sat in the mirror-lineage pools (mx6 / mut5_v) while test 2 is mutants of the
  non-lineage gate archetypes, so the bundle can fail on power and the validated c0 fix (B) would never get its own
  non-inferiority test. Rule: mode full + B passed -> state 'fx' = c39_fx (A) / c36_tdo (not A) (cycle 40 maps it to
  c41_fxv / c40_tdv with the primary); if the primary fails the IC panel or test 2, fx gets the IC panel + test 2
  non-inferiority form (test2ni: d >= 0, CI lower >= -0.03, W not lower, HP >= -2, every cell >= -0.25, sdk_ex net
  wins lost <= 0) on the same test-2 games; pass -> pick fx, else the fallback as before. Two looks at test 2 at
  most (bundle superiority, then fix non-inferiority). r4final.py choose() / tdv() / get, chain200 go-phase edited;
  chain200 (idle, waiting for r4v313_dev.done) restarted.
- 11-14 06:02 POST-SELECTION CHECK pre-registered (before any vbroad5 row; the sets are new): lab/archetypes/vbroad5.txt
  = 166 fresh opponents (bf7_v / rf7_v / adv7_v / mut7_v, generator seeds 20261501-04, + mx8 = mutate seed 1141
  --per 2 from mx6_par; mk_vb5.py asserts no hash duplicates) x lab/_chk/vb5s16.txt (4 fresh seeds per cell, random
  20261116, natural altitudes - one c2 start at 6,117 ft - 2 blue / 2 red per cell). chain203 waits for
  r4final.done, plays dl2dn + the final pick (league --fast, v3.13.0), reports v2s per cell / pool and runs
  r4final.py psc: MEASUREMENT for the report (verified W rate on data no decision touched) + ONE GUARD: if the pick's
  d vs dl2dn has 95 % CI upper < 0 (clearly worse on fresh data) -> SUBMIT_r4_final.yaml reverts to dl2dn. Not a
  selection step (no candidate can enter). If the pick is dl2dn the run still measures dl2dn.
- 11-14 09:10 RESULT B on v3.13.0 (deciding; v3.11 record only): c36_tdo vs dl2dn, vbroad3 x vb3c0_12, n 1992,
  d +0.203 [+0.063, +0.352], W 1721 vs 1582 (+252 / -113), HP +4.2/g, sdk_ex non-c0 identical 54/54, sdk_ex net wins
  lost -1 -> PASS (v3.11 was d +0.173 [+0.034, +0.318]). Pools: adv5_v -0.056, bf5_v -0.014, mut5_v +0.172,
  mx6 +0.696, rf5_v -0.132 -> gain again sits in the lineage pools (mx6); non-lineage pools slightly negative. Win
  time median 57 vs 38 s (tdo wins later). chain202 now on step 3 (C).
- 11-14 09:40 NEW-ENGINE LOSS DIAGNOSIS (dl2dn, v3.13.0 rows so far: sdk_ex 72 + vbroad3 c0 996 + vb3s16 non-c0
  ~130) -> NO CYCLE 42. (1) Same-key flips v3.11 -> v3.13 balanced: L->W 30, W->L 30 (+8 W->D, 8 L->D), so the
  loss profile is the old one. (2) sdk_ex: 6 of dl2dn's 7 losses = ONE c2 start (s2659011722, 6,078 ft) hard-deck
  at 12 s vs 6 / 9 opponents; c30_c2lo / c37_hj win all 6 (= A's mechanism, judged by A). (3) vbroad3 c0: 302 of 417
  non-wins vs mx6 (own-lineage mutants, W 50 %, ~symmetric mirror games); non-lineage pools W 94-97 %. (4) v3.11
  vb3s16 by cell (dl2dn / c37_hj W): c0 80 / 81 %, c1 86 / 90 %, c2 71 / 81 % (incl. the 6,154 ft crash seed),
  c3 86 / 87 %; c2 non-crash losses = first-merge kills < 60 s, spread over 3 seeds, mostly mx6 / mut5_v; the c2
  levers were mined (c32 low_level, c35 no-delay rejected). (5) c36_tdo changes 1,452 / 1,469 both-win c0 games:
  +9.1 s slower (median 39 -> 56 s) but HP +2.8 / g; per the priority order (W > HP > speed) not a defect; noted
  for the live-final faster-win tiebreak. Reason for no cycle 42: no traced, unmined mechanism; CPU booked until
  the post-selection check (~11-15 15:00); a new candidate would need a third fresh test after the one-shot test 2.
  Remaining time after the check = report + Codex review + commit.
- 11-14 15:20 AUDIT (workflow wf_d7e3c0fa; rule-fidelity finder done, the other finders stalled at 11:12 and the run
  was stopped at 15:30; results in the session scratchpad wf42/). Bug fixes only, no rule changed:
  (1) chain203.ps1:15: a one-candidate list (pick = dl2dn) became a scalar string and PS 5.1 splatted it per
  character -> league crash, no dl2dn measurement. Wrapped in @( ... ); chain203 restarted (idle, new PID 4712).
  Same pattern in chain200:25 / chain201:30 is harmless (only mode none) - left as is (chains running).
  (2) r4final.py psc: pair minimum 5000 was unreachable (166 x 16 = 2,656) -> 2600 (= cycle 40's minimum).
  (3) verdict_A now re-checks (c1) non-trigger games identical + (d) net wins lost <= 0 on v3.13 sdk_ex rows (the
  11-13 19:45 PASS was v3.11 = record only): now 63/63, -6 -> PASS. Trigger = c2 start < 6,500 ft (IC).
  (4) verdict_A/B/C: complete-set check (pairs == opponents x seeds: 1,440 / 1,992 / 2,490); a short set FAILs
  (= "inconclusive -> dl2dn"). B and C are complete now.
  (5) finalize writes SUBMIT_r4_final.yaml before touching the state file (a missing / broken state no longer
  blocks the dl2dn fallback file).
- 11-14 15:25 RESULT C on v3.13.0 (deciding; chain202 step 3 complete, 2,490 / 2,490 pairs): c37_hj vs dl2dn,
  vbroad3 x vb3s15, d +0.028 [-0.006, +0.062], W 2079 vs 2056, HP +0.2/g, sub-pools adv5_v +0.000 / bf5_v -0.011 /
  mut5_v +0.037 / mx6 +0.086 / rf5_v -0.006, sdk_ex net wins lost -6 -> FAIL (CI lower < 0; battery not needed).
  The hj family (c37 / c38 / c41_hjv) is out. With B PASS, choose() gives primary c39_fx (A pass) or c36_tdo
  (A fail), mode ni (test 2 non-inferiority form); cycle 40 may swap in c41_fxv / c40_tdv.
- 11-14 15:30 WORKFLOW HUNT (in-sample, for a possible cycle 42; nothing played into lab/results):
  (a) c2 first merge vs t=0 turners (mut / rf / adv / most bf): our 2 s extend lets the foe reach our six, press
  rolls a split-S, the deck guard (aim 4,000 ft above the foe) holds through pass 1 -> one-sided kill ~26 s or
  hard deck 23-24 s; kills < 60 s 9-17 % on c2 starts > 7,200 ft. Lever: NOT one_circle added to the c2 b2b_delay
  gate (we turn at ~0.5 s vs a turner, unchanged vs delaying mirrors). Composition estimate ~+28 pts / 1,000 games
  and +3 HP/g, in-sample, confidence low; changes the opening of ~80 % of c2 wins >= 6,500 ft (7 % flip W->L).
  Variant: scratchpad wf42/hunt-c2-first-merge/v_c2oc.yaml (on c37_hj; would need rebuilding on the pick).
  (b) c0 / c1 mirror slice: no small lever. tdv's foe_faster(-30) gate is true in equal-speed mirrors (both at the
  375 kt cap) -> probe tdv L 4/4 where tdo W 48/48; predicted d_V < d_T, so the d_V >= d_T rule should keep tdo.
  hyym shadowed by one_circle_slow; un-shadowed variant identical in 15/15 probes (dead lever).
  Decision on cycle 42 pending (CPU booked until the post-selection check, ~11-15 14:30).
- 11-14 15:40 CYCLE 42 PRE-REGISTRATION (user go 11-14 ~15:15; before any vbroad6 / vbroad7 row - neither file
  exists). Lever (workflow hunt 15:30 (a), in-sample): the c2 extend-first delay also ends once one_circle holds
  (the foe turns toward us), one-shot through the existing b2b_delay_cd latch. Twins (mk_r4 --r4c42), one per
  possible final pick, each differing from its source ONLY by the 2-line gate in the b2b_c2 branch (diff verified):
  c42_dl = c23_dl2dn, c42_lo = c30_c2lo, c42_tdo = c36_tdo, c42_fx = c39_fx, c42_tdv = c40_tdv, c42_fxv = c41_fxv.
  Smoke (traced games, NOT evidence): c42_lo vs mut5_v/mut_01 s2842089078 W 230.9 s (c30 L 26.6 s); vs mx6/mx_06
  identical to c30 (L 35.3 s).
  Fresh sets (lab/r2_tools/mk_c42.py, asserts no opponent hash duplicates vs all older yamls and between pools):
  V = lab/archetypes/vbroad6.txt (bf8_v / rf8_v / adv8_v / mut8_v, generator seeds 20261601-04, + mx9 = mutate seed
  1151 --per 2 from mx6_par; 166) x lab/_chk/c2v16.txt (16 fresh c2 starts, random 20261117, 6,294-8,996 ft);
  T = vbroad7 (bf9_v / rf9_v / adv9_v / mut9_v 20261701-04 + mx10 seed 1161; 166) x c2t16 (random 20261118,
  6,536-8,796 ft). Side by index parity (8 blue / 8 red). c2 only: non-c2 games are identical by construction.
  Base = the FINAL pick after the post-selection check (state "final"); twin = C42[final].
  RULE V (r4final.py c42v): complete 2,656 pairs; d 95 % CI lower > 0; W not lower; HP diff/g >= -2; sdk_ex non-c2
  games identical; sdk_ex net wins lost <= 0; IC panel (icx16, both sides) net wins lost <= 0 (all twin vs pick).
  RULE T (r4final.py c42t, one shot, only after V PASS): complete 2,656 pairs; d >= 0; 95 % CI lower >= -0.03;
  W not lower; HP diff/g >= -2 (= the test-2 non-inferiority form). PASS before 11-16 21:00 -> finalize(twin) =
  my_agents/SUBMIT_r4_final.yaml; the pick stays the fallback. V FAIL or T FAIL or late -> no change.
  Battery not re-run: the lab battery has no back_to_back games (twin identical there).
  Pipeline: chain204.ps1 waits for r4psc.done (or r4final.done + 11-15 22:00), lab mutex, sdk_ex / IC rows, V,
  then T. Log lab/results/r4c42.log, marker r4c42.done. Expected: V ~11-15 20:00, T ~11-16 02:00 (CPU estimates).
- 11-14 16:10 CODEX REVIEW of the 15:20 / 15:40 pipeline code (read-only, codex exec): FAIL, 1 HIGH + 3 MEDIUM, all
  valid, fixed (bug fixes, no threshold changed): (H) sdk_ex / IC panels accepted partial rows -> complete() now needs
  every opponent x seed with exactly 1 (or 2 for --both panels) pairs; sdk_ex filtered to sx8 + completeness in
  verdict_A/B/C, test2ni, c42v; IC completeness in ic() and c42v; test2 x t2s8 completeness in test2ni. (M) complete()
  counted rows only -> distinct opponent x seed. (M) finalize validates a temp file (SUBMIT_r4_final.tmp.yaml) and
  replaces atomically (tested: a bad source keeps the old file). (M) chain204 mutex wait bounded at 11-16 10:00
  (else marker "skipped", pick unchanged); chain204 restarted (PID 7076). Re-check now: B PASS / C FAIL unchanged
  (B 1992/1992 + sdk_ex 72/72; C 2490/2490 + 72/72). Second Codex pass running.
- 11-14 16:20 CODEX PASS 2: PASS (no CRITICAL / HIGH; fixes verified, twins = source + gate, pools 166 distinct with
  no overlap). Remaining MEDIUM fixed: chain204's marker wait now ends at 11-16 10:00 (no final pick -> twin None ->
  marker); chain204 restarted (PID 11652). Chains: 202 (13888), 201 (1384), 200 (3616), 203 (4712), 204 (11652).
- 11-14 17:40 AIM / MISSED-FIRING DIAGNOSIS on the likely pick c39_fx (v3.13, user brief 11-14: oscillation, unstable
  aim, missed firing). Tool: scratchpad c43/nodescan.py (10 Hz ACMI, side by seed-index parity) attributes fire /
  near-miss (500-3,000 ft, cone < ATA <= cone + 5) / being-hit / deck-blocked seconds to OUR active node.
  Sample vb3_40 x vb3s16[:4] (160 g, in-sample, diagnosis only): W 141 (mx6 37/52, others 104/108).
  (1) Near-miss 1.52 s/g sits in gun_track (fire 2.62 s/g); gun_track is already pure, g_burst 1.0, g_full_ata 20 (the
  DSL minimum), track window 3,000 ft / 30 deg (the maximum) -> no tuning headroom; the miss is the turn-rate race.
  Nose oscillation: earlier aimq scans (11-07 / 11-08) on the same gun / head-on nodes = foe's reversal rate; not
  re-run (CPU booked). (2) Deck-blocked shots 0.43 s/g, 26 games, 22 of them W -> low stakes. (3) Damage tiers
  (RULEBOOK: < 2 deg 50 HP/s, < 10 deg 37.5) decide the mirror trades: mx_16 holds 0.2-1.1 deg vs our 5-7 deg with
  IDENTICAL gun / head-on nodes (doctrine genes only) -> opening geometry, not aim logic; mx6 doctrine-gene
  correlation confounded by parent (27 parents x 2). (4) v3.13 vbroad3 c37_hj: W vs lineage 0.639, vs non-lineage
  0.935 (117 non-W: < 60 s 57, 60-180 s 36, >= 180 s 24; hard deck 18). Hard-deck losses 21 / 2,728 (0.8 %).
  (5) Traces: mut_16 c3 s2003179059 - pass 1 won 100:29, post-merge press_always rolls inverted at 4,100 ft toward a
  foe behind / level -> pitch -75 at 375 kt, deck guard at 3,489 ft too late, hard deck 22.9 s (the cycle-32 class,
  but the foe is NOT below, so ll40 / ll45 would not fire). bf_19 c1 s1510906813 - after each pass press_always zooms
  us to 16-19k ft at 140-230 kt, stall_guard holds ~stall speed for long spans, the foe rebuilds 300+ kt low and wins
  every vertical head-on (foe ATA 4-12 vs ours 20-34) -> L 140.7 s. Dwell scan of 30 late non-lineage losses
  running (is "high and slow after the pass" common?).
- 11-14 18:25 LATE-LOSS SCAN + C43 SMOKE (in-sample, scratchpad c43/; nothing played into lab/results).
  (1) Dwell scan (30 late non-lineage c37_hj losses on vbroad3 replayed with c39_fx: W 13 / L 17): non-W time sits in
  press_always (97.9 s/g); slow (< 200 kt) / stall_guard spans strong in 5 of 17 only (bf_17, bf_34 x2, rf_32,
  mut_01); 9 of 17 never slow. Most late losses = repeated press exchanges where we are hit longer (hit 2.5-6.3 s vs
  fire 0-2.9 s). No single mechanism, stakes < 1-2 % of games each -> no lever there.
  (2) Concentration (v3.13 vbroad3 c0, c36_tdo vs dl2dn, same keys): non-lineage W 0.929 vs 0.940, lineage 0.728 vs
  0.492. tdo's non-lineage c0 losses that dl2dn wins sit on a few foes: rf_35 10 / 12 (dl2dn 0), mut_03 7 (0),
  rf_06 6 (0), bf_22 5 (0), rf_34 4 (0) = the cycle-40 class (re-fire wins when we leave the merge slower).
  (3) Variant c43_tdf = c36_tdo + the post-merge turn_down only while the FOE is >= 20 kt faster (foe_faster(20);
  c40_tdv's foe_faster(-30) is also true in equal-speed mirrors). One value tried, not tuned. Smoke on vbroad3 c0
  keys: X (tdo lost, dl2dn won) 43 / 60 W (non-lineage 24 / 34, lineage 19 / 26; rf_35 7, rf_06 4); Y (tdo won, dl2dn
  lost) 38 / 40 kept; Z (both won) 40 / 40 kept. In-sample extrapolation ~+68 W / 1,992 c0 games vs tdo (+3.4 %),
  NOT evidence (keys selected on outcome; the fresh test decides). Cycle 43 proposed to the user, not set up.
- 11-14 19:00 CYCLE 43 PRE-REGISTRATION (user go 11-14 ~18:50; before any vbroad8 / c0x16 row - neither file existed
  before 18:45). Lever: c0 post-merge turn_down re-armed only while the foe is >= 20 kt faster (smoke 18:25).
  Twins (mk_r4 --r4c43; verified: each = its tdv source with foe_faster -30 -> +20, nothing else; c43_tdo = the smoke
  variant): c43_tdo <- c36_tdo / c40_tdv, c43_fx <- c39_fx / c41_fxv, c43_2tdo <- c42_tdo / c42_tdv, c43_2fx <-
  c42_fx / c42_fxv. dl2dn / c30_c2lo / c42_dl / c42_lo picks: no twin, cycle 43 skipped.
  Fresh data (lab/r2_tools/mk_c43.py, asserts no opponent hash duplicates): lab/archetypes/vbroad8.txt = 332 new
  opponents (bf10_v / rf10_v / adv10_v / mut10_v generator seeds 20261801-04 + mx11 mutate seed 1171 --per 2 from
  mx6_par; bf11_v / rf11_v / adv11_v / mut11_v 20261901-04 + mx12 seed 1181) x lab/_chk/c0x16.txt (16 fresh c0
  starts, random 20261119, side by index parity), league --fast, pick + twin = 10,624 games; + sdk_ex x sx8 and IC
  panel (sdk_ex x icx16 --both) for both. Single stage (one shot; no V / T split: the expected effect ~+0.05-0.10
  pts/g is below a 2,656-pair CI half-width, the combined 5,312 pairs give more power for the same CPU).
  RULE (r4final.py c43, twin vs the final pick at run time): 95 % CI lower > 0 (crossed bootstrap, 1,000, rng 1),
  W not lower, HP >= -2, complete set (332 x 16), sdk_ex complete + non-c0 games identical + net wins lost <= 0, IC
  panel complete (both sides) + net wins lost <= 0. PASS before 11-16 21:00 -> finalize(twin)
  (my_agents/SUBMIT_r4_final.yaml); FAIL / late -> pick unchanged. Unit-tested on synthetic pairs (pass / CI fail /
  non-c0 differs -> correct). Chain: lab/r2_tools/chain205.ps1 waits for r4c42.done (absolute stop 11-16 11:00; mutex
  wait bounded to the same time, else 'skipped'), log lab/results/r4c43.log, marker r4c43.done. ETA (~21 g/min):
  starts ~20:00-24:00 11-15 (after cycle 42), done ~04:30-08:30 11-16.
- 11-14 19:10 CODEX REVIEW of the cycle 43 setup (read-only): FAIL, 1 HIGH + 2 MEDIUM, all valid, fixed (rule
  unchanged): (H) complete() derives the expected size from the current files -> c43 also requires the sha1 of
  vbroad8.txt / c0x16.txt to equal the pre-registered files; (M) chain205: WaitOne(0) on a free mutex past 11:00
  started without r4c42.done -> both start conditions re-checked under the mutex (released before skipping);
  (M) the freeze was checked before finalize's replace -> finalize(pick, deadline) re-checks right before os.replace
  (False = unchanged), c43 records 'adopted' / exits 0 only after the replace. Re-tested on synthetic pairs.
- 11-14 19:15 CODEX PASS 2 (cycle 43): PASS, no findings (pins match, 332 x 16 verified, finalize deadline paths and
  callers checked, chain205 re-checks under the mutex). chain205 launched (PID 4496), idle until r4c42.done.
- 11-14 20:03 RESULT A on v3.13.0 (deciding; chain202 step 4, 1,440 / 1,440 pairs): c30_c2lo vs dl2dn, c2lo36 x
  vb3_40, d +0.241 [-0.058, +0.533], W 1190 vs 1076, HP +23.3/g, (c1) non-trigger identical 63 / 63, (d) net wins
  lost -6 -> FAIL (CI lower < 0). With B PASS / C FAIL: choose() -> primary c36_tdo, mode ni, fallback dl2dn (c30 is
  out). Per seed (for the record, in-sample): every start < 6,200 ft except 6,141 / 6,192 / 6,197 gains d +0.55 to
  +1.05 (dl2dn W 22-27 / 40 -> c30 34-38); 6,200-6,500 ft mostly loses (d -0.15 to -0.53; the extend-first delay
  helps there). The 6,500 ft gate is too high; the deck-crash class below ~6,200 ft stays unprotected in the pick
  (~7 % of c2 starts, ~1.7 % of b2b games). A 6,200 ft re-gate would be an in-sample-tuned absolute number.
- 11-14 20:10 CYCLE 44 PRE-REGISTRATION (user go 11-14 ~20:05; before any vbroad10 / c2lo16 row - neither file
  existed before 20:05). Lever (A result 20:03, in-sample): skip the c2 extend-first delay only below 6,200 ft start
  altitude (c30's 6,500 ft gate lost at 6,200-6,500). 6,200 ft is an in-sample-tuned absolute number (flagged to the
  user; the hard deck itself is absolute). Twins (mk_r4 --r4c44; verified: each = its c30-family counterpart with
  floor_ft 6,500 -> 6,200, nothing else): c44_dl <- c23_dl2dn, c44_tdo <- c36_tdo, c44_tdv <- c40_tdv, c44_tdf <-
  c43_tdo, c44_2dl <- c42_dl, c44_2tdo <- c42_tdo, c44_2tdv <- c42_tdv, c44_2tdf <- c43_2tdo (A failed, so no
  c30-family pick). Fresh data (lab/r2_tools/mk_c44.py, asserts no opponent hash duplicates):
  lab/archetypes/vbroad10.txt = 166 new opponents (bf12_v / rf12_v / adv12_v / mut12_v generator seeds 20262001-04 +
  mx13 mutate seed 1191 --per 2 from mx6_par) x lab/_chk/c2lo16.txt (16 fresh c2 starts < 6,200 ft = trigger only,
  random 20261120, side by index parity), league --fast, pick + twin = 5,312 games; + sdk_ex x sx8 and IC panel for
  both. RULE (r4final.py c44, twin vs the final pick at run time): 95 % CI lower > 0, W not lower, HP >= -2, set
  files = the pinned sha1, complete set (166 x 16), sdk_ex complete, sdk_ex + IC non-trigger games (not c2 < 6,200
  ft) identical, sdk_ex and IC net wins lost <= 0 (pins: vbroad10 d1450e06..., c2lo16 e17a50b1...). PASS before
  11-16 21:00 -> finalize(twin, deadline) ; else pick
  unchanged. Chain lab/r2_tools/chain206.ps1 waits for r4c43.done (absolute stop 11-16 15:00, re-checked under the
  mutex), log lab/results/r4c44.log, marker r4c44.done. ETA: ~4.5 h after cycle 43 -> ~09:00-13:00 11-16.
- 11-14 20:25 CODEX REVIEW of the cycle 44 setup (read-only): FAIL, 1 HIGH + 2 MEDIUM. (H) the gate reads the
  current altitude, not the start altitude, and no panel covers starts just above 6,200 ft. Measured (scratchpad
  c43/spill.py, diagnosis only): in c2 starts at 6,277 / 6,290 ft our altitude never drops below the start in the
  first 2.2 s (level extend), and c44_tdo = c36_tdo in 18 / 18 games at 6,2xx ft starts. Gap closed anyway: boundary
  panel lab/_chk/c2b8.txt (8 fresh c2 starts 6,241-6,382 ft, random 20261121) x sdk_ex for pick + twin
  (lab/results/c2b.jsonl, chain206); rule += every boundary game identical + exact schedule. (M) panel manifests not
  pinned -> c43 and c44 also pin sdk_ex.txt / sx8.txt / icx16.txt (+ c2b8.txt for c44); referenced yaml contents not
  pinned (freshrows already rejects stale-hash rows; accepted). (M) completeness ignored the side schedule ->
  exact(): the league.plan key set (side by seed-file index parity; both sides for --both panels), checked on the main
  set, sdk_ex and IC (and boundary) in c43 and c44; matches the real sx8 / vb3c0_12 rows (72 / 72, 1,992 / 1,992).
  c42v / c42t and the A / B / C verdicts unchanged. Re-tested on synthetic full schedules (pass / all-red / boundary
  diff / short / no gain -> correct).
- 11-14 20:27 CODEX PASS 2 (cycle 44): PASS, no findings (exact() = league.plan for all five schedules, pins match,
  mk_c44 re-run byte-identical, c2b8 fresh / disjoint / in range, boundary panel runs before c44). chain206 launched
  (PID 14676), idle until r4c43.done.
- 11-14 20:30 NOTE (context for cycle 44, no rule change): the 6,200 ft gate also matches the independent 11-13 crash
  map (v3.11, all dl2dn c2 rows: early deck losses on starts 6,000-6,250 ft, every seed <= 6,166 ft crashing ~half its
  games, 0 early deck losses in 3,019 games >= 6,262 ft), so it is not tuned on the A rows alone. Report draft
  lab/R4_REPORT.md started (pending rows marked).
- 11-14 21:20 ENDGAME AUDIT (workflow wf_4a2d4293-4d1, read-only, 3 finders + adversarial verify; scratch wf44/):
  (1) Pipeline: no CRITICAL / HIGH. Every branch (cycle 40 adopt / keep / revoke, IC, test2ni, psc, c42 V / T, c43,
  c44) ends in a valid SUBMIT_r4_final.yaml written only on a PASS or as the dl2dn fallback; every reachable pick is in
  the C42 / C43 / C44 maps (dl2dn / c42_dl -> no c43 twin, registered); every chain writes its marker on every path.
  Timing (verified, LOW): ~44 h serial work at measured rates (c0 ~19-21, all cells ~15, c2-low ~14 / ~11 under load,
  test2 ~12 games/min) -> cycle 40 ~04:00 11-15, test 2 ~06:00, psc ~11:30, c42 V + T ~00:00 11-16, c43 ~10:00, c44
  ~17:00 (my 20:10 ETA for c44 was optimistic). A ~9 % slowdown loses c44 (late -> no change, registered). Decision:
  no extra CPU load until the freeze; milestones r4c42.done by ~02:00 11-16, r4c43.done by ~12:30. LOW: chain204 lacks
  the under-mutex re-check (only reachable after a crash between finalize and its marker; no wrong file possible);
  logs mix ASCII / UTF-16 (no reader affected).
  (2) Levers: no uncovered class >= 0.5 % of b2b games. Remaining stakes: own-lineage mirrors (mined), c2 crash band
  (c44), c2 delay vs t = 0 turners (c42), tdo's c0 regressions (c43), late diffuse losses, pass-1 trades. Only
  uncovered class = post-pass-1 steep inverted dive into the deck in c2 / c3 (~0.45-0.55 % raw, ~0.3 % flippable;
  5 traces) - the same idea failed as c24_dg5 / c17 / c32 / c13-c14 -> no cycle 45. c3 has no low-start crash band
  (icx 6,020 / 6,049 ft c3 starts 0 / 36 lost vs c2 6,017 / 6,023 ft 24 / 36).
  (3) Submission: all 16 possible files pass tools/validate_agent.py (server parser) and load_policy; finalize names
  R4_<pick> legal; finalize(dl2dn) byte-identical to SUBMIT_r4_dl2dn.yaml (server battery passed 11-08); 12 smoke
  games in neutral / perch / butterfly clean.
- 11-14 22:15 TIMING SLIP (read-only check): cycle 40 607 / 7,968 rows after 53 min = ~11.4 games/min, not ~20. Two causes:
  vbroad4 c0 games last 92.5 s sim vs 73.2 s in vbroad3 (+26 %), and wall / sim-second 0.456 vs 0.317 (+44 %):
  CPU at ~61 % of base clock (\Processor Performance), battery reads 0 %, Balanced plan; 8 workers already get a
  full core each. At this speed: cycle 40 ~09:00 11-15, test 2 ~12:00, psc ~20:00, c42 V + T ~14:00 11-16 -> c43
  skipped at its 11:00 stop (it runs only if c42 V fails early), c44 starts but finishes after the freeze (refused,
  no change). No pipeline change without the user's order; power settings are the user's to change.
- 11-14 22:30 re-check after the user's power fix: unchanged (CPU ~58 % of base, wall / sim 0.51 on the last 150 rows,
  825 / 7,968 at ~11.8 games/min). Effective power overlay = 961cc777 (Best power efficiency); AC online but the
  battery reads 0 %, discharging, not charging (adapter not covering the load). ETAs of the previous entry stand.
- 11-14 22:42 after the user set Best performance (overlay ded574b5) and plugged the original charger: battery still 0 %,
  not charging; CPU ~64 % of base. 7-min window 861 -> 991 rows: wall / sim 0.41 (was 0.44-0.51; full-speed
  reference 0.317). New ETAs (x1.29 on the audit rates): cycle 40 ~07:00 11-15, test 2 ~10:00 (first final pick),
  psc ~17:00, c42 V + T ~09:00 11-16, c43 starts but ends ~22:00 (refused after the freeze) unless the clock
  recovers or c42 V fails early; c44 skipped (mutex held at its 15:00 stop).
- 11-14 22:47 user: the battery is faulty and cannot charge -> the ~64 % clock is permanent. The 22:4x ETAs are the plan:
  first final pick ~10:00 11-15, c42 ~09:00 11-16, c43 most likely late (refused), c44 skipped. Queue unchanged.
- 11-15 02:54 CORRECTION: speed recovered. Since row ~1,000 (~23:10, after Best performance) wall / sim = 0.31-0.33
  (full-speed reference 0.317) although \Processor Performance still reads ~63 % and the battery still does not
  charge -> the counter is not a throttle indicator; the 22:1x-22:4x slowness was the power mode (+ load). Cycle 40
  6,300 / 7,968 at 02:53, ~20 games/min -> done ~04:20; the audit ETAs (+~20 min) stand again: test 2 ~06:20, psc
  ~11:50, c42 ~00:20 11-16, c43 ~10:20, c44 ~17:20 (all before the freeze).
- 11-15 03:57 CYCLE 40 RESULT (r4c40.log, done 03:53; vbroad4 x vb4c0_16, fresh, n 2,656 pairs each):
  T c36_tdo vs dl2dn +0.157 [+0.026, +0.313], W 2,281 / 2,141, HP +5.7 -> B holds (3rd fresh confirmation).
  V c40_tdv vs dl2dn +0.035 [-0.005, +0.079], W 2,171, HP +0.8 -> FAIL (CI lower <= 0; d_V < d_T); sdk_ex non-c0
  identical 54 / 54, net lost 0. Registered outcome: keep c36_tdo, primary c36_tdo mode ni, fallback dl2dn.
  IC panel c36_tdo vs dl2dn 288 pairs, net wins lost 0 -> PASS. Test 2 (NI) started 03:53: 1,344 candidate games,
  ~12 games/min -> ~05:45, then r4final.done -> psc.
- 11-15 05:10 TEST 2 RESULT (r4final.log 05:06): c36_tdo vs dl2dn on test2 x t2s8 (blind, 1,344 pairs) d -0.021
  [-0.060, +0.011], W 1,233 / 1,242, HP +0.4 (c0 -0.083, c1-c3 0) -> NI FAIL -> registered pick c23_dl2dn;
  SUBMIT_r4_final.yaml byte-identical to SUBMIT_r4_dl2dn.yaml, validate_agent PASS. Diagnosis (read-only, c0 pairs
  per pool): tdo's gain is all own-lineage mirrors (vbroad3 mx6 +0.696, vbroad4 mx7 +0.544); rf -0.102 / -0.132,
  adv -0.099 / -0.056, bf -0.012 / -0.014, mut +0.199 / +0.172; test2 mx (children of other parents) -0.083.
  LESSON: vbroad pools give own-lineage mirrors ~1/3 of pairs; a gain carried only by mx does not transfer -> read
  per-pool before trusting a vbroad PASS. Check of A's data (c30_c2lo, c2lo + c2lo36): below 6,200 ft positive in
  every pool (+0.18..+1.94 / g); 6,200 ft+ loss mx-only (mx4 -0.655, mx6 -0.684), others ~0 / positive -> c44 is
  not a mirror artifact. Queue now: psc runs dl2dn rows only (no verdict), c42 twin c42_dl, c43 none (skip), c44
  twin c44_dl / c44_2dl -> c44 ~04:00 11-16, ~17 h spare before the freeze.
- 11-15 06:57 CYCLE 45 PRE-REGISTRATION (user: "Yes, set up 45"; before any test3 / c2s45 row exists). Purpose: test 2
  rejected c36_tdo because its vbroad gain was own-lineage-mirror-only; cycles 42 / 44 are gated on vbroad pools of
  the same kind -> blind check of whatever they adopt on a fresh non-lineage pool.
  Set (lab/r2_tools/mk_c45.py): test3 = mutate.py --seed 1115 --per 1 from b2b_gate (168 children, the test 2 recipe,
  no hash duplicates; test3.txt sha1 38ee449e...) x lab/_chk/c2s45.txt (random 20261122, 16 fresh c2 starts: 8 below
  6,200 ft 6,003-6,161 + 8 above 6,851-7,737; order lo lo hi hi -> each band 4 blue / 4 red; sha1 5117d3fc...).
  2,688 pairs per agent. Both twins change only c2 (c44: < 6,200 ft starts; c42: the delay turn gate, any c2 start).
  Rule (r4final.py c45, one shot, vs dl2dn): pins (test3, c2s45, c2b8, sdk_ex, sx8, icx16), complete + exact schedule,
  sdk_ex net wins lost <= 0, and the test 2 non-inferiority form IN EACH BAND (lo < 6,200 / hi >= 6,200 ft, so a c44
  gain cannot hide a c42 loss): d >= 0, 95 % CI lower >= -0.03, W not lower, HP >= -2.
  Outcomes: final dl2dn -> nothing. PASS -> pick kept. FAIL -> dl2dn, except final c44_2dl (both adopted) -> stage 2
  (only if it starts before 11-16 16:30): c44_dl (dl2dn + c44 gate only) on test3 x c2s45 + sdk_ex / IC / c2b8 panels
  (r4final.py c45fb: same blind checks + off-trigger games identical to dl2dn + IC net lost <= 0) PASS -> c44_dl, else
  dl2dn. No change after the 11-16 21:00 freeze (finalize deadline). Chain lab/r2_tools/chain207.ps1 waits for
  r4c44.done (stop 11-16 12:00), mutex, re-check under it. Cost ~5,400 games (~6.5 h) + stage 2 ~3,100 (~3.5 h).
  ETA: c44 ~04:00 11-16 -> stage 1 ~10:30 (-> stage 2 ~14:00). Synthetic checks (12 cases: no-op, identical, lo gain,
  hi loss with / without fallback, fallback pass / off-trigger diff / short set, short set, past freeze, sdk_ex net
  loss) all as designed.
- 11-15 07:02 Codex review cycle 45 (codex_c45_result.json): PASS, no findings (pins, 168 unique hashes, seed freshness,
  balanced sides, branch exits, per-band rejection, short-set rejection, row flavours, deadlines, mutex / marker
  order verified). Own check: a missing test3.jsonl loads as 0 rows -> complete FAIL -> dl2dn (fail-closed).
  chain207 launched detached (PID 13852), waiting for r4c44.done.
- 11-15 08:10 STATUS + c2 LOSS MAP (read-only). Cycle 42 V running (vbroad6 x c2v16, 275 / 5,312 at 08:08, ~12 games/min;
  c2 games cost 0.43 wall / sim-s like c2lo36 - inherent, not throttle; power overlay still Best performance) ->
  V ~15:00, T ~22:30, c44 ~07:30 11-16, c45 stage 1 ~15:00 (stage 2 must start by 16:30; ~1.5 h margin).
  dl2dn c2 non-wins, fresh v3.13 rows: vbroad5 non-mx 77 / 448 (17 %) of which 57 = early hard-deck crashes on
  < 6,200 ft starts (57 / 112 = 51 % of those starts lost); the rest 20 spread (health_zero mid 9 ...). vbroad5 mx
  93 / 216 (pass-1 trades 44 early L / D at >= 6,500 + 19 deck). test2 c2 (all >= 6,500 ft starts, so it never saw
  the band) 33 / 336: health_zero mid 12, timeout late 11, early 8. c2 starts < 6,200 ft = 6.8 % of c2 = 1.69 % of
  all b2b games (4,000-seed census) -> the c44 band is ~0.86 % of all games lost to the deck = the largest single
  remaining non-mirror loss class; cycle 44 is the lever, cycle 45 its blind check.
- 11-15 08:25 BRIEF RE-STATED by the user (pasted) -> full loss / narrow-win / missed-firing map, read-only, dl2dn v3.13
  non-mirror rows (vbroad5 non-mx + test2, 3,136 games): W 92.1 % (c0 92.7 / c1 93.2 / c2 86.0 / c3 96.4).
  c0: 57 non-wins, 44 = early (< 60 s) health_zero pass-1 trades; 27 / 57 had wez_me >= wez_opp (equal WEZ time,
  lost on the damage tier = the known opening-geometry ATA asymmetry, aimq scans showed no nose oscillation);
  narrow wins (HP < 50) 31 % of games, 210 of 246 early pass-1 trades. c1: 29 early + 21 mid health_zero; narrow
  24 %. c2: 59 early deck (the c44 band) + 22 mid hz + 12 late timeouts + 12 early hz; narrow 26 %. c3: 28
  non-wins incl. 9 deck - all on two start geometries (918981675 6,384 ft red; 3272925107 7,207 ft red) x several
  opponents at t 22-40 s = the post-pass-1 steep dive (audit class; c24_dg5 / c17 / c32 / c13-c14 failed); narrow
  13 %. DECISION: no cycle 46. The only concentrated, opponent-independent class left is c2 < 6,200 ft (cycle 44 +
  45 in the queue); c0 pass-1 trades / narrow wins = the damage tier from the opening geometry (every c0 lever so far
  was mirror-only or failed blind: B / tdv / C); c3 dives are seed-specific and failed 4 times. CPU is booked to
  ~15:00 11-16 (19:20 with c45 stage 2); a new candidate needs in-sample + blind validation (>= ~10 h) - it cannot
  be validated before the freeze, so it would not be submitted. Keep the queue; use the remaining time on the
  verdicts and the handover.
- 11-15 10:10 NEW SESSION, STATE RECOVERED (read-only; brief re-pasted by the user). Verified now:
  best validated = fallback = c23_dl2dn; my_agents/SUBMIT_r4_final.yaml == my_agents/SUBMIT_r4_dl2dn.yaml (51,955 B,
  sha256 641F129C73FBD128..., r4final_state final c23_dl2dn); source my_agents/_sweep/r4/c23_dl2dn.yaml. Nothing has
  replaced dl2dn. Live: chain204 (PID 11652) cycle 42 V = league PID 10404 / 5176, vbroad6 x c2v16 1,496 / 5,312 at
  10:02, ALL rows so far are the dl2dn base (twin c42_dl not started -> no comparison exists yet), 0 error rows,
  wall / sim 0.474 (c2 games, mean 91 s sim), ~11 games/min, overlay Best performance (ded574b5; scheme name reads
  Balanced - the overlay is what matters). Waiting: chain205 (4496, c43 -> skips, no dl2dn twin), chain206 (14676,
  c44), chain207 (13852, c45). ETAs at the measured rate: V verdict ~15:45 11-15; V PASS -> T ~23:45, c44 ~07:00
  11-16, c45 stage 1 ~15:00 (stage 2 start limit 16:30); V FAIL -> c44 ~23:00 11-15, c45 ~07:00 11-16, ~14 h spare.
  dl2dn base rows on vbroad6 so far (fresh c2, non-mirror pools adv8 / bf8 / rf8; base only, diagnosis): W 94.3 %
  (1,410 / 1,496), non-W = early health_zero 38, mid 19, early hard deck 12, late hz 11, late timeout 5.
  Decision: no new candidate, no extra CPU load (11-14 21:20 / 11-15 08:25 decisions stand: a new lever cannot get
  in-sample + blind validation before the freeze). This session: watch the verdicts (background waiter on r4c42.log),
  log them here, final validation + packaging after the 11-16 21:00 freeze.
  FINAL PACKAGING CHECKLIST (11-16 21:00-22:50): (1) `r4final.py get final` + r4final_state.json; (2) sha256 of
  SUBMIT_r4_final.yaml vs the pick's sweep yaml (header / agent_name lines only differ) and vs SUBMIT_r4_dl2dn.yaml;
  (3) `tools/validate_agent.py my_agents/SUBMIT_r4_final.yaml`; (4) if the pick != dl2dn: lab battery (battery_v340d)
  + 12 smoke games neutral / perch / butterfly, off-trigger identity already in the c44 / c45 rules; (5) kill no chain
  before its marker; after r4c45.done stop leftovers with `taskkill /T /F /PID`; (6) report lab/R4_REPORT.md (fill the
  PENDING rows), then Codex review + commit (user decision 11-08). User uploads 22:50-23:30; server battery ~5 min;
  if the battery fails on the final file -> upload SUBMIT_r4_dl2dn.yaml (server battery passed 11-08, 34-0-6).
- 11-15 10:55 CYCLE 46 DIAGNOSIS (user order 11-15 ~10:40: "fix weakness 1 and 2, pass-1 head-on geometry"; c0 / c1).
  Data (read-only): dl2dn scan rows, non-mx opponents, r4_test2 + vbroad + vbroad2 + r4_test (v3.11 scans), 1,168 games
  per cell (scratch p1map.py). Pass 1 medians me / foe: c0 ata_min 4.3 / 11.9, c1 3.2 / 13.5, c2 7.7 / 15.4 (c2 is
  the worst aim: we are outside the 10-deg cone in 38 % of c2 games), c3 3.0 / 24.9; we are 900-1,600 ft BELOW the foe
  at pass 1 in every cell (dn turn-around / delayed split-S).
  (1) Where the losses are: by the foe's pass-1 aim. Foe ata_min < 4 deg = 20 % of games: c0 W 73.8 % (55 of ~93 c0
  losses), c1 82.8 % (38 of ~72); foe >= 8 deg: W 98-99 %, taken 0-5 HP. Inside that class our own tier decides:
  c0 me < 2 deg W 87 % (dealt 74 / taken 60) vs me 2-5 deg W 62 % (61 / 62; 125 games); c1 86 % vs 80 %. All of
  them are even ~60 / 60 trades decided at pass 2 (t ~31 s, head-on again; losses: our ATA 7.3 vs 4.2, we 11 kt
  faster). Stake of "2-5 deg -> < 2 deg" in that class ~ +31 c0 wins / 1,168 (+2.7 % of c0) and +6 c1 = ~+0.8 %
  of all games, plus HP.
  (2) Mechanism (hoprobe, dl2dn vs test2/mx_93 s767302776, v3.13): from 9 kft the commanded G is ~0.357 g per deg of
  nose -> aim-point angle (g_full_ata_deg 20 = the DSL minimum), so the pull fades with the error: ATA 20.9 -> 7.3
  takes 3 s; the 4,500-4,000 ft initial-pull band lasts ~0.3-0.5 s and removes ~3.6 deg (Nz only reaches ~4 g) ->
  3.7 deg at 3.6 kft; in the window regulate / track_lock only match the LOS rate, the error grows 3.7 -> 7.3 deg
  (we climb at roll -45, pitch +14, gravity against the pull; equilibrium error ~ (0.73 g + LOS term) / gain ~ 4.9
  deg at 3 kft). The foe is above, dives, gravity-assisted: 4.4 deg before its band -> 0.4-1.9 deg in the window
  (tier 1.0 vs our 0.75). No oscillation (RollOff ~0, steady lag).
  (3) Lever tried first = aim-point feed-forward (mk_r4.aim_up, --r4c46: copies of the head-on nodes with the aim
  point above the foe while foe_above 300 ft and elapsed < 22 s, c0 / c1 branches only; c2 / c3 and everything
  outside the new nodes == c23_dl2dn, verified by stripping the nodes). Same game: gun + ho bias (130 / 300 ft)
  window ATA 4.5 -> 3.9; + far bias 500 ft (6.5-12 kft) pre-band 7.3 -> 5.4, window 3.7. Too small: the residual
  error is in the turn plane (roll -40), a vertical bias turns the error direction and the roll does not follow at
  small errors (RollOff -60..-80, roll unchanged for 1.5 s). Paired probe running (scratch p46: 60 in-sample games
  = 45 foe-aims-well + 15 controls from vbroad / vbroad2, c0 + c1, dl2dn / g1 / h3g1 / f8 / f8g1, non-fast, 3
  workers; slows cycle 42 V by ~30 % for ~40 min).
  (4) Other clues, not acted on: mx6 mirror killers beat dl2dn 12 / 12 in c0 mostly with fighting_kts_hi 340-360
  (slower jet wins pass 2; global doctrine, cycle 15 rejected fk350 / fk360 on c14 for the low cells); the
  altitude deficit at pass 1 is set by the foe type, not the seed (per-seed medians -800..-1,040 ft in c0) ->
  "deeper = foe cannot hit" is across-opponent correlation, not causal evidence.
- 11-15 12:45 CYCLE 46 PROBE RESULTS (in-sample, paired on identical opponent / seed / side keys, v3.13; scratch p46*).
  Panel P60 = 45 foe-aims-well (v3.11 scan: foe pass-1 ata_min < 4) + 15 controls from vbroad / vbroad2 non-mx, c0 40 +
  c1 20, non-fast (pass scans). dl2dn 51 W, pass-1 my ata median 3.3, < 2 deg 19 / 60, dealt 63.5 / taken 50.0.
    aim_up: f8 52 W (+5 / -4) ata 2.7, < 2 deg 23 | h3g1 51 (+7 / -7) 2.5, 20 | f8g1 50 | g1 47 (+2 / -5) -> REJECTED
      (aim moves 0.6-0.8 deg, never across the 2-deg tier; gun-window bias alone hurts).
    doctrine: sh48 (slant_ft_hi 4,800) 51 W (+8 / -7) but ata 1.4, < 2 deg 38 / 60, dealt 67.6 -> the pulse length DOES
      fix the pass-1 aim tier, and wins do not move: the trade stays ~60 / 60 and pass 2 decides. So the (1) estimate
      "+2.7 % of c0" was confounded - pass-1 aim tier is a symptom, not the win driver. gm15 (g_min 1.5) 54 W
      (+5 / -2), < 2 deg 26; fk360 50 W (+2 / -3).
  Panel P127 = all 97 foe-aims-well c0 games of vbroad / vbroad2 non-mx + 30 c0 controls, --fast. dl2dn 100 W, HP 36.9.
    c0 turn-around aim: -4,500 92 W (+13 / -23) | -3,500 98 (+12 / -18) | -2,500 = base | -1,500 103 (+16 / -12, HP +4.1)
      | -1,000 107 W (+16 / -7, HP +7.4; class 77 vs 71, controls 30 vs 29, control win median 67 vs 80 s; complete
      12:52) -> monotone: shallower is better against non-mirror foes
      (cycle 22 chose -2,500 on mirror-heavy pools); "deeper denies the foe" refuted.
    gm15 110 W (+14 / -3; class 81 vs 71, controls 29 = 29) | sh48 104 (+23 / -19, churn) | c43_tdo 100 (+9 / -10).
  Noise reference on this panel = the arms with ~0 net (c43_tdo, sh48, dn35); gm15 and dn10 stand out. Both panels
  share games and were selected on a base-game property -> hypotheses only.
  Stratifier found (v3.13 fast rows, non-mx): in c0 / c1 / c3 dl2dn loses ONLY when the foe gets >= 0.8 s of WEZ time
  (c0 40-51 % of games, W 82-86 %; below 0.8 s W 99.7-100 %); c2 is different (crash band, timeouts).
- 11-15 12:55 CYCLE 46 SCREEN PRE-REGISTRATION (before any c46_vb4 / c46_vb5 row exists; lab/results/c46* absent).
  Arms (mk_r4 --r4c46s; verified one change each): c46_gm15 = c23_dl2dn + doctrine g_min 1.5 (tree identical);
  c46_dn10 = c23_dl2dn with the c0 turn-around aim -1,000 (one line in the c0 branch, other branches / doctrine
  identical); c46_gm15dn10 = both (generated, NOT screened: single arms first, the bundle goes to the blind stage).
  Data: candidate rows only, paired with the existing dl2dn v3.13 base rows on the same keys, NON-MX opponents only
  (11-15 lesson): lab/_chk/c46_vb4_cells.txt (vbroad4 x vb4c0_16: 112 opp x 16 c0 seeds = 1,792 keys, sha1
  6bedd00a5ec7...) and lab/_chk/c46_vb5_cells.txt (vbroad5 x vb5s16: 112 x 16 = 448 per cell, sha1 6904b71a3a14...).
  Neither pool has been used to choose these arms (vbroad4 judged tdo / tdv, vbroad5 holds dl2dn rows only).
  RULE (r3score --ci 0.95 --strat-cell, 1,000 resamples, vs c23_dl2dn; complete key sets):
    gm15: (a) vbroad4 c0: d > 0 and CI lower > 0, W not lower, HP diff >= -2; AND (b) vbroad5 all cells:
          d >= 0, CI lower >= -0.03, W not lower, HP >= -2, every cell d >= -0.25 (the test-2 form).
    dn10: vbroad4 c0: d > 0 and CI lower > 0, W not lower, HP >= -2.
  Survivors -> ONE bundle (gm15 / dn10 / gm15dn10) -> blind stage, to be registered before it runs: fresh mutate
  pool (test-2 recipe, new seed) x fresh seeds (4 per cell), bundle vs dl2dn, test-2 non-inferiority form + sdk_ex
  net wins lost <= 0; a gm15 bundle on top of an adopted c44 twin also needs the c2 < 6,200 ft slice not worse than
  the twin (doctrine is global). PASS before 11-16 21:00 -> eligible for SUBMIT_r4_final.yaml (user decides);
  anything else -> the queue's pick stays.
  Run: lab/r2_tools/chain208.ps1 (detached, 5 workers, own result files lab/results/c46_vb4.jsonl / c46_vb5.jsonl,
  no lab mutex; order gm15 c0 -> gm15 all cells -> dn10 c0; log r4c46.log, marker r4c46s.done). Cost 5,376 games
  alongside cycle 42 (13 processes on 8 CPUs: the queue runs at ~60 % while this runs; cycle 42 V verdict ~17:30
  instead of ~16:00). If V passes and T starts, re-decide the CPU split with the user (c44 / c45 deadlines).
- 11-15 14:07 SCREEN REORDERED (deviation in ORDER only; rule unchanged, no verdict taken). Interim look at gm15 (a)
  at 776 / 1,792 pairs (keys run opponent-sorted: adv6_v + bf6_v only): W 719 vs 722, d -0.017, flips +16 / -20
  (adv6 +12 / -8, bf6 +4 / -12; foe-WEZ >= 0.8 s class 179 = 179) -> the in-sample +14 / -3 does not show; passing
  would need d ~ +0.10 on the remaining 1,016. To not spend ~5 h on a likely FAIL first: chain208 stopped (PID
  13740 tree; 782 rows kept), chain209 (PID 15420, detached, 5 workers) runs c46_dn10 x vbroad4 c0 first, then the
  rest of gm15 x vbroad4 c0 (complete set still required for its verdict). gm15 x vbroad5 (b) only if (a) passes
  (the rule is (a) AND (b)); run by hand: league --fast --cells lab/_chk/c46_vb5_cells.txt --out
  lab/results/c46_vb5.jsonl my_agents/_sweep/r4/c46_gm15.yaml. Marker r4c46s.done, log r4c46.log.
- 11-15 14:35 CPU FACT: 4 physical cores / 8 logical. 13 league processes do not add throughput, they split it
  (python total 6.4 logical cores + a browser 0.9); wall / sim doubled for both runs after 14:05 (c46 0.38 -> 0.73,
  vbroad6 0.43 -> 0.91). Every extra run is paid 1 : 1 by the queue. Temperature 50 C, overlay Best performance.
- 11-15 14:45 VERIFIED PROGRESS TABLE for the user (paired, recorded rows; scratch prog.py): final test 11-08 dl2dn vs
  c14 (1,752, v3.11): W 89.1 -> 93.4 %, HP diff +65.8 -> +70.2, both-win median 65.5 -> 63.6 s; BUT c2: W 90.4 ->
  90.9, HP diff +73.5 -> +64.9, win time 67.1 -> 74.7 s (c2 differs from c14 ONLY by the 2 s extend-first delay).
- 11-15 14:50 CYCLE 47 = c35_c2nd RE-READ BY POOL + PRE-REGISTRATION (before any c47_* row; lab/results/c47* absent).
  Finding (existing rows, c2u.jsonl = c35_c2nd vs dl2dn, vbroad2 x c2u12, v3.11, 1,920 pairs; the 11-13 verdict was
  FAIL: pooled +0.311 [-0.066, +0.699]): the pooled number hides a pool split, the mirror image of the c36_tdo lesson.
    non-mx 1,344 pairs: W 95.5 vs 77.5 %, d +0.539, flips +270 / -28, HP diff +80.0 vs +36.6, both-win median 69 vs
      79 s; every pool positive (adv4 +0.503, bf4 +0.306, mut4 +1.297, rf4 +0.458); every one of the 12 start
      altitudes positive (6,054-8,881 ft; the 9 starts >= 6,500 ft: 95.6 vs 87.8 %, flips +106 / -27).
    mx5 (own-lineage mirrors) 576 pairs: 46.4 vs 52.4 %, d -0.220.
  So the c2 extend-first delay (adopted 11-08 on mirror-heavy pools: dl2a c2 +2.06 mx1h, +1.67 hx2, -0.13 tt_hard3)
  looks like a mirror-only optimisation that costs wins, HP and time against non-lineage opponents at EVERY c2 start,
  not only in the < 6,200 ft crash band. c44 (no delay < 6,200 ft) and c42 (delay ends when the foe turns in) are
  partial removals of the same delay. Post-hoc subgroup of a failed test -> needs fresh confirmation.
  Candidate: my_agents/_sweep/r4/c35_c2nd.yaml (existing; verified now: doctrine and 21 of 22 branches identical to
  c23_dl2dn, the c2 branch = dl2dn minus the b2b_delay_cd node, latch identical).
  PRIMARY ENDPOINT = non-mirror opponents (real opponents are not our lineage; mx pools reported, not decisive).
  V (confirmation, v3.13): c35 rows on lab/_chk/c47_vb5c2_cells.txt = vbroad5 non-mx (112 opp) x the 4 c2 seeds of
    vb5s16 (6,117 / 6,801 / 7,497 / 8,442 ft), 448 keys (sha1 271b5188f3fd...), paired with the dl2dn v3.13 rows
    already in vbroad5.jsonl (vbroad5 was never used to judge any c2 idea). RULE V: d > 0 and 95 % CI lower > 0
    (r3score --ci 0.95, opponent x seed bootstrap), W not lower, HP diff >= -2, AND on the three starts >= 6,200 ft
    alone d > 0 with W not lower (the new claim; 336 pairs). + sdk_ex x sx8 (72 keys, v3.13): non-c2 games
    identical to dl2dn, net wins lost <= 0.
  T (blind, only if V passes; registered here): c35 vs dl2dn on test3 x c2s45 (the cycle-45 blind set: 168
    non-lineage opponents x 16 fresh c2 starts, 8 below 6,200 ft + 8 above 6,851 ft; no row exists yet). RULE T =
    the cycle-45 form per band (d >= 0, CI lower >= -0.03, W not lower, HP >= -2) AND pooled CI lower > 0.
    The dl2dn rows are played with chain207's exact league arguments into lab/results/test3.jsonl (deterministic;
    chain207 then skips them), c35 rows into lab/results/c47_t3.jsonl.
  If T passes: c35_c2nd becomes the c2 choice; it supersedes the c42 / c44 twins (their delay gates do not exist
  in c35) -> final = c35_c2nd unless a queue pick beats it on the same blind set; decision put to the user with
  the numbers. No change after the 11-16 21:00 freeze.
  CPU: chain209 (cycle 46 dn10 screen) STOPPED to free its 5 worker slots (rows kept, resumable); chain210 = V.
- 11-15 15:58 CYCLE 47 V VERDICT: **FAIL** (registered rule; c35_c2nd rejected, T NOT launched, chain211 unused).
  448 / 448 pairs, env c7f2f552 (lab/results/c47_vb5.jsonl vs vbroad5.jsonl dl2dn rows; scratch v47.py breakdown).
  Pooled: W 371 -> 418 (82.8 -> 93.3 %), d +0.317, 95 % CI [-0.121, +1.018] (r3score --ci 0.95 --strat-cell; lower
  < 0 -> fail), flips +68 / -21, HP diff +46.5 -> +81.7, both-win median 70.6 -> 62.6 s.
  By start: 6,117 ft (seed 2729211902) W 54 -> 104 of 112 (48.2 -> 92.9 %), d +1.348, flips +51 / -1, HP -18.4 ->
  +80.8. The three starts >= 6,200 ft (336 pairs): W 317 -> 314 (94.3 -> 93.5 %), d -0.027, flips +17 / -20 -> the
  new claim FAILS (d not > 0, W lower); HP diff +68.2 -> +82.0, both-win median 67.4 -> 61.3 s (seed 3680232070
  slower 46.1 -> 61.9 s). Pools: adv7 +0.375, bf7 +0.292 (144 / 144 W), rf7 +0.465, mut7 -0.047 (+14 / -15).
  READING: on the competition engine the no-delay win gain is the < 6,200 ft crash band only; above it wins are
  equal within noise (HP / time better, mirrors worse per c2u). The v3.11 high-start gain (+106 / -27) did not
  replicate -> hypothesis "delay costs wins at every c2 start" refuted. This is cycle 44's design exactly (no delay
  below 6,200 ft, delay kept above) -> fresh independent support for c44 on one more low start; c44 / c45 keep their
  own registered rules, nothing here changes them. LESSON: a post-hoc subgroup from an older engine needed the
  fresh check; 4 seeds make the crossed CI wide - the per-start sub-rule was what decided.
  CPU returned to the queue (no T47). sdk_ex x sx8 part: see next line.
  sdk_ex x sx8: chain210 stopped at 15:57 after the V fail (taskkill /T, PID 6356; only the queue's vbroad6 league
  left running), 35 of 72 rows in lab/results/c47_sx.jsonl (partial, not a rule input any more): 27 / 27 non-c2
  games identical to dl2dn (tag, HP, time), 8 c2 games W 4 -> 8.
- 11-15 15:59 CYCLE 46 SCREEN RESUMED, dn10 arm only (rule of 12:55 unchanged: 1,792 fresh c0 pairs, d > 0 and CI
  lower > 0, W not lower, HP >= -2). Interim (no verdict): c46_dn10 176 pairs W 173 -> 176, d +0.051, flips +3 / -0,
  HP +76.9 -> +82.2, both-win median 44.9 -> 43.2 s (11 opponents only). gm15 arm ABANDONED at 782 / 1,792 pairs
  (W 728 -> 725, d -0.017, flips +16 / -19, HP -0.9, wins 2.6 s slower): no verdict, not adopted, no more rows.
  lab/r2_tools/chain212.ps1 (4 workers; log lab/results/r4c46.log, marker lab/results/r4c46dn.done). Cost to the
  queue ~1.4 h of full CPU; a blind stage for dn10 is registered only if the screen passes, before any blind row.
- 11-15 16:25 CYCLE 46 BLIND STAGE PRE-REGISTRATION (T46; before any row exists: no c46_t3.jsonl, no test3 c0 row;
  screen at 289 / 1,792 pairs, no verdict taken). Runs ONLY if the dn10 screen passes its 12:55 rule.
  Set: test3 (168 non-lineage mutation children, sha1 38ee449ebae2; so far reserved for c2 seeds only - c0 games on it
  are new and touch no c2 judgement) x lab/_chk/c46t_c0s8.txt (random 20261123, 8 fresh c0 seeds, in no lab/_chk
  file; sha1 7a3efba09540). 1,344 pairs; c23_dl2dn and c46_dn10, --fast, both into lab/results/c46_t3.jsonl.
  RULE T46 (one shot, r3score --ci 0.95 --strat-cell): d > 0, 95 % CI lower >= -0.03, W not lower, HP diff >= -2.
  PASS -> the c0 turn-around depth -1,000 ft becomes a candidate change for the final (on top of whatever the queue
  picks; c0 branch only, other cells byte-identical by the per-cell latch, to be shown by a paired identity check on
  non-c0 keys before packaging); decision put to the user with the numbers. FAIL -> dn10 rejected.
  Chain lab/r2_tools/chain213.ps1 (not launched). No start after 11-16 14:00; no change after the 21:00 freeze.
- 11-15 17:12 CYCLE 42 V VERDICT: **PASS** (r4final.py, lab/results/r4c42.log 17:08). c42_dl vs c23_dl2dn on vbroad6 x
  c2v16, 2,656 pairs: d +0.122 [+0.038, +0.211], W 2,188 -> 2,304 (82.4 -> 86.7 %), HP diff +46.8 -> +62.1, both-win
  median 63.3 -> 61.0 s; sdk_ex non-c2 identical 54 / 54, sdk_ex net -6 lost (= +6), IC panel +24.
  Split read (session, not a rule input): non-mx 1,792 pairs 90.3 -> 95.3 %, d +0.148, flips +136 / -47, HP +59.1 ->
  +80.9, time 71.7 -> 65.5 s; mx9 864 pairs 66.0 -> 69.1 %, d +0.069, +67 / -40. Every pool positive (adv8 +0.135,
  bf8 +0.161, mut8 +0.258, rf8 +0.094); 15 of 16 starts positive (7,611 ft -0.066). Not a mirror artifact.
  T (blind, vbroad7, 5,312 games) started 17:08 by chain204; pick stays c23_dl2dn until T. ETA T ~02:00 11-16 with
  the dn10 screen sharing CPU until ~21:20 -> c44 ~09:00 -> c45 stage 1 ~15:30.
- 11-15 17:36 CYCLE 46 dn10 SCREEN STOPPED FOR FUTILITY at 648 / 1,792 pairs (no verdict under the 12:55 rule; dn10
  NOT adopted; T46 not run, chain213 unused, lab/_chk/c46t_c0s8.txt unused; rows kept in lab/results/c46_vb4.jsonl).
  Interim (647 scored pairs, 40 complete opponents x 16 c0 seeds, vs vbroad4 dl2dn rows): W 603 -> 604, flips
  +31 / -30, HP diff +74.9 -> +73.7, both-win median time 50.2 -> 68.5 s, wins under 45 s 267 -> 217.
  adv6_v (384): W 346 -> 360 (L 32 -> 6, D 6 -> 18), time 42.7 -> 65.5 s. bf6_v (263): W 257 -> 244 (L 6 -> 19),
  HP +84.0 -> +75.8, time 68.0 -> 76.8 s. READING: the shallower c0 turn-around trades pass-1 kills for survival -
  fewer early losses to adv, fewer early kills everywhere, more losses to bf, wins ~18 s slower. Opposite-sign pool
  effects + a time regression on the second final criterion (faster wins) -> a CI lower > 0 on the remaining 1,145
  pairs is implausible and would not justify the time cost. The in-sample probe gain (+16 / -7 on 120 hard keys) was
  selection: keys were picked where dl2dn's pass 1 went badly. LESSON: probe sets selected on the baseline's bad
  games overstate any change (regression to the mean) - screen on unselected keys first.
  CPU: chain212 killed (PID 1364); queue intact (chain204 c42 T on vbroad7 at 277 / 5,312, chains 205 / 206 / 207
  waiting). Kill chains by exact PID - a CommandLine match on the chain name also matches the calling shell.
  CYCLE 46 CLOSED: aim_up, fk360, sh48, gm15, dn10 all rejected or abandoned; c0 / c1 pass-1 geometry unchanged.
- 11-15 17:47 REAL scrim r4_dl2dn vs horse_power (D:\20261115_173601_*, 4 games, engine d925627b, the 4 fixed b2b
  scrim seeds; our build = dl2dn by node set: b2b_delay 2.0 s in c1-c3, b2b_turn_down re-fire after the c0 merge).
  First real back_to_back data for dl2dn. RESULT 2-2 (scratch scrim.py; replays = our study only, rulebook 11.3):
    c3 s24742827  W 31.4 s HP 12.5-0   pass 1 30.3 / 17.7 left (us / foe), pass 2 ATA 4.2 vs 11.1 at entry.
    c1 s3687611581 W 30.3 s HP 39.4-0  pass 1 39.4 / 39.4, pass 2 ATA 7.6 vs 16.9, foe 0 s WEZ.
    c2 s1852206098 L 77.9 s HP 0-22.0  pass 1 34.8 / 35.3, pass 2 (26.7 s) us 0.03 s WEZ, foe 0.54 s -> 12.6 / 34.7.
    c0 s462813244  L 67.7 s HP 0-38.5  pass 1 41.0 / 38.5, pass 2 (28.0 s) us 0 s WEZ, foe 0.72 s -> 10.1 / 38.5.
  VERIFIED (traces): pass 1 is an even head-on trade in all 4 (1.4-1.7 s mutual WEZ, 60-70 HP each); pass 2 decides.
  c0 loss: b2b_turn_down RE-FIRES at 17.7 s (elapsed < 30, nose far) while we leave the merge 428 vs 375 kt: roll to
    inverted costs ~0.6 s at Nz 2.5 (foe already 6.4 g), dive -80 deg to 8,250 ft at 415 kt / 8.3 g; foe slices at
    7 g / 360-375 kt, stays 1,750 ft above, ATA 0.8 vs our 21 at 3,700 ft. = the cycle-40 diagnosed class "re-fire
    LOSES when we are far faster" (mx_03) and the 11-06 the_chase c0 pass-2 loss (foe higher / slower, 6 vs 24 deg).
    c40_tdv's gate (no re-fire when > 30 kt faster) would have applied here.
  c2 loss: both loop up after the merge; we come over the top first, inverted (roll -151), ATA 0.5 at 3,700 ft /
    26.4 s (foe ATA 27) - then the nose falls THROUGH the target: Gtarget 0.8 but Nz stays 2.0-2.95 (231 kt, AOA 14
    -> 5, inverted, gravity), LOS rises as the foe climbs, RollOff flips to -149..-173, a 186 deg roll at ~56 deg/s
    takes 3.3 s; ATA 0.5 -> 56 while range closes 3,700 -> 1,040 ft. Zero fire from a first-nose-on position; the
    foe (stable roll -174, 2.5-3 g) holds ~10 deg and takes 22 HP. Same family as the 11-05 "pull-through, RollOff
    flips" traces, now at the loop top in pass 2.
  horse_power opening (all 4 cells): turns at t = 0 (no delay), descending slice 5-7 g, speed managed (c2: no AB,
    386-405 kt vs our 465 kt), nose on 5-7 s before us in c1-c3 (our 2 s delay) and after us in c0. -> the c42 gate
    (delay ends when the foe turns in) fires at once vs this opponent in c2.
  READING (hypothesis): the strongest real opponents behave like the lab MIRROR pools in c0 (even pass 1, pass 2
    lost to the re-fire) - 2 real games (the_chase 11-06, horse_power 11-15). Row re-read, vbroad4 c0, v3.13:
    c36_tdo non-mx 92.2 -> 91.5 % (+96 / -109), mx7 56.6 -> 74.3 % (+198 / -45); c40_tdv non-mx 92.2 -> 92.9 %
    (+26 / -14), mx7 56.6 -> 58.7 % (+29 / -11). The 11-15 "non-mirror = primary endpoint" lesson may undervalue
    top-team games. Direct test available: scrim seeds are fixed per scenario (rulebook 7.5-14) -> a scrim of a
    c0 / c2 variant vs horse_power is an exact paired real comparison (c1 / c3 games must repeat = control).
    Candidate scrim builds on disk: c42_tdv (c40_tdv + c42 c2 gate), c42_tdo (c36_tdo + c42 gate), c42_dl.
- 11-15 17:51 SCRIM COPIES (user: "Yes, prepare both") for a paired real rematch vs horse_power on the fixed seeds:
    my_agents/scrim_r4/r4_c42tdv.yaml  agent_name R4_c42tdv  52,741 B  sha256 6c223cb835b8b6a4...  (= _sweep/r4/c42_tdv)
    my_agents/scrim_r4/r4_c42tdo.yaml  agent_name R4_c42tdo  52,331 B  sha256 7b2bfd840aa8ac3b...  (= _sweep/r4/c42_tdo)
  Verified: tree == the sweep file (only the comment line and agent_name differ); vs c23_dl2dn, doctrine and 20 of 22
  branches identical, c0 branch == c40_tdv / c36_tdo exactly, c2 branch == c42_dl exactly. tools/validate_agent.py
  PASS for both (run with PYTHONIOENCODING=utf-8; the cp949 console cannot print the check mark).
  What the rematch can show (same 4 seeds as D:\20261115_173601_*): c1 s3687611581 and c3 s24742827 must repeat the
  dl2dn games exactly if horse_power's scrim file is unchanged (control; W 30.3 s / W 31.4 s); c0 s462813244 tests the
  re-fire change; c2 s1852206098 tests the c42 delay gate. Scrims are not submissions: SUBMIT_r4_final.yaml unchanged.
  4 real games are a direction check, not a registered verdict - any adoption still goes through the user.
  Smoke 17:58 (scratch, --fast, the 4 scrim seeds with the real sides blue / red / blue / red x 3 sdk_ex samples, 36
  games): all three scrim files 12 / 12 W; c1 and c3 games identical to r4_dl2dn (tag, HP, time) 3 / 3 each for both
  copies; c2 differs in 3 / 3 (c42 gate) and is the same for both copies; c0 differs 1 / 3 (tdv) and 3 / 3 (tdo).
  Files ready for upload; waiting for the user's scrim replays.
- 11-15 18:02 CYCLE 48 (user: "fix the weaknesses exposed by the scrim files with horse_power" + "do not overfit tuning
  to beat one opponent on four known seeds"). GUARD: no scrim game, seed or horse_power behaviour enters any design
  value or selection; the scrim only pointed at WHERE to look. Design evidence = lab rows over 166-opponent pools.
  FINDING (CPU-free, cross-fitted: opponent strength = dl2dn c0 W% on the OTHER half of the seeds; vbroad4 x 16 c0
  seeds and vbroad3 x 12, v3.13): c36_tdo (no c0 post-merge turn_down re-fire) vs dl2dn by strength class -
    vbroad4 non-mx: < 50 % 25.0 -> 54.2 % (n 72, +25 / -4); 50-75 % 71.1 -> 88.3 (128, +32 / -10); 75-99 % 85.3 ->
      86.4 (184); always-beaten 98.4 -> 94.3 (1,408, +17 / -75). mx: < 50 % 12.2 -> 57.6 (344); 100 % 98.5 -> 94.1.
    vbroad3 non-mx: 31.0 -> 57.1 (42, +11 / -0); 59.7 -> 72.2 (72); 87.3 -> 90.2 (102); 99.1 -> 95.8 (1,128, +9 / -46).
    c40_tdv (vbroad4): non-mx < 50 % 25.0 -> 51.4 (+20 / -1), always-beaten 98.4 -> 98.0 (+2 / -8); mx < 50 % 12.2 ->
      13.1 (speed gate is open in equal-speed mirrors).
  So the re-fire question is about opponent STRENGTH, not lineage: removing it gains 25-45 pp against strong foes and
  costs ~4 pp against weak ones. The 11-15 "non-mirror primary" reading hid this (non-mx pools are 79 % weak).
  IDEA: in-game proxy for a strong foe = it damaged us in pass 1 (own HP after the merge; enemy HP is not observable,
  REFERENCE). turn_down_pm(hp=): re-fire kept only while our HP >= hp (and, with kt, while < 30 kt faster = c40_tdv).
  mk_r4 --r4c48 (verified: non-c0 branches == base twin, older twins regenerate byte-identical, validate PASS):
    c48_tdh70 (HP >= 70 only), c48_tdvh70 (HP >= 70 and < 30 kt faster), c48_tdvh100 (untouched and < 30 kt faster);
    c48_2* = the same on c42_dl. Values fixed a priori (100 = "any damage", 70 = more than ~0.6 s of fire); no sweep.
  PROBE (in-sample, NO verdict): c48_tdvh70 and c48_tdvh100 on lab/_chk/c48_probe_cells.txt = 240 vbroad4 c0 keys,
    60 random per strength class (random 48, opponent-level classes from all 16 seeds; sha1 855ae3c4ddfc), paired with
    the existing dl2dn / c36_tdo / c40_tdv rows -> lab/results/c48_probe.jsonl. Picks ONE variant: the higher
    class-reweighted d vs dl2dn (weights 384 / 256 / 480 / 1,536); tie within 0.01 -> tdvh100 (the untuned value).
  V48 (fresh, registered before any row): the pick on vbroad5 (166 opp incl. mx8) x the 4 c0 seeds of vb5s16 = 664
    pairs with the existing dl2dn rows -> lab/results/c48_vb5.jsonl. RULE: all-opponent d > 0 and 95 % CI lower > 0
    (r3score --ci 0.95 --strat-cell), W not lower, HP diff >= -2, AND non-mx alone (448) CI lower >= -0.03 with W
    not lower by more than 2 games (NI: no harm against the weak majority).
  T48 (blind, only if V48 passes): the pick vs dl2dn on test3 x lab/_chk/c46t_c0s8.txt (unused so far), 1,344 pairs
    -> lab/results/c48_t3.jsonl. RULE = the test 2 NI form: d >= 0, CI lower >= -0.03, W not lower, HP >= -2.
  PASS both -> candidate c0 change for the final (twin on the queue's pick: c48_2* / plain), decision put to the
  user; a scrim rematch is a direction check only, never a rule input. No start after 11-16 14:00, no change after
  the 21:00 freeze. CPU: shares with the queue (c42 T on vbroad7 at 536 / 5,312 at 18:00).
- 11-15 18:50 CYCLE 49 (scrim weakness 2, c2 "nose falls through the target"; same no-overfit guard as cycle 48).
  SCAN (scratch nosethru.py, dl2dn x 60 random vbroad5 keys, all cells, v3.13; event = our ATA <= 3 deg at 3,000-4,500
  ft with closure >= 300 fps; nose-through = < 0.3 s own fire AND ATA >= 15 deg inside 1,000-3,000 ft): 49 events in 44
  games, 3 nose-through - ALL with |roll| > 120 (3 of 8 inverted approaches, 0 of 41 upright; mean own fire 0.75 s
  inverted vs 1.53 s upright). The 3: adv7_v/adv_13 s2468295670 c2 (t 14.9, took 50 HP for 0 dealt), mx8/mx_33
  s918981675 c3, mut7_v/mut_15 s1737432990 c2 - all in pass 1, none in pass 2 (9 pass-2 events).
  MECHANISM (traces adv_13, mut_15 = the real c2 game): we come over the top of the turn-around inverted (roll ~160),
  the foe 2,000-4,000 ft below and climbing; proportional pure pursuit pulls the nose DOWN onto it (ATA 29 -> 1 by
  4,900 ft), Gtarget falls to 0.8 but Nz stays 1.5-2 inverted, the LOS rises as the range closes -> the target crosses
  the nose, RollOff flips to -178, the 180 deg roll takes ~2.5 s at ~70 deg/s -> ATA 1 -> 28 through the whole window.
  There is no own-bank condition in the DSL; foe_below is the available proxy.
  CANDIDATE mk_r4 --r4c49 (verified: doctrine equal, one extra node per cell branch, directly before ho_pure):
    c49_hsb = c23_dl2dn + ho_stable_below (foe_below 800 + head-on HCA >= 150 + 6,500-3,000 ft + closing 600 ->
    pure, mode stable = headon_stable_low's action ahead of ho_pure); c49_hsb9 = the same from 9,000 ft.
  Values are the existing ones (800 ft = headon_stable_low's, 6,500 = ho_pure's window, 9,000 = bfc3's tested window).
  MECHANISM CHECK running (in-sample, NOT evidence): both variants on the 8 inverted-approach games of the scan.
  Any screen is registered separately before fresh rows; CPU priority stays with cycle 48 and the queue.
- 11-15 19:00 CYCLE 49 MECHANISM CHECK (in-sample, 8 inverted-approach games, NOT evidence): c49_hsb nose-through 3 -> 1
  (the remaining one, mx_33 c3, never met the node's gate), wins 6 -> 7, mean HP diff +35.1 -> +39.9, mean game time
  108 -> 72 s; but game by game it is mixed (mut_15 D -> W 45 s, mx_07 L -> W, adv_13 W 50 -> W 13 HP with 1.9 s
  mutual fire, bf_15 W -> double kill, bf_29 W -> L, rf_28 38 -> 28 HP). c49_hsb9 (from 9,000 ft): wins 6 -> 4, HP
  diff -4.4 -> DROPPED. Reading: the stable approach does remove the roll-through where it engages, and turns a
  no-fire pass into a mutual head-on trade; sign of the net effect is NOT established by 8 games.
  DECISION: c49_hsb PARKED, no screen for now. Affected share ~5 % of games -> expected effect <= ~1 pp, needs
  ~2,600 fresh pairs to see (3-4 h CPU) plus a blind stage; cycle 48 (larger expected effect, 664-pair screen) and the
  queue (c42 T, c44) have priority. Revisit only if CPU frees before 11-16 12:00 or the user re-prioritises.
- 11-15 19:08 CYCLE 48 PROBE RESULT (in-sample, 240 stratified vbroad4 c0 keys, no verdict; scores vs dl2dn):
    class (dl2dn W)   c36_tdo        c40_tdv       c48_tdvh70     c48_tdvh100
    A < 50 %          6 -> 32        6 -> 7        6 -> 32        6 -> 32      (of 60)
    B 50-75 %         36 -> 44       36 -> 37      36 -> 44       36 -> 44
    C 75-99 %         51 -> 50       51 -> 50      51 -> 50       51 -> 50
    D always beaten   60 -> 58       60 -> 60      60 -> 58       60 -> 58
    reweighted d      +0.153         +0.005        +0.153         +0.153      (HP +6.3 / +0.7 / +6.5 / +6.8)
  The gate does what it was built for: in A / B the c48 games are tick-identical to c36_tdo (60 / 60, 58-60 / 60), in D
  they are mostly identical to c40_tdv (40-42 / 60, re-fire kept while undamaged). But the 2 D losses of tdo are ALSO
  lost by both c48 variants (those are games where the weak foe did damage us) -> in this sample the gate keeps all of
  tdo's gain and removes none of its weak-opponent cost. 2 games cannot settle that; V48's 448 non-mx pairs can.
  Own HP after pass 1 (scan sample, 40 games with a pass-1 event): strong opponents median 39, weak median 100.
  PICK per the registered rule (tie within 0.01 -> the untuned value): c48_tdvh100. V48 launched 19:08: chain215
  -Pick c48_tdvh100 -Stage V, 4 workers, 664 games -> lab/results/c48_vb5.jsonl, marker r4c48v.done.
  scrim copy my_agents/scrim_r4/r4_c42dl.yaml (agent_name R4_c42dl, tree == _sweep/r4/c42_dl, validate PASS) made 19:36 at the user's request; not a submission file.
- 11-15 20:32 CYCLE 48 V48 VERDICT: **FAIL** under the registered rule (one clause); c48_tdvh100 NOT adopted, T48 not
  run (chain215 -Stage T unused, test3 x c46t_c0s8 still untouched). 664 / 664 pairs, vbroad5 x 4 c0 seeds, v3.13.
    all opponents: W 529 -> 565 (79.7 -> 85.1 %), d +0.158 [+0.002, +0.304] (CI lower > 0 PASS), flips +60 / -24,
      HP diff +43.3 -> +49.3 (PASS), both-win median 34.9 -> 37.7 s.
    non-mx (448): W 417 -> 416, d -0.004 [-0.127, +0.107], flips +13 / -14; "W not lower by > 2 games" PASS, "CI lower
      >= -0.03" FAIL. NOTE: that clause was mis-specified by me - 448 pairs on 4 seeds give a +-0.12 interval, so
      -0.03 was unreachable whatever the data; it is a power failure, not evidence of harm. Rule stands as written.
      Non-mx both-win median time 38.3 -> 61.6 s (rf7_v 34.5 -> 66.9 s, W 139 -> 135): wins against weak rf foes
      are slower without the re-fire.
    mx8 (216): 51.9 -> 69.0 %, d +0.495, +47 / -10. Pools: adv7 +0.010, bf7 +0.021, mut7 +0.094, rf7 -0.083.
    By strength (dl2dn W% on the other 3 c0 seeds): < 50 % 17.2 -> 50.8 % (n 128, +50 / -7; non-mx 33.3 -> 45.8,
      n 24); 50-75 % 81.0 -> 73.0 (n 63, +2 / -7); always beaten 96.4 -> 96.0 (n 473, +8 / -10).
  STATE OF THE c0 QUESTION (4 datasets agree: vbroad3, vbroad4, probe, vbroad5): dropping the post-merge re-fire
  gains ~+20 pp (c0 games) against opponents we beat < 75 % and costs ~0.4-4 pp and ~20 s of win time against the
  ones we always beat; non-lineage strong opponents alone: +41 / -6 flips over 138 games in 3 datasets. The damage
  gate is not shown to be better than plain c36_tdo. No variant is adoptable under the registered rules (tdo failed
  blind NI on a weak-heavy pool, tdv and c48 failed their screens narrowly). What remains is a judgment about the
  real opponent mix (break-even: strong share ~2-10 % of opponents) -> USER decision, informed by the scrim rematch
  (r4_c42tdo / r4_c42tdv vs horse_power). Twins on disk for any pick: c42_tdo, c42_tdv, c44_2tdo, c44_2tdv,
  c48_2tdvh100. CPU returned to the queue (c42 T).
- 11-15 21:05 REAL scrims 2 + 3 (D:\20261115_200002_* vs Wild_Turkey, D:\20261115_203902_* vs The_Chase; same 4 fixed
  seeds, sides swapped vs the 17:36 scrim: we are blue in c0 / c2, red in c1 / c3). Builds identified by node set:
  vs Wild_Turkey = r4_c42tdv (b2b_turn_down_pm present, c2 delay ended by the gate at 0.3 s); vs The_Chase = r4_dl2dn
  (c2 delay ran 2.0 s although the foe rolled in at 0.3 s; c0 re-fire node b2b_turn_down).
    Wild_Turkey (c42_tdv) 2-2: c2 W 31.4 s HP 31.2 | c0 W 37.0 s HP 36.6 | c3 L 98.6 s 0-15.7 | c1 L 95.7 s 0-20.0
    The_Chase (dl2dn)     1-3: c2 L 27.6 s 0-28.8 | c0 L 37.0 s 0-0.2 | c3 L 27.7 s 0-5.3 | c1 W 33.4 s HP 2.2
  Real total today 5-7 vs three top-4 teams (horse_power 2-2, Wild_Turkey 2-2, The_Chase 1-3).
  PASS 1 (all 12 games mutual head-on; damage dealt us / foe, own time under 2 deg):
    no-delay openings: hp c0 61.5 / 59.0 (0.21 s) | wt c0 90.4 / 63.4 (1.29 s) | tc c0 69.0 / 77.1 (0.78 s) |
      wt c2 with the c42 gate 85.3 / 68.8 (1.17 s, level pass at 8,650 ft)             -> 3 won, 1 lost
    delay openings: hp c3 82.3 / 69.7 | hp c1 60.6 / 60.6 | hp c2 64.7 / 65.2 | wt c3 69.1 / 77.2 | wt c1 61.2 / 72.0 |
      tc c2 46.6 / 51.9 | tc c3 72.8 / 78.1 | tc c1 70.2 / 81.3 (0-0.9 s under 2 deg)   -> 1 won, 2 even, 5 lost
    All three teams turn at t = 0; with our 2 s delay they are nose-on first and steadier (The_Chase 0.63-1.44 s
    under 2 deg). Whoever leads after pass 1 won 10 of 12; margins are tiny (lost by 0.2 and 5.3 HP, won by 2.2).
  c2: with the c42 gate (vs wt) level pass, 1.17 s tier 1, W; with the delay (vs hp, tc) dive to ~3,100-3,400 ft, 0 s
    tier 1, L twice. Different opponents, so not a paired test, but in line with the c42 V pass.
  Wild_Turkey c1 / c3: wins pass 1 by 8-11 HP, extends 60 s at up to 700 kt (we follow in rd_chase at 690 kt, range
    stays 15 kft), then an 8 g Immelmann to 13 kft / 330 kt and a head-on from above: our ATA sits at 12-13 deg for 6 s
    (proportional pull vs a rising LOS at 550-680 kt) vs its 9 deg -> tier 0.5 vs 0.75 and we die on the HP deficit.
  The_Chase c0: re-fire dive to 8,245 ft, pass 2 our ATA 1.0 vs 9.6 - lost by 0.2 HP on the pass-1 deficit alone.
  CPU-free re-read (vbroad v3.11, 300 c3 pairs, 2 seeds only): c24_c3nd (no c3 delay) strong class 35 -> 77 %,
    always-beaten 95.5 -> 86.5 % (mx 85.7 -> 51.8, non-mx 98.1 -> 95.7): removing the delay outright hurts.
- 11-15 21:05 CYCLE 50 PRE-REGISTRATION (before any row; no c50_* result file exists). Idea: cycle 42's gate (the
  extend-first delay ends once the foe turns toward us = one_circle; unchanged against foes that also extend) in c1
  and c3 as well. Not tuned on any scrim: the gate and its condition are cycle 42's, the cells are simply the other
  two delay cells. mk_r4 --r4c50 (verified): c50_g13 = c23_dl2dn + gate in c1 / c3 (differs in branches 1, 3 only);
  c50_g123 = c42_dl + gate in c1 / c3 (differs from c42_dl in 1, 3 only). validate PASS.
  V50 (fresh): c50_g13 on lab/_chk/c50_vb5c13_cells.txt = vbroad5 (166 opp incl. mx8) x the 4 c1 + 4 c3 seeds of
    vb5s16, 1,328 keys (sha1 dcc1bfad5a23), paired with the existing dl2dn v3.13 rows -> lab/results/c50_vb5.jsonl.
    RULE: d > 0 and 95 % CI lower > 0 (r3score --ci 0.95 --strat-cell), W not lower, HP diff >= -2, each of c1 and
    c3 alone d >= 0, and non-mx alone (896 pairs) d >= 0 with W not lower (point estimates; no CI clause - lesson V48).
  T50 (blind, only if V50 passes): c50_g13 vs c23_dl2dn on test3 x 8 fresh seeds (4 c1 + 4 c3, generated only after
    a V pass with random 20261124) -> lab/results/c50_t3.jsonl. RULE = test 2 NI form (d >= 0, CI lower >= -0.03, W
    not lower, HP >= -2).
  PASS both -> candidate for the final on top of the queue's pick (c50_g123 if c42 is adopted); user decision.
  No start after 11-16 12:00; nothing changes after the 21:00 freeze. Chain lab/r2_tools/chain216.ps1, 4 workers.
- 11-15 21:45 REAL scrim 4 = PAIRED REMATCH vs The_Chase (D:\20261115_21330*; our build = r4_c42dl: c2 delay ended by
  the gate at 0.3 s, c0 node b2b_turn_down). Same 4 seeds and sides as the 20:39 dl2dn scrim.
    CONTROL: c0 s462813244, c1 s3687611581, c3 s24742827 replays are byte-identical to the 20:39 games (diff of the
    whole body) -> The_Chase's scrim file is unchanged, the engine is deterministic, and c42_dl == dl2dn outside c2
    in a real match. (c0 L by 0.2 HP, c1 W by 2.2 HP, c3 L by 5.3 HP, as before.)
    c2 s1852206098: dl2dn L 27.6 s 0-28.8  ->  c42_dl W 65.0 s 32.8-0. Pass 1 damage dealt / taken 46.6 / 51.9 ->
    86.3 / 67.2; our mean window ATA 8.7 -> 1.7 deg (foe 6.7 -> 5.5); merge altitude ~3,100 ft (after a dive) ->
    7,890 ft (level). Passes 2-3 no fire by either jet, kill on pass 4 (0.51 s at 13 deg); recover_hard_deck fired
    53.2-59.3 s, our minimum altitude 2,132 ft (close to the deck: a risk to keep in mind, not a loss here).
  Result vs The_Chase: dl2dn 1-3 -> c42_dl 2-2. With the Wild_Turkey c2 game (c42_tdv, W 31.4 s) the cycle 42 gate
  is 2 for 2 in real c2 games; the delay build is 0 for 2. One paired real flip = direction check, in line with the
  V pass (82.4 -> 86.7 %); the blind T verdict still decides the pipeline pick.
- 11-15 22:10 USER BRIEF (pasted): turn the scrim findings into controlled lab experiments - (1) first-pass losses in
  delay cells vs t = 0 turners, (2) the c2 inverted-approach nose-through, (3) disengage-and-return; c0 re-fire
  strength dependence = hypothesis to verify; diverse scenarios, nothing tuned to named teams or scrim outcomes; paired
  vs the best checkpoint on identical opponents / starts / seeds; strong mirror + non-mirror pools; measure W, HP diff,
  first-pass damage, firing alignment, regressions by cell; scrims only set priorities and check lab-validated changes.
  PROGRAM (cycle 51; best checkpoint = c23_dl2dn until the c42 T verdict, then the pipeline pick):
   (1) = cycle 50 V50 (running; the paired design isolates t = 0 turners: games the gate does not fire in are
       identical). After V50: by-strength / mx / non-mx split from rows + a non-fast re-run of ~150 changed keys per
       agent for pass-1 damage and window ATA (league scan).
   (3) SCENARIO POOL lab/archetypes/run1 (lab/r2_tools/mk_runner.py, 48 opponents, all validate): 12 strong bases
       (6 hardest non-mx + 5 hardest mx of vbroad5 by dl2dn W%, + c23_dl2dn itself) x extend after the first close
       merge (< 800 ft, latched) until 50 / 80 s x level / climb 4,000 ft; then the base tree re-engages. Generic
       family, no team data in it. Trace check (dl2dn vs run_45, run_04, c1): foe runs to 610-710 kt, we follow in
       rd_chase to 590-685 kt while the range opens to 17-22 kft, it returns (one from 4,700 ft above) and we merge
       at 490-550 kt -> double kill at 67 s / win by 0.6 HP at 97 s. The behaviour reproduces.
       Seeds lab/_chk/run_s8.txt (random 20261125, 2 per cell, sha1 57113b8bea01): run_s4a = first 4 (exploration),
       run_s4b = last 4 (confirmation, untouched until a candidate is chosen).
       CANDIDATES mk_r4 --r4c51 (verified: doctrine equal, cell branches only): c51_rdg = no rundown while the
       range is opening and beyond 9,000 ft (falls through to normal pursuit at regulated speed); c51_rdgh = the same
       + trail aimed 3,000 ft above the foe. Values: 9,000 ft = bfc3's head-on window, 3,000 ft = one WEZ length;
       not swept.
       EXPLORATION (no verdict): dl2dn / c51_rdg / c51_rdgh x run1 x run_s4a, NON-fast (pass scan) ->
       lab/results/c51_run.jsonl, 576 games. CONFIRMATION RULE (registered now): the better variant vs dl2dn on run1 x
       run_s4b (192 pairs): d > 0, W not lower, HP diff >= 0; AND regression check on lab/_chk/c51_reg_cells.txt
       (random 400 vbroad5 keys, all cells, to be drawn with random 51 before the run): games identical or net wins
       lost <= 2 and HP diff >= -1. Both -> candidate for the final (user decision); else rejected.
   (2) c49_hsb: needs an enriched scenario set (inverted approaches are ~13 % of games). Plan: screen fresh seeds for
       starts where dl2dn's first approach is inverted (20 s sims), then paired c49_hsb vs dl2dn on those seeds x
       vbroad5. Queued after (3) exploration; CPU permitting.
   c0 re-fire: verified so far on 4 datasets by strength class (V48 fresh: < 50 % 17 -> 51 %, always-beaten 96.4 ->
       96.0 %); remains a user decision, no further CPU now.
  CPU: 4 cores. Committed ~14,400 games vs ~15,000 capacity to the freeze -> cycle 45 (optional blind re-check) will
  be skipped by its own guard; cycle 44 keeps running after c42 T but is at risk if anything slips.

### 11-15 23:21 cycle 51: confirmation prepared (no verdict yet)
- Regression key set drawn BEFORE any confirmation row: `lab/_chk/c51_reg_cells.txt` = 400 of the 2,656 vbroad5 keys,
  `random.Random(51)` shuffle, sorted (sha1 0cebaaf130c5; cells c0 109, c1 109, c2 91, c3 91).
- `lab/r2_tools/chain218.ps1 -Pick <variant>`: dl2dn + pick x run1 x run_s4b non-fast -> `lab/results/c51_conf.jsonl`;
  pick x reg keys fast -> `lab/results/c51_reg.jsonl`; marker `r4c51c.done`. Scorer: scratchpad `c51.py ROWS [SEEDFILE]`
  (paired W / d / flips / HP, pass-1 net damage, return-merge kcas / ata_min / net damage, by seed / variant / base).
- Exploration interim (peek, 53 rdg pairs, not a verdict): dl2dn already wins ~85 % vs run1; rdg arrives slower at the
  return merge (462 -> 429 kt) with better ata_min (7.1 -> 2.5 deg) but no win gain so far (+3 / -5). 12 of 53 games
  end hard_deck in both agents - check who crashes when the exploration is complete.

### 11-16 00:28 cycle 51 exploration result (run1 x run_s4a, 192 pairs each, non-fast; no verdict) -> pick c51_rdgh
- dl2dn vs run1: W 76.6 % (c0 56.2, c1 66.7, c2 91.7, c3 91.7); mx-based runners 66.2 %, non-mx 87.5 %, own tree 62.5 %.
- c51_rdg (no rundown while range opens beyond 9 kft): W 76.6 -> 77.6 %, d +0.031 +-0.160, flips +15 / -13. Return merge
  kcas 457 -> 438, our ata_min 9.6 -> 4.2 deg, net damage there +5.4 -> +6.4. Aim better, wins flat. Not picked.
- c51_rdgh (+ trail aimed 3,000 ft above): W 76.6 -> 82.8 %, d +0.177 +-0.178, flips +27 / -15, HP diff +37.0 -> +37.3.
  Return merge kcas 457 -> 412, ata_min 9.6 -> 2.8 deg, net damage +5.4 -> +7.7, mean game time 75.9 -> 70.4 s.
  By cell: c0 56.2 -> 70.8 (+14 / -7), c1 66.7 -> 72.9 (+9 / -6), c2 91.7 -> 95.8, c3 unchanged. T50 / T80 / level / climb
  all about +6 pp. mx bases 66.2 -> 78.8 (+15 / -5); NON-MX bases 87.5 -> 85.4 (+7 / -9) = no gain there; own tree +5 / -1.
- Pool limitation: 47 of 192 games end hard_deck, ALL the runner crashing (c3 28 of 48, c2 16-17 of 48) - the low cells
  are partly degenerate (extend from a low merge flies it into the deck), so c2 / c3 say little; signal is c0 / c1.
- Interval touches zero and 4 seeds only -> exploration evidence, nothing more. CONFIRMATION launched 00:28:
  chain218 -Pick c51_rdgh (PID 14276, 3 workers) -> c51_conf.jsonl (384 non-fast games) then c51_reg.jsonl (400 fast).
  Rule as registered 22:10. Marker lab/results/r4c51c.done.
- Side effect to watch: the change is NOT confined to the post-merge chase. Pass 1 (timing or damage) differs from
  dl2dn in 96 of 192 rdgh games (c0 12, c1 28, c2 28, c3 28) and 44 of 192 rdg games - the gate / trail node also fires
  in the opening turn-around (back-to-back start = range opening beyond 9 kft). The regression check on the 400
  standard keys is therefore the deciding half of the rule, not a formality.

### 11-16 01:42 V50 FAIL: the c42 turn gate in c1 / c3 (c50_g13) loses badly - delay stays in c1 / c3
- 1,328 pairs vs c23_dl2dn on vbroad5 x 8 fresh c1 / c3 seeds (pinned scorer): d -0.337 [-0.471, -0.224], wins +33 / -182,
  W 86.1 -> 74.8 %, HP diff +63.3 -> +43.1. Rule needed d > 0 with CI lower > 0 -> FAIL on every clause.
- c1 84.3 -> 68.2 % (+16 / -123), c3 87.8 -> 81.5 % (+17 / -59). All 8 seeds negative (c1 -11 to -19 pp, c3 -4 to -10 pp).
- Cross-fitted class (dl2dn W % on the same opponents' c0 / c2 vbroad5 rows): <75 c1 66.7 -> 51.0, c3 76.0 -> 64.6;
  75-99 c1 88.5 -> 70.5, c3 88.2 -> 83.7; =100 c1 96.2 -> 82.6, c3 99.5 -> 95.7. No class gains.
- mx 66.0 -> 50.0 % (+7 / -76; 288 of 432 games identical), non-mx 95.8 -> 86.8 % (+26 / -106). Both sides negative.
- CONTRADICTS the scrim-derived hypothesis for c1 / c3: ending the delay when the foe turns in is worse than holding it,
  against strong and weak, mirror and non-mirror. Consistent with c24_c3nd (old engine). The 8 real delay-cell games
  (1 W, 2 even, 5 L on pass 1) were a small sample vs three top teams; the lab does not support removing or gating the
  delay there. c50_g13 / c50_g123 rejected; no T50. The c2 gate (c42_dl) is a separate, cell-specific result.
- Mechanism measurement (not a verdict): chain219 = both agents non-fast on 80 unselected V50 keys
  (`lab/_chk/c50_p1_cells.txt`, random 50) -> `lab/results/c50_p1.jsonl`, marker r4c50p.done.

### 11-16 02:25 c50 mechanism sample + cycle 51 confirmation, runner half (regression half still running)
- c50 mechanism (80 unselected V50 keys, both agents non-fast, `lab/results/c50_p1.jsonl`): the gate makes pass 1 worse
  by geometry, not by luck. dl2dn enters pass 1 at 356 kt, aim 3.4 deg vs foe 19.9, deals 64.6 / takes 24.6, wins pass 1
  in 80 %. c50_g13: 303 kt, about 3,000 ft higher, aim 7.1 deg vs foe 16.2, deals 50.4 / takes 33.3, wins pass 1 in 47.5 %.
  In the 58 games where pass 1 changed: speed 348 -> 275 kt, our aim 3.5 -> 8.7 deg, pass-1 wins 89.7 -> 44.8 %.
  So in the lab the c1 / c3 delay is a first-pass ASSET (fast, nose-on entry), the opposite of the scrim impression.
  UNRESOLVED: real top teams still beat that pass 1 (their aim at entry is as good as ours; the pool's is ~20 deg).
  The pool has few opponents that match our entry aim in delay cells; no supported fix, nothing changed.
- Cycle 51 confirmation, runner half (run1 x run_s4b, 192 pairs, seeds never used before): c51_rdgh vs dl2dn
  W 68.2 -> 83.3 %, d +0.484 +-0.201, flips +39 / -10, HP diff +32.1 -> +32.5 -> runner clauses PASS (d > 0, W not
  lower, HP >= 0). Return merge: kcas 461 -> 416, our ata_min 9.6 -> 3.0 deg, net damage +0.6 -> +5.1.
  c0 41.7 -> 77.1 (+19 / -2), c1 50.0 -> 85.4 (+18 / -1), c2 89.6 -> 87.5 (0 / -1), c3 91.7 -> 83.3 (+2 / -6).
  mx bases 48.8 -> 73.8 (+28 / -8), non-mx 87.5 -> 90.6 (+5 / -2), own tree +6 / 0. T50 +24 / -5, T80 +15 / -5.
  Watch: c3 negative on this seed (low cell, runners deck-crash there; our hard_deck wins 46 -> 42).
- Regression half (400 standard keys, fast) at 177 of 400; verdict when r4c51c.done appears.
- Twin prepared for the case both c42 T and c51 pass: `c51_2rdgh` = c42_dl + rd_gate(climb 3000) (mk_r4 --r4c51;
  differs from c51_rdgh only in the c2 branch, doctrine equal, validator PASS; c51_rdg / c51_rdgh regenerate identical).

### 11-16 02:58 cycle 51: confirmation PASS (both halves) -> T51 blind adoption test pre-registered
- Regression half (c51_rdgh vs dl2dn rows of vbroad5 on the 400 pre-drawn keys, fast): W 337 -> 337 (84.2 %), flips
  +12 / -12, net wins lost 0 (<= 2), HP diff +54.9 -> +54.6 (-0.3 >= -1) -> PASS. 308 of 400 games identical.
  c0 89 -> 87, c1 94 -> 94, c2 75 -> 75, c3 79 -> 81. mx +12 / -7; NON-MX +0 / -5 (94.8 -> 92.9 %: bf_15, bf_29 c0,
  mut_03 c1, rf_25 x2 c1 W -> double kill after 140-200 s). Rule passes, but 0 / -5 vs non-mirror is the open risk.
- With the runner half (02:26 entry) the registered cycle 51 confirmation rule is PASS: c51_rdgh "counts".
  CONFIRMED: no rundown + high trail while a foe opens beyond 9 kft wins the return merge (exploration and unseen seeds).
  UNRESOLVED: (a) net effect on a blind standard pool, esp. non-mirror; (b) whether real opponents run often enough
  to matter (1 of 3 scrimmed teams did, in 2 of its 4 games).
- T51 (blind, registered BEFORE any test3 row exists; lab/results/test3.jsonl absent): pick + rdgh vs pick on
  test3 (168 opponents) x 8 fresh seeds = 1,344 pairs, fast. Seeds: `random.Random(20261125)` stream, skipping every
  seed already in lab/_chk -> c0 2238283964 2626037404, c1 1052006857 2060675029, c3 1276992619 2682107391
  (`lab/_chk/t51_nc2.txt`), c2 1703867150 779796182 (`lab/_chk/t51_c2.txt`).
  Part 1 now: c23_dl2dn + c51_rdgh on the 6 non-c2 seeds (chain220 -> `lab/results/t51.jsonl`). c0 / c1 / c3 branches
  are identical in c23_dl2dn / c42_dl and in c51_rdgh / c51_2rdgh, so these rows hold for either pick.
  Part 2 after the cycle 42 verdict: the 2 c2 seeds for the then-current pick and its rdgh twin.
  RULE (non-inferiority; the standard pool has almost no runners, expected effect ~0, so no "d > 0" clause; margins
  sized to flip noise: ~6 % of games flip -> sd of net wins ~9): all 1,344 pairs: net wins lost <= 13 (1 %), HP diff
  >= -1; no cell with net wins lost > 10 (3 % of 336). PASS before the 11-16 21:00 freeze -> the anti-runner twin of
  the final pick is the adoption candidate, subject to the freeze checklist (validator, sdk_ex smoke, sha) and to
  cycle 44: if c44 also changes the pick, the c2 branch needs its own rdgh twin + c2 rows, else rdgh is not stacked
  on c44. FAIL / late -> not adopted, pick unchanged.
- CPU: cycle 43 has no twin for dl2dn / c42_dl picks (skips); cycle 44 (5,300 games) + T51 (2,688) fit before 21:00.
- 02:58 T51 part 1 launched: chain220 PID 6080 (3 workers), 2,016 fast games -> lab/results/t51.jsonl, marker r4t51a.done.
- Checked the one "0 HP vs 100 HP" regression loss (mx_25, seed 918981675, c3, red): health_zero at 30.5 s, i.e. shot
  on the first passes of a mirror game, not a deck crash. Fast and full runs of the same key are identical (verified
  on mx_25 / 2779238627). Reg check end reasons: health_zero 386, timeout 8, hard_deck 6.
- Scrim copies (body identical to the lab twins, validator PASS): `my_agents/scrim_r4/r4_c51rdgh.yaml` (= c51_rdgh,
  on dl2dn) and `my_agents/scrim_r4/r4_c51rdgh2.yaml` (= c51_2rdgh, on c42_dl). Use: independent check vs a team that
  disengages and returns; NOT evidence for standard opponents.

### 11-16 04:32 cycle 42 T FAIL (blind) -> pick stays c23_dl2dn; T51 part 2 launched
- C42 T (vbroad7 x c2t16, one shot, 2,656 pairs, verdict 03:47): d +0.027 (>= 0 PASS), 95 % CI [-0.057, +0.121]
  (lower >= -0.03 FAIL), W 2147 -> 2171, HP +11.2 -> registered FAIL. r4final kept final = c23_dl2dn
  (SUBMIT_r4_final sha256 641f129c... unchanged). The V effect +0.122 shrank to +0.027 on blind data: the c2 gate is
  at best a small gain, not shown; the paired real flip vs The_Chase stays an anecdote. c42_dl NOT adopted.
  (My waiter missed the verdict - the log is UTF-16, grep needs tr -d '\000' first; found at 04:30.)
- Cycle 43: no twin for dl2dn -> skipped (r4c43.done exit 1). Cycle 44 started 03:48 (pick c23_dl2dn, twin c44_dl).
- T51 part 2 (chain221, 2 workers, launched 04:32): test3 x the 2 c2 seeds for c23_dl2dn + c51_rdgh (the T51 pair) and
  c44_dl + c51_4rdgh (new twin = c44_dl + rd_gate(climb 3000), mk_r4 --r4c51; differs from c51_rdgh only in the c2
  branch, doctrine equal, validator PASS; counts only if cycle 44 passes) -> lab/results/t51_c2.jsonl (1,344 games),
  marker r4t51b.done. c51_2rdgh (on c42_dl) is now moot.
- If T51 passes: final candidate = c51_rdgh (pick dl2dn) or c51_4rdgh (pick c44_dl, with its own c2 rows vs c44_dl
  under the same c2 clause: net wins lost <= 10 of 336).

### 11-16 07:10 user question: "dl2dn lost more than the agent after it?" - yes; c42_dl vs dl2dn record laid out
- Raw record, c42_dl vs c23_dl2dn (c2 games only, all paired): V vbroad6 W 2188 -> 2304, L 363 -> 282, flips +203 / -87;
  T vbroad7 (blind) W 2147 -> 2171, L 416 -> 398, flips +175 / -151 (sign test p ~0.18); sdk_ex panel net +6 of 72,
  IC panel net +24 of 288; real scrims vs The_Chase 1-3 -> 2-2. Never worse in any dataset.
- The T FAIL is the registered CI clause (lower >= -0.03 on 2,656 pairs needs d >= ~+0.06), i.e. "gain not proven",
  NOT "dl2dn is better". Expected value favours c42_dl by a small margin (blind +0.9 pp of c2 games = ~+0.2 pp
  overall; pooled V + T +2.6 pp of c2). Which to submit = USER DECISION (asked); the pipeline keeps dl2dn unless told.
- To keep that option open for the anti-runner change: chain222 (after part 2) adds c42_dl + c51_2rdgh on the T51 c2
  seeds -> t51_c2.jsonl, marker r4t51c.done. Not covered if the user picks c42_dl: cycle 44 tests c44_dl vs dl2dn only
  (c44_2dl = both c2 changes stacked is untested blind).

### 11-16 07:18 USER DECISION: "Yes, use c42_dl" -> my_agents/SUBMIT_r4_final.yaml = c42_dl (override of the T FAIL)
- The user chose c42_dl over dl2dn after seeing the full record (entry above): gain not proven by the registered rule,
  never worse in any dataset. This is a user override of the pipeline verdict, not a rule PASS.
- Done with the pipeline's own step: `r4final.py finalize c42_dl` (load_policy check, atomic replace, state final =
  c42_dl). Backups: lab/_chk/SUBMIT_r4_final.before_c42dl.yaml (= dl2dn bytes), lab/_chk/r4final_state.before_c42dl.json.
  SUBMIT_r4_final.yaml: 51,931 B, sha256 13245c69a3023281..., agent_name R4_c42_dl, body identical to
  my_agents/_sweep/r4/c42_dl.yaml (lines 3+), validator PASS; vs SUBMIT_r4_dl2dn.yaml: doctrine equal, 22 branches,
  only branch 2 (b2b c2) differs. Fallback unchanged: SUBMIT_r4_dl2dn.yaml sha256 641f129c73fbd128...
- Effect on the running cycle 44 chain: its verdict step re-reads the pick -> (c42_dl, c44_2dl), no rows for that
  pair -> fail-closed, the file is NOT overwritten. The c44_dl vs dl2dn rows still land and get scored by hand as
  information. c44 stacked on c42_dl (c44_2dl) is untested blind -> not stacked.
- Anti-runner change: twin for this pick = c51_2rdgh; its c2 rows come from chain222 (T51 part 3).
- Checklist item 4 running: lab battery (lab/battery_v340d.txt, 40 games headon / neutral / perch) on the final file
  -> lab/results/b340d_final_c42dl.json; expected identical to b340d_c23_dl2dn.json (non-b2b scenarios never reach
  the changed branch).

### 11-16 07:34 final file checks on SUBMIT_r4_final.yaml = c42_dl: all PASS (session restarted 07:30, chains survived)
- Lab battery (battery.py, lab/battery_v340d.txt, 40 games headon / neutral / perch): 40-0-0, 120 / 120 pts, 39 kills,
  HP +85.3 -> all 40 games identical to b340d_c23_dl2dn.json (tag, time, HP). lab/results/b340d_final_c42dl.json.
- back_to_back smoke (3 sdk_ex opponents x the 4 scrim-cell seeds, fast): packaged file == c42_dl sweep in 12 / 12
  games; vs SUBMIT_r4_dl2dn identical in the 9 non-c2 games, different only in the 3 c2 games; 12 W each.
- Validator PASS, state final = c42_dl, sha256 13245c69a3023281... (final), 641f129c73fbd128... (fallback).
- The Claude session ended ~07:20 and resumed 07:30: detached chains 206 (c44), 220 / 221 / 222 (T51) kept running;
  non-detached waiters died and were re-armed. Lesson stays: only detach.ps1 launches survive.
- Still open before the 21:00 freeze: T51 (anti-runner twin c51_2rdgh for this pick), cycle 44 rows (information only).

### 11-16 07:55 queue redirected to the user's pick (c42_dl); session restarted again 07:46, waiters re-armed
- Cycle 44: chain206 had run only c23_dl2dn rows (2,175 of 2,656 on vbroad10 x c2lo16; no twin row yet) and its
  verdict was already fail-closed (pick changed). Stopped by exact PID (taskkill /T /F /PID 14676; vbroad10.jsonl
  intact, 2,175 parseable lines) and RELAUNCHED unchanged (PID 2760, 07:49): it now reads pick c42_dl, twin c44_2dl =
  the twin pre-registered for that pick (11-14 20:10: "c44_2dl <- c42_dl"). Rule, data set, panels and the 21:00
  deadline are the registered ones; PASS -> the pipeline writes SUBMIT_r4_final = c44_2dl. The 2,175 dl2dn rows stay
  as information (c42_dl vs dl2dn on low c2 starts once the c42_dl rows exist).
- T51 part 2: stopped (PID 11548) once c23_dl2dn + c51_rdgh had all 336 c2 rows each; the c44_dl / c51_4rdgh pair is
  moot. Marker r4t51b.done written by hand -> chain222 (part 3: c42_dl + c51_2rdgh on the c2 seeds) started.
- T51 verdict pair for the current pick: c0 / c1 / c3 rows of c23_dl2dn vs c51_rdgh (identical branches) + c2 rows of
  c42_dl vs c51_2rdgh. Rule unchanged (02:58 entry).
- If c44 passes AND T51 passes: stacking rdgh on c44_2dl needs one more twin + c2 rows; decide then, ask the user.

### 11-16 08:42 REAL scrim 4 vs The_Chase (08:31; our build = c42_dl final; files in the session uploads folder) = 1-3
- c2 (s1852206098, blue): W 33.1 s, HP 41.2 / 0. c0 (s462813244): L 37.0 s 0 / 0.2. c1 (s3687611581): L 33.1 s 0 / 11.0.
  c3 (s24742827): L 27.7 s 0 / 5.3. The_Chase scrims so far: dl2dn 1-3, c42_dl 2-2, c42_dl 1-3.
- Determinism check: c0 and c3 are tick-identical to both 11-15 scrims (same HP to the decimal). c1 pass 1 identical
  (us 100 -> 18.7, foe 100 -> 29.8), pass 2 differs (11-15 we won 2.2 / 0; today foe wins 11.0 / 0, it fires from
  2,430 ft instead of 2,090). c2: our first 0.7 s identical, the foe now dives at t = 1.5 s (pitch -50..-65, down to
  2,775 ft; 11-15 it stayed near 6,400 ft) -> The_Chase CHANGED its agent overnight (c2 opening, c1 pass 2).
- c2 with the c42 gate: third real c2 win of 3 (Wild_Turkey, The_Chase x2 incl. vs the new split-S opening): pass 1
  our aim 0.5 deg vs 12.2, dealt 86.7 / took 46.2. RISK seen again: we follow at pitch -58..-74 deg,
  recover_hard_deck holds 18.5-27.5 s, min altitude 1,747 ft (11-15: 2,132 ft).
- LOSS MECHANISM (all 3, pass 1 trade then the HP leader finishes on pass 2; deficits 8.1 / 11.1 / 5.3 HP, final
  margins 0.2 / 11.0 / 5.3): inside the WEZ the foe holds ATA 0.8-1.3 deg to the merge, ours leaves the < 2 deg tier
  early. c1: our ATA 1.1 at 2,850 ft -> 1.9 at 1,930 -> 2.3 at 1,620 -> 3.2 at 1,010 -> 4.8 at 400 ft with G target
  1.0-1.4 until 700 ft (foe 1.0-1.3 throughout). c3: both drift, we cross 2 deg at ~2,550 ft, the foe at ~2,000 ft.
  c0: roll reversal at 4,200 ft (dphi 175) throws ATA 0.1 -> 3.7 deg right at WEZ entry; back under 2 deg only at
  1,960 ft. Each 0.2 s in the 37.5 instead of the 50 HP/s tier = 2.5 HP.
- Fits cycle 46 (11-15): pass-1 aim tier is where strong aimers beat us; in the lab sh48 (slant_ft_hi 4,800) doubled
  our < 2 deg share (19 -> 38 of 60) but lab wins stayed flat (pool foes do not punish it). g_full_ata_deg is already
  at its minimum (20); g_min 1.5 no effect (cycle 10, 46).
- Mechanism probe (information only, no verdict): scratchpad tiers.py = WEZ seconds per damage tier in pass 1 and our
  ATA at 2,500 / 1,500 / 700 ft, c42_dl vs c52_sh48 (= c42_dl + slant_ft_hi 4,800, selector identical, validator
  PASS) on 12 strong opponents x the c0 / c1 / c3 runner-exploration seeds (36 games each).

### 11-16 08:52 USER ORDER "Make our first-pass aim tier better" -> CYCLE 52 (registered before any c52 row)
- Target (from the 08:31 scrim + cycle 46): hold the < 2 deg tier through the head-on gun window (3,000 -> 500 ft) and
  enter it without the roll reversal. Not tuned to the scrim seeds or to The_Chase: every test below uses lab pools.
- Candidates (mk_r4 --r4c52; base c42_dl = the final; verified: doctrine equal except sh48, only the 4 cell branches
  differ, one intended change each, validator PASS):
    c52_gts    new node ho_gun before gun_track (is_head_on 150 + in_gun_envelope 3,000 / 30 + closing 600): pure, mode stable
    c52_gtl2   ho_gun with pursuit lead, lead_time_s 0.2 (g_full_ata_deg 20)
    c52_gtl4   ho_gun with lead 0.4
    c52_hos    ho_pure (6,500-3,000 ft approach) in mode stable
    c52_hr8    ho_pure window from 8,000 ft (non-stable)
    c52_hosgts hos + gts
    c52_sh48   doctrine slant_ft_hi 4,800 (cycle 46: < 2 deg share 19 -> 38 of 60, lab wins flat)
  g_full_ata_deg is already at its floor (20); g_min 1.5 had no effect (cycles 10, 46).
- EXPLORATION (no verdict): chain223 = c42_dl + the 7 on lab/_chk/c52_x_cells.txt (72 UNSELECTED vbroad5 keys, random 52,
  18 per cell, 20 mx; sha1 c799af65f022), non-fast -> lab/results/c52_x.jsonl (576 games). Read-out per agent, paired
  with c42_dl: pass-1 dealt, taken, net; our ata_in / ata_min; share of games with pass-1 ata_min < 2; W; HP; by cell.
  Pick at most 2 for confirmation: best pass-1 net gain with W not lower than c42_dl by more than 2 games.
- CONFIRMATION RULE (registered now, keys drawn before the run from the vbroad5 keys NOT in c52_x_cells, random 53,
  60 per cell = 240, lab/_chk/c52_v_cells.txt; pick vs c42_dl, non-fast): (a) pass-1 net damage (dealt - taken) paired
  mean > 0 with 95 % CI lower > 0 (bootstrap over opponents); (b) wins not lower; (c) HP diff >= -1; (d) no cell with
  net wins lost > 3. PASS -> blind non-inferiority on test3 x the T51 seeds (rows of c42_dl / c23_dl2dn exist there):
  net wins lost <= 1 % of pairs, HP >= -1. Both PASS before 21:00 -> adoption candidate, put to the user with a scrim
  copy (the lab cannot show wins vs top-tier aimers; the scrim is the independent check). Otherwise not adopted.
- CPU: cycle 44 (chain206, PID 2760) PAUSED by exact PID at 08:52 to give this order the machine (result files intact:
  vbroad10 2,845 rows, panels done). It can be relaunched unchanged until ~12:30 and still finish before 21:00; later
  it is dropped. T51 parts 1 / 3 keep running. The tick probe (tiers.py) was stopped after 6 games (superseded).

### 11-16 09:56 cycle 52: screen 1 read-out + ROOT CAUSE of the unstable first-pass aim (tick traces) + screen 2
- USER BRIEF 09:45: use all findings + scrim weaknesses; fix first-pass losses, unstable aim, nose oscillation, missed
  firing opportunities; keep proven strengths; diverse validation, no overfitting; deliver best validated + fallback by
  21:00 KST. -> cycle 52 has the machine; cycle 44 stays paused and is DROPPED (cannot restart in time).
- Screen 1 (72 unselected keys, paired vs c42_dl: W 59, pass-1 dealt 61.7 / taken 25.2, our ata_in 4.1 / ata_min 3.8,
  < 2 deg in 24 of 72 games): gts W 62 (+8 / -5), ata_min 3.2, < 2 deg 37, but dealt 58.7 (c0 -11) -> mixed |
  gtl2 / gtl4 no aim effect (lead in the gun phase does nothing) | hos W 52 (+8 / -15), ata_in 9.8, dealt 33.3 ->
  REJECTED | hosgts W 53, dealt 30.3 -> REJECTED | hr8 identical to base in 72 / 72 games (no effect) | sh48 at 33 of
  72: W 28 -> 25, dealt -4.1 (not better).
- ROOT CAUSE (scratch p1trace.py; c42_dl vs mx_22, seed 3935303161 c1, tick by tick): the nose is ON the target at
  4,500 ft (ATA 0.1 deg) when the doctrine initial pull fires (gmode initial_pull, Gtarget 7.0, slant band 4,500-4,000
  ft): ATA 0.0 -> 3.9 deg in 0.3 s, the roll command flips ~180 deg (dphi +-178), the jet rolls 273 deg during the
  window and sits at 5-6 deg; 0 s in the < 2 deg tier, dealt 60.9. Same signature in the real c0 loss (Gtarget 7.0 at
  4,219 ft, dphi 175, ATA 0.1 -> 3.7). Known trade (cycles 6 / 12 / 19): the pull is what nulls a 5-7 deg approach
  error, so a global band change trades one case for the other (no pull at all: "ATA 9 -> 6.3 at 3 kft").
  Probes on that game: slant lo = hi (4,000 or 6,000) -> no pull, ATA 0.3 at 4 kft, 1.2 at 3 kft, 2.7 at 1.5 kft,
  0.5 s in tier, dealt 67.4 | band 5,500-6,000 -> 1.2 s in tier, dealt 76.4 | band 4,000-6,000 -> 14 deg (worse) |
  initial_pull_g 6 slightly smaller jump | initial_pull_aspect_deg 90 / 150 no effect | mode stable (hos) has NO
  initial pull (gmode stable_track): ATA 0.6-1.1 deg to 2,500 ft, 0.95 s in tier, dealt 73.0, game L -> W.
  So hos failed in screen 1 only because stable cannot null a LARGE approach error.
- New candidates (mk_r4 --r4c52; older twins regenerate byte-identical; validator PASS):
    c52_hh2 / hh35 / hh5  node ho_hold before ho_pure: is_head_on 150, 5,000-3,000 ft, closing 600, NOT nose_far X
                          (X = 2 / 3.5 / 5 deg) -> pure, mode stable. Aligned -> hold without the pull; else unchanged.
    c52_hh35g             the same hold from 5,000 ft through the gun window (before gun_track) while ATA <= 3.5 deg
    c52_s40               doctrine slant lo = hi = 4,000 (no pull anywhere) | c52_s5560 band 5,500-6,000
    (c52_s40gts / s5560gts generated, not screened)
  Trace check: hh35 same game 0.95 s in tier, dealt 73.2, W; hh35g 1.35 s in tier (of 1.6), dealt 78.2, roll swept
  30 deg (base 273), W. Large-error approach (adv_10, c0, ATA 7.1 at 5 kft): the pull still fires as in base,
  dealt 61.6 = base; residual drift 3.0 -> 4.7 deg inside the window remains there (not solved).
- Screen 2 (chain224, PID 6116, after chain223): hh35, hh35g, s40, hh2, hh5, s5560 on the same 72 keys ->
  lab/results/c52_x.jsonl, marker r4c52y.done.
- Confirmation keys drawn NOW (before any confirmation row): lab/_chk/c52_v_cells.txt = 240 vbroad5 keys not in
  c52_x_cells, random 53, 60 per cell, 127 opponents, 85 mx (sha1 2833b1c7c3b4). Rule as registered 08:55.

### 11-16 10:16 cycle 52: screen 2 (holds) -> paired table -> latched skip (sk); screen 3 launched
- USER 10:10: broader brief again (aim accuracy / stability, maneuvering, decisions, HP, speed of victory; diverse
  validation, no overfitting, strongest tested version). Same priorities; cycle 52 continues.
- sh48 complete: W 59 -> 51 (+6 / -14), dealt 55.9 -> REJECTED.
- hh35 (hold 5,000-3,000 ft while ATA <= 3.5; 72 pairs): W 59 -> 62 (+6 / -3), HP +53.7 -> +60.0, < 2 deg games 24 -> 33,
  ata_in 4.1 -> 3.3, but pass-1 dealt 61.7 -> 59.4. c3 dealt +9.7 (W 14 -> 17), mx dealt +7.2 (W 13 -> 16); c0 dealt
  -13.5, non-mx dealt -6.0. hh35g (61 pairs): W 49 -> 43 (+4 / -10) -> REJECTED as built.
- PAIRED TABLE (hh35 vs base, game by game, binned by the BASE window-entry ATA): base < 2 deg (22 games, the pull
  worked): dealt 75.3 -> 63.2 (ata_min 0.6 -> 1.9) = the hold takes over AFTER a good pull and stable tracks worse than
  regulate there (bf_29 c0: dealt 73-75 -> 33-37, W -> L twice). Base 4-7 deg: 58.8 -> 57.8; base > 7: 35.0 -> 47.4;
  single clean head-ons 35 -> 76, 48 -> 92, 38 -> 80. => the gain exists only where the nose is on BEFORE the band.
- New arms (mk_r4 --r4c52, ho_skip; older twins byte-identical, validator PASS): the stable action is LATCHED (commit)
  only if ATA <= X while still above the band (4,800-4,520 ft, head-on, closing); outer conditions cut it below 3,950
  ft. Not aligned at band entry -> never latched -> tree == base. c52_sk2 / sk35 / sk5 (X = 2 / 3.5 / 5),
  c52_sk35g (latched hold down to 600 ft = through the gun window).
  Trace check: reference game sk35 stable 4,795 -> 3,874 ft, ATA 0.5 at 4 kft, 1.1 at 3 kft, 2.2 at 1 kft, 0.95 s in
  tier, dealt 73.5, W; sk35g 1.4 s in tier, dealt 78.5, roll swept 36 deg, W. bf_29 c0 (base pull worked, ATA 3.6-3.7
  at band entry): sk35 and sk35g IDENTICAL to base (dealt 73.4) = the regression case is untouched.
- Screen 3 (chain226, PID 11028, 10:14): sk35, sk35g, sk2, s5560, s40, sk5 on the same 72 keys -> c52_x.jsonl,
  marker r4c52z.done. chain224 stopped by PID after hh35 / hh35g (hh2 / hh5 / hh*g variants dropped: superseded).

### 11-16 10:29 cycle 52 screen 3 first arm + T51 interim + cycle 53 (guarded anti-runner, stack candidates)
- sk35 (72 pairs, complete): W 59 -> 61 (+2 / -0), HP +53.7 -> +56.9, pass-1 dealt 61.7 -> 62.6, taken 25.2 = 25.2.
  Only 7 of 72 games change (the nose-on-at-band-entry case is ~10 % of lab games); in those 7: 6 better (aim at
  window entry 5.9 -> 1.9, 5.7 -> 1.5, 6.8 -> 1.4, 13.9 -> 5.1 deg; 2 L -> W, one 1.2 -> 38.1 HP win), 1 slightly
  worse (dealt 59.6 -> 52.8, still W 100 HP). mx subset HP +18.9 -> +30.3. No regression seen. Leading candidate.
- By base window-entry aim (screen 1 / 2 rows): stable INSIDE the gun window is worse when the nose is already on
  (gts, base ata_in < 1.5: dealt 75.7 -> 69.5, W 20 -> 18) -> no general "stable gun phase"; the reference-game gain
  of hh35g / sk35g (1.4 s in tier) does not generalise. gw15 / sk35g kept only as arms of the mirror panel.
- Mirror panel (chain227, PID 16012): c42_dl, sk35, gw15, sk35g, sk35gw15 on lab/_chk/c52_m_cells.txt (48 unselected
  mx keys, random 54, 12 per cell) -> lab/results/c52_m.jsonl, marker r4c52m.done. Exploration.
- T51 INTERIM (scratch t51.py; rdgh twin vs pick, 1,185 of 1,344 pairs; c2 rows of c42_dl / c51_2rdgh still running):
  W 1113 -> 1112, flips +2 / -3 (net lost 1, limit 13), per cell net lost <= 1, but HP diff -1.1 (rule: >= -1).
  Cause found: 131 of 1,008 non-c2 games change, mean -8.5 HP in those; trace (test3/mx_30, c1): at t = 6.1-7.8 s
  of the OPENING turn-around (range 12-14 kft, opening) the base runs rd_chase for 1.7 s, rdgh flies trail_high
  instead -> a different first pass. Unintended: the lever was built for the post-merge chase.
  Blind bonus on the same rows: c42_dl vs dl2dn on the 2 c2 seeds W 305 -> 311 (+27 / -21), HP +62.4 -> +77.1.
- CYCLE 53 (mk_r4 --r4c53; c51 twins regenerate byte-identical; validator PASS; verified c53_rg12 == c51_2rdgh plus
  one elapsed >= 12 s condition in the gate and in trail_high): rd_gate(after_s=12) = the anti-runner nodes are armed
  only after 12 s (opening rundown is at 4-8 s; first merge at 13-21 s in every cell) -> the opening == base.
  Stack candidates on c42_dl: c53_rg12, c53_sk35rg12, c53_sk2rg12, c53_sk5rg12.
- Runner check (chain228, PID 17508): c53_rg12 on run1 x run_s4b (the cycle 51 confirmation keys, 192) + c42_dl on
  its 48 c2 keys, non-fast -> c51_conf.jsonl, marker r4c53r.done. Read-out: same clauses as the cycle 51 runner half
  (d > 0, W not lower, HP >= 0 vs the pick). Note: these seeds were already used once (for rdgh); the change tested
  is only the opening guard, so the expectation is the rdgh result (68.2 -> 83.3 %).
- PLAN to 21:00: (1) pick the sk variant from screen 3 + mirror panel (~11:15); (2) cycle 52 confirmation of that pick
  on the 240 pre-drawn keys (rule 08:55); (3) ONE blind non-inferiority run of the final stack vs c42_dl on test3 x
  the T51 seeds (c42_dl / dl2dn rows exist): net wins lost <= 13 of 1,344, HP >= -1, no cell > 10 lost - registered
  here, before any stack row; (4) freeze checks, deliver final + fallback. Cycle 44 dropped.

### 11-16 10:42 cycle 52 pick = c52_sk35 -> confirmation running; blind stack run launched
- Screen 3 (72 keys): sk35g W 59 -> 61 (+3 / -1), 7 changed = no better than sk35 (+2 / -0) -> the through-window
  variant is dropped (extra loss, no extra gain). sk2 W +1 / -0, 5 changed (smaller footprint, same direction).
  s5560 after 9 pairs: aim 2.6 -> 3.9 deg, W 7 -> 6 -> stopped. s40 / sk5 not run (chain226 stopped by PID to free CPU).
- Mirror panel (48 unselected mx keys, sk35 vs c42_dl; chain227 stopped after this arm): W 23 -> 23, HP +3.2 -> +5.0,
  pass-1 dealt 54.4 -> 58.4, taken 44.3 = 44.3; 5 changed: window-entry aim 6.6 -> 1.0, 10.6 -> 2.0 (dealt 0 -> 62.5),
  15.4 -> 4.5 (dealt 0 -> 72.5, win 60 -> 27 s), 15.3 -> 4.8 (win 128 -> 30 s); 1 worse (dealt 21.2 -> 3.8, win
  28.9 -> 75.9 s, still W). Exploration total (120 pairs): W +2 / -0, 12 changed, 10 better / 2 worse.
- PICK for confirmation: c52_sk35 (threshold 3.5 deg ~ the nose travel of the pull; sk2 same direction).
  CONFIRMATION (rule 08:55): chain229 (PID 5508, 10:40) = c42_dl + c52_sk35 on lab/_chk/c52_v_cells.txt (240), non-fast
  -> lab/results/c52_v.jsonl, marker r4c52v.done.
- BLIND STACK RUN (rule 10:30; launched 10:42 to save wall time, verdict read only after both confirmations):
  chain230 (PID 10808) = c53_sk35rg12 on lab/_chk/t53_cells.txt (the exact 1,344 keys of the existing test3 base rows:
  c23_dl2dn for c0 / c1 / c3, c42_dl for c2), fast -> lab/results/t53.jsonl, marker r4c53t.done.
  Stack decision tree (fixed now): both confirmations pass -> c53_sk35rg12; sk35 fails -> c53_rg12; rg12 fails ->
  c52_sk35; both fail -> c42_dl stays. Rows of a reduced stack are run only if that branch is taken.

### 11-16 11:23 T51 verdict (PASS, borderline HP) + runner check of the guarded variant (PASS) + blind stack relaunch
- T51 FINAL (blind, rule 02:58; rdgh twin vs pick c42_dl; 1,344 pairs = c51_rdgh vs c23_dl2dn on c0 / c1 / c3 +
  c51_2rdgh vs c42_dl on c2): W 1252 -> 1252, flips +3 / -3, net wins lost 0 (<= 13 PASS); HP diff -0.967 (>= -1
  PASS, by 0.03); per cell net lost -1 / +1 / -1 / +1 (<= 10 PASS) -> PASS. 96 of 1,344 games change; the HP cost is
  the opening side effect found at 10:30. The unguarded twin is adoptable by rule but superseded by the guarded one.
  Blind side result on the same rows: c42_dl vs dl2dn on the 2 fresh c2 seeds (336 pairs) W 305 -> 311 (+27 / -21),
  HP +62.4 -> +77.1 = a third blind-ish data set in which c42_dl is not worse.
- Runner check c53_rg12 (guard 12 s) on run1 x run_s4b (192 pairs, vs the pick: dl2dn rows c0 / c1 / c3, c42_dl rows
  c2; chain228 done 11:21): W 68.8 -> 82.8 %, d +0.490 +-0.168, flips +32 / -5, HP +32.5 -> +37.1; return merge kcas
  450 -> 406, our ata_min 10.2 -> 4.2, net damage +1.0 -> +4.8. Clauses d > 0, W not lower, HP >= 0 -> PASS.
  c0 41.7 -> 79.2 (+19 / -1), c1 50.0 -> 75.0 (+13 / -1), c2 91.7 -> 89.6 (0 / -1), c3 91.7 -> 87.5 (0 / -2);
  mx bases 48.8 -> 75.0, non-mx 88.5 -> 91.7, own tree +3 / 0.
  Opening now almost untouched: pass 1 differs in 8 of 192 games (all c0, where the range can still be opening after
  12 s; those improved) vs 104 of 192 for the unguarded rdgh (HP there +32.5 -> +32.5).
  Caveat: these seeds were used once before (rdgh confirmation); the only new element is the guard.
- MY ERROR: chain230 (blind stack) launched 10:42 never ran - my sed removed the '#' of a comment line above param(),
  the script failed to parse, no log line, no rows. Found 11:19 (t53.jsonl missing), fixed, parse-checked, relaunched
  11:19:40 with 4 workers (PID 18732), start line + rows verified. Cost: 37 min of blind-run time. Lesson: after
  every detached launch read the chain's own start line before moving on.

### 11-16 11:33 cycle 52 CONFIRMATION PASS (c52_sk35) -> stack = c53_sk35rg12; blind run in progress
- c52_sk35 vs c42_dl on the 240 pre-drawn fresh keys (non-fast; scorer scratch c52.py ROWS c42_dl --boot):
  (a) pass-1 net damage paired mean +1.5, 95 % CI [+0.5, +3.0] (bootstrap over opponents; 237 pairs with a pass scan)
      -> lower > 0 PASS. (b) wins 203 -> 205 on all 240 (+2 / -0) PASS. (c) HP diff +56.15 -> +56.86 PASS.
  (d) per cell: c0 46 = 46, c1 51 -> 52, c2 48 = 48, c3 55 -> 56, nothing lost PASS. => PASS.
  11 of 240 games change. Window-entry aim in those: 6.7 -> 1.1, 6.3 -> 0.1, 6.6 -> 0.4, 6.3 -> 0.4, 4.5 -> 0.7,
  2.8 -> 0.4, 14.5 -> 4.8, 15.1 -> 4.6 deg; pass-1 dealt +12 to +73 in 8 of them; 2 L -> W (mx_22 c1, mx_43 c3);
  faster kills 80 -> 27 s, 74 -> 35 s, 44 -> 24 s, 172 -> 60 s; 2 slightly worse c2 games (dealt -3.8; one win
  39.7 -> 63.9 s), both still 100-HP wins. mx 56 -> 58 W, HP +21.1 -> +23.3; non-mx 144 = 144.
  All evidence (72 + 48 + 240 = 360 unselected pairs): W +4 / -0; 23 changed games, 19 better.
  CONFIRMS: the nose-on-then-pulled-off case is real in ~5-10 % of lab games and the latched skip fixes it without
  touching the rest. UNRESOLVED: the large-error approaches (most of the 4 deg mean window-entry error) and the drift
  inside the window; no supported lever today.
- Both confirmations PASS -> stack by the fixed decision tree = c53_sk35rg12. Blind run (chain230) at 99 / 1,344 at
  11:33, ETA ~13:20. Scrim copy for an independent check: my_agents/scrim_r4/r4_c53.yaml (agent R4_c53, body
  identical to c53_sk35rg12, validator PASS, sha256 fa3847d40fc593dc..., 60,791 B).
- SAFETY NET N2 (registered now, before any row; runs after the blind run, while the freeze checks go on):
  c53_sk35rg12 vs the dl2dn rows of vbroad5 (c0 / c1 / c3 keys only, where dl2dn == c42_dl) on 600 keys drawn random 55
  from the keys NOT used in c52_x / c52_v / c52_m / c51_reg (lab/_chk/n2_cells.txt, sha1 d16b565449b2; c0 190, c1 197, c3 213; 187 mx), fast, candidate only (chain231, waits for r4c53t.done). Same margins: net wins lost <= 6
  (1 %), HP diff >= -1. A FAIL here reverts the final to c42_dl even after a blind PASS.

### 11-16 13:08 cycle 53 BLIND STACK (T53): PASS by rule, HP borderline; follow-ups registered BEFORE any row
- T53 = c53_sk35rg12 vs pick (c23_dl2dn rows c0/c1/c3, c42_dl rows c2) on test3 x 8 T51 seeds, 1,344 pairs, 0 missing.
  W 1252 -> 1253, L 87 -> 86, flips +4/-3, net wins lost -1 (limit 13); HP +73.1 -> +72.2 = -0.91 (limit -1);
  worst cell c3 +1 (limit 10); c0 0, c1 0, c2 -2. d +0.002 +-0.012. Win median time 65.4 -> 65.3 s. VERDICT: PASS.
- HP cost is real: bootstrap over 168 opponents, 95 % [-1.61, -0.31]. 140 of 1,344 games changed (HP worse 55, better 25,
  median 0). Cost sits in games the pick won slow and clean: base >= 120 s: 60 changed, -1,006 HP of -1,225 total.
  50 changed games are identical to the unguarded rdgh result (-890 HP) -> the anti-runner part (far + not closing ->
  no rundown / trail high) trades HP for time vs standard opponents, as in T51 (-0.967). Scorer: scratchpad t53.py, t53b.py.
- Decision (tree unchanged): final = c53_sk35rg12 once N2 passes; N2 FAIL -> see (c).
- REGISTERED now (N2 at 43 rows, unscored; no attribution row exists):
  (a) STACK on the runner pool run1 x run_s4b (192 keys, base rows in c51_conf.jsonl), non-fast. Expect ~ c53_rg12
      (82.8 %). Flag to the user if stack wins < c53_rg12 wins - 6 (gain not kept by the stack).
  (b) ATTRIBUTION (diagnostic): c52_sk35 and c53_rg12 alone on the 140 changed T53 keys (lab/_chk/t53_attr_cells.txt;
      on the other 1,204 keys stack == pick to 0.05 s / 0.05 HP, so each part alone == pick there). On N2 PASS this does
      NOT change the final; it goes to the user as the HP trade-off of the anti-runner part.
  (c) AMENDMENT to the N2 rule, N2 FAIL only: a single part (c52_sk35 or c53_rg12) may replace c42_dl as the final if on
      T53 + N2 (changed-key reruns of both) it has net wins lost <= 0 AND HP diff >= 0 vs the pick; otherwise c42_dl.
  chain232 (waits for r4c53n.done; 4 workers; marker r4c53a.done).

### 11-16 13:17 cycle 54: "been hit" guard on the anti-runner part (V = c54_sk35rgh) - registered BEFORE any N2 score / V row
- T53 extras: end conditions stack == pick (hard_deck 14 = 14, timeout 25 -> 26): no new deck risk.
- MECHANISM of the T53 HP cost (trace mx_32 c0 blue 2238283964): pick runs a damaged foe down from behind for 50 s
  (rd_chase 109-162 s) and kills it at 189 s with 100 HP; stack swaps to trail_high at 124 s, range opens 9 -> 14 kft, the
  foe turns back, two head-on passes: W at 177 s with 6 HP. Split of the 140 changed T53 games by "pick ends undamaged":
  undamaged 87 games HP sum -1,324.6, flips +0 / -2; damaged 53 games HP sum +99.8, flips +4 / -1. Runner pool
  (c53_rg12 vs base, 192): every gain (+33 / -5) is in games where we were hit in pass 1; in the 36 games the base ends
  undamaged: 0 flips, HP +100 -> +96.9. Undamaged = we cannot be behind -> the rundown is safe, the trail is pure cost.
- V = c54_sk35rgh = stack with low_health(hp=100) added to the gate's "far" list (rd_chase inhibit + trail_high), i.e.
  armed only once my HP < 100. 100 = "undamaged", not a tuned number. mk_r4 --r4c53 (rd_gate hit=True); c53 twins
  byte-identical after the edit; doctrine == stack; only the 4 cell branches differ; engine loads it; on the traced game
  V == pick (W 100 HP 189.2 s). V's gate is a strict subset of S's -> where S == pick, V == pick (spot-check below).
- CONTAMINATION: the guard was designed from T53 + run_s4b rows -> neither is blind for V. Clean sets for V: N2
  (unscored, at 165 rows) and FRESH runner seeds lab/_chk/run_s4c.txt (random 20261126: 2038737068 c0, 1910666153 c1,
  2715547426 c2, 2882722291 c3).
- chain233 (replaces chain232), all fast, after r4c53n.done: 1 V on the 140 changed T53 keys; 2 V on 60 random T53 keys
  with S == pick (lab/_chk/t53_same60_cells.txt; expect 60 / 60 identical to pick); 3 V on the N2 keys where S differs;
  4 V + S on run1 x run_s4b; 5 P + V + S on run1 x run_s4c (fresh); 6-7 attribution c52_sk35 / c53_rg12 alone on the
  T53 / N2 changed keys. Rows: t53_attr.jsonl, n2_attr.jsonl, c54_run.jsonl. Log r4c54.log, marker r4c54.done.
- RULE (S = c53_sk35rg12, P = pick c42_dl):
  (B) V standard: V vs P on T53 (net wins lost <= 13, HP >= -1, no cell > 10) and on N2 (net wins lost <= 6, HP >= -1) -
      the margins already registered for S. Spot-check must be 60 / 60 (else rerun V on all of T53 / N2).
  (C) V runner: on run_s4b AND on fresh run_s4c: V wins >= S wins - 6 (of 192); on fresh run_s4c V wins - P wins >=
      half of (S wins - P wins) (the gain is kept).
  (SELECT) V is the final if (B) and (C) hold AND on T53 + N2 (1,944 pairs) V's HP diff >= S's HP diff + 0.5 with V's
      net wins >= S's net wins - 6. Else: S if S passed N2. Else amendment (c) of 13:10 (single part or c42_dl).
  S's own N2 verdict is scored first, as registered at 11:36.
- 13:19 notes: (1) scorer dry run (scratch c54.py) showed S's N2 interim at 179 of 600 rows (W 171 -> 172, HP +0.12) -
  AFTER the cycle 54 registration above; no decision taken from it. (2) Guard check, runner game run_29 c1 red 40848517
  (base L, rg12 W): V == S tick-for-tick outcome (trail_high 25.8-54.0 s after the pass-1 hit, W 67.7 s) -> low_health
  hp=100 fires once hit; on the standard game mx_32 V == pick. (3) chain233 PID 18912 start line verified 13:17:17.

### 11-16 13:39 SAFETY NET N2: PASS -> final file = c53_sk35rg12 (stack); V (cycle 54) still under test
- N2 = c53_sk35rg12 vs vbroad5 c23_dl2dn rows, 600 non-c2 keys (lab/_chk/n2_cells.txt), 0 errors, one cand hash.
  W 513 -> 515 (flips +5 / -3, net wins lost -2; limit 6), L 74 = 74, HP +59.7 -> +59.9 = +0.14 (limit -1;
  boot95 over 163 opponents [-0.73, +1.01]). Cells: c0 0, c1 0, c3 -2. Pools: mx8 -3 (HP +1.9), mut7_v +2 (HP -2.4),
  rf7_v 0 (HP -1.05), bf7_v -1, adv7_v 0. Win median time 60.2 -> 53.1 s. 66 of 600 changed (HP worse 24, better 20).
  VERDICT: PASS. T53 + N2 = 1,944 pairs: net wins +3, HP -0.59.
- By the fixed tree the final is the stack: r4final.py finalize c53_sk35rg12 (13:40). my_agents/SUBMIT_r4_final.yaml:
  agent R4_c53_sk35rg12, 58,211 B, sha256 3d3ef78fe6b72ce5..., validator PASS, body == sweep lines 3+, doctrine ==
  c42_dl == dl2dn, only selector branches 0-3 (the b2b cells) differ. Backups lab/_chk/SUBMIT_r4_final.before_c53.yaml,
  r4final_state.before_c53.json. Fallback SUBMIT_r4_dl2dn.yaml unchanged (641f129c73fbd128...).
- Running: lab battery on the final file (b340d_final_c53, expect == dl2dn 40-0-0), chain233 steps 1-7 (V).

### 11-16 13:46 freeze checks on SUBMIT_r4_final.yaml = c53_sk35rg12: all PASS
- Lab battery (battery.py, lab/battery_v340d.txt, 40 games headon / neutral / perch): 40-0-0, 120 / 120, 39 kills,
  HP +85.3; all 40 games identical to b340d_c23_dl2dn.json. lab/results/b340d_final_c53.json.
- back_to_back smoke (3 sdk_ex opponents x 4 scrim seeds, fast; scratch smoke_c53.jsonl): final == sweep twin 12 / 12,
  12 W; == SUBMIT_r4_dl2dn in the 9 non-c2 games, different only in the 3 c2 games.
- Validator PASS, state final = c53_sk35rg12, sha256 3d3ef78fe6b72ce5... (final), 641f129c73fbd128... (fallback).
- Final + fallback sent to the user. V (c54_sk35rgh) may still replace the final per the cycle 54 rule.

### 11-16 13:59 cycle 54 clause (B) V standard: PASS (runner clause (C) pending, chain233 steps 4-5)
- T53 (not blind for V): V vs P W 1252 -> 1253 (flips +4 / -3, same flips as S), net wins lost -1, worst cell +1 (c3),
  HP -0.12 (S -0.91); changed 88 (S 140). Spot-check V == P on 60 / 60 keys where S == P.
- N2 (clean for V): W 513 -> 515 (same as S), HP +0.50 (S +0.14); changed 44 (S 66). 0 errors.
- T53 + N2 (1,944): V net wins +3, HP +0.07; S net wins +3, HP -0.59 -> V - S = +0.66 HP per game at equal wins:
  SELECT's standard condition (>= +0.5, wins >= S - 6) holds. Open: (C) runner gain kept on run_s4b and fresh run_s4c.

### 11-16 14:48 cycle 54 clause (C) runner: PASS -> SELECT = V (c54_sk35rgh) is the final
- run_s4b (reused, 192): P 132 (68.8 %), S 167 (87.0 %, flips +39 / -4, HP +6.0), V 162 (84.4 %, +34 / -4, HP +4.5).
  V >= S - 6: 162 >= 161 OK. (S's sk35 part adds to c53_rg12's 159 here.)
- run_s4c (FRESH, 192; P = c42_dl rows from the same run): P 134 (69.8 %), S 145 (75.5 %, +33 / -22, HP -0.96),
  V 153 (79.7 %, +28 / -9, HP +0.80). V >= S - 6 OK (V is 8 above S); V - P = +19 >= half of S - P (5.5) OK.
  Cells V vs P: c0 25 -> 35, c1 24 -> 30, c2 42 -> 40 (flips +0 / -2), c3 43 -> 48.
  Reading: on fresh seeds the un-guarded stack's runner gain shrinks to +11 with 22 wins lost (sign test p ~0.18, not
  confirmed); the guarded V keeps +19 with 9 lost (p ~0.003). The reused pool overstated the gain (+35 / +30).
- (B) PASS (13:59), (C) PASS, SELECT standard condition: V HP +0.07 >= S -0.59 + 0.5, wins equal -> FINAL = V.
- 0 errors in c54_run.jsonl (960 rows). Next: backup, r4final.py finalize c54_sk35rgh, validator, battery, smoke.
- 14:48 FINAL FILE = c54_sk35rgh written (sha256 88f89d32ee95aebd..., 58,648 B, agent R4_c54_sk35rgh, validator PASS, body ==
  sweep, doctrine == dl2dn, only branches 0-3 differ; backup of the stack lab/_chk/SUBMIT_r4_final.before_c54.yaml).
  PENDING: battery b340d_final_c54 + smoke (scratch smoke_c54.jsonl) started 14:50 in a background shell; session usage
  limit reached before they landed -> verify (battery == dl2dn 40 / 40, smoke == sweep 12 / 12) or rerun.

### 11-16 15:11 freeze checks on SUBMIT_r4_final.yaml = c54_sk35rgh: all PASS
- Lab battery (40 games headon / neutral / perch): 40-0-0, 120 / 120, 39 kills, HP +85.35; all 40 games identical to
  b340d_c23_dl2dn.json. lab/results/b340d_final_c54.json.
- back_to_back smoke (3 sdk_ex x 4 scrim seeds, fast; scratch smoke_c54.jsonl): final == sweep twin 12 / 12, 12 W;
  == stack 12 / 12; == dl2dn in the 9 non-c2 games.
- Validator PASS, state final = c54_sk35rgh, sha256 88f89d32ee95aebd... (final), 641f129c73fbd128... (fallback).
  Tested rows carry sweep hash ce1734248962b1f9 (650 rows), body of the final == that sweep file.

### 11-16 15:15 attribution (diagnostic) + EXTENDED CLEAN CHECK E of the final, registered before any E row
- Attribution on the changed keys (others == pick): T53 1,344: c52_sk35 alone flips +4 / -3, HP -0.11 (87 changed);
  c53_rg12 alone flips +1 / -0, HP -0.78 (60 changed); V == sk35 alone to 1 game (88 changed, HP -0.12) -> the guarded
  anti-runner part is silent vs these opponents. N2 600: c52_sk35 alone W 513 -> 517 (+5 / -1), HP +0.67; V 515
  (+5 / -3), HP +0.50. T53 + N2: sk35 alone wins +5, HP +0.13; V wins +3, HP +0.07; S +3, -0.59.
  Reading: on standard opponents the guarded part costs ~2 wins of 1,944 and nothing in HP; it buys +19 (fresh) /
  +30 (reused) of 192 vs runners. Final stays V (rule; no selection from attribution).
- Scrim copy of the final: my_agents/scrim_r4/r4_c54.yaml (agent R4_c54, body == final, validator PASS).
- CHECK E (V has no clean c2 standard rows: N2 is non-c2, T53 motivated the guard): V on lab/_chk/e54_cells.txt =
  400 random (58) vbroad5 non-c2 keys outside the cycle 51-54 key sets (n2 / c52_x / c52_v / c52_m / c51_reg; base
  c23_dl2dn rows in vbroad5.jsonl) + 400 random (57) vbroad7 c2 keys (base c42_dl rows; vbroad7 = c42's blind pool,
  untouched by cycles 51-54). Fast, chain234 after chain233 -> lab/results/e54.jsonl, marker r4e54.done.
  RULE (pooled 800): net wins lost <= 8 (1 %) AND HP diff >= -1 -> final stays V. FAIL -> final reverts to the pick
  c42_dl (file lab/_chk/SUBMIT_r4_final.before_c53.yaml), user informed. Per-half numbers and hard_deck counts
  (c2 deck risk) are reported, not gated.

### 11-16 15:35 REAL SCRIM 5 (15:25, vs WhoAmI): 3-1 + cycle 55 (aim above when merging from below) - registered before any row
- Files D:\20261116_152515_*.acmi (agent version flown unknown: stack or V; no ho_skip / trail_high node fired).
  c3 blue W 100-0 (84.4 s); c1 blue W 32.4-0 (57.9 s; pass 1 taken 67.6 dealt 61.6); c2 red W by foe hard_deck 25.4 s
  (no shot; our min alt 3,349 ft); c0 red L 0-9.4 (34.0 s; pass 1 taken 69.6 dealt 60.0, pass 2 even).
- MECHANISM (tick traces c0 + c1 pass 1; both from BELOW, climbing 17-32 deg): approach ATA 7-10 deg with G target only
  2-3 (6,200-4,500 ft); initial pull brings it to 2.9-3.7 deg at ~3,700 ft; then G target 1.0-1.5 through the window
  while ATA grows 3.5 -> 5-7 deg, all of it vertical (nose 3-5 deg below a line of sight rising ~2 deg/s). Law (docs
  REFERENCE action table + traces): G = max(g_min 1, ~6 g x angle to the AIM POINT / g_full_ata 20 deg) -> within ~3.3
  deg of the aim point only 1 g is flown; a climber needs 0.85-1.5 g just to keep up. WhoAmI (diving) held 0.6-2.5 deg.
- LAB CHECK (306 head-on first passes of c52_sk35, c52_x + c52_v rows): we are below by > 300 ft in 166 (54 %); < 2 deg
  tier reached in 22 % (below > 1,000 ft) / 37 % (300-1,000) vs 56 % co-altitude and 43-50 % above; ata_min 3.8 / 3.4 vs
  3.1 / 1.8-2.9. General asymmetry, not one opponent.
- LEVER ho_up (mk_r4 --r4c55): head-on (HCA >= 150, closing 600) with the foe >= 300 ft above: aim h ft above the foe
  (docs: G follows the angle to the aim point, so the offset turns the lag into commanded error). Arms on c52_sk35:
  c55_u100 (approach 6,500-3,000 ft + gun window, h 100), c55_u200 (h 200), c55_ua200 (approach only, h 200);
  *_rgh = the same on the final c54_sk35rgh. Verified: each arm minus the new nodes == its base, doctrine equal,
  validator PASS, older twins untouched. Check E paused at 213 / 800 rows (chain234 killed; resumes in chain235).
- RULES: (S) screen = 3 arms on lab/_chk/c52_x_cells.txt (72 keys, non-fast, base rows c52_sk35 in c52_x.jsonl): pick
  the arm with the best pass-1 net damage diff, provided wins >= base - 1 and on the "below > 300 ft" subset net damage
  diff > 0 and more passes reach < 2 deg. No arm qualifies -> cycle ends, final stays V.
  (V) confirmation = the pick on lab/_chk/c52_v_cells.txt (240 keys, base rows in c52_v.jsonl), cycle 52's rule: pass-1
  net damage diff with bootstrap 95 % CI over opponents > 0, wins not lower, HP diff not lower, no cell losing > 3.
  (T) blind NI = c55_<pick>rgh vs V rows on the 800 check-E keys: net wins lost <= 8, HP >= -1, no cell > 6 lost.
  Adopt only if E passes for V, (V) and (T) pass and the freeze checks are done by 20:30; otherwise the final stays V.

### 11-16 15:52 cycle 55 SCREEN (72 keys vs c52_sk35) + re-screen of an "undamaged only" arm
- u100 (approach + window 100 ft): W 61 -> 58 (+1 / -4), pass-1 net +0.1 -> out (wins). u200 (approach + window 200 ft):
  W 60 (+3 / -4), net +0.1; below subset net +0.2, < 2 deg 8 -> 10. ua200 (approach only 200 ft): W 60 (+2 / -3), HP -0.7,
  net +1.1; below > 300 ft (38): net +2.0, ata_min 3.8 -> 3.0, < 2 deg 8 -> 12; below > 1,000 ft (32): net +3.6, 5 -> 10.
  By rule (S) the pick would be ua200. The window offset costs dealt damage (u200 < ua200): approach alignment is the
  working part.
- BUT: in the 34 games whose pass 1 is untouched (co-altitude / above) the 200 ft arms lose 2 wins of 34 -> the lever
  also fires in LATER head-on passes. Still exploration (same 72 keys, before any confirmation row): arms c55_ua200u /
  c55_ua300u = approach only, armed only while we are undamaged (NOT low_health 100 = the first exchange).
  chain236: re-screen (144 non-fast games), then resumes check E (215 / 800). Pick for the confirmation = best pass-1
  net damage among ua200 / ua200u / ua300u with wins >= base - 1; ties -> more wins. Rules (V) / (T) unchanged.

### 11-16 16:04 cycle 55 re-screen -> PICK c55_ua300u, confirmation launched (chain237)
- Same 72 keys vs c52_sk35: ua200u W 61 -> 61 (+2 / -2), pass-1 net +1.1; ua300u W 61 -> 63 (+3 / -1), HP +0.7, net +1.1;
  below > 300 ft (38): net +2.1, ata_min 3.8 -> 2.9, < 2 deg 8 -> 12; below > 1,000 ft (32): net +4.5, 5 -> 11.
  Co-altitude games identical to base (22 / 22). (ua200 un-guarded: W 60.) Pick by rule: tie on net (+1.1) -> more
  wins -> c55_ua300u = approach-only (6,500-3,000 ft) aim 300 ft above the foe, head-on, foe >= 300 ft above, undamaged.
- Confirmation (rule V, registered 15:36): c55_ua300u on lab/_chk/c52_v_cells.txt (240 keys, non-fast) ->
  lab/results/c52_v.jsonl, marker r4c55v.done; then check E resumes (230 / 800). Score: scratch c55.py ROWS --boot.

### 11-16 16:24 cycle 55 CONFIRMATION: PASS (c55_ua300u vs c52_sk35, 240 fresh keys, 0 errors)
- Pass-1 net damage +3.2, bootstrap 95 % over opponents [+1.6, +4.8] (rule: > 0) PASS. Wins 202 -> 203 of the 237 games
  with a pass (+4 / -3) PASS. HP +56.3 -> +59.4 PASS. Cells: c0 +1, c1 0, c2 0, c3 0 (none loses > 3) PASS.
- Aim: < 2 deg tier reached 90 -> 112 passes; below > 300 ft (130): ata_in 4.1 -> 3.0, ata_min 3.7 -> 2.7, tier 33 -> 55,
  net +5.4; below > 1,000 ft (106): net +6.5, tier 25 -> 48. Co-altitude 80: 4 changed; above 27: identical.
  Cells: c1 ata_min 2.4 -> 1.5, c3 3.6 -> 2.5, c0 3.2 -> 2.8, c2 unchanged (we are rarely below there).
- Next (rule T): blind NI c55_ua300urgh vs V rows on the 800 check-E keys, chain238 after check E (resumed 16:24 at 239).

### 11-16 17:02 CHECK E of the final V = c54_sk35rgh: PASS (800 fresh standard keys, 0 errors, one cand hash)
- Pooled: W 661 -> 667 (flips +10 / -4, net wins lost -6; limit 8), L 121 -> 116, HP +56.45 -> +56.83 = +0.38 (limit -1;
  boot95 over 299 opponents [-0.10, +0.94]); 42 of 800 changed; hard_deck 20 -> 19; win median 60.5 -> 59.7 s.
- non-c2 (400 vbroad5): W 332 -> 335, HP +0.53 (c0 -2 wins, c1 +3, c3 +2). c2 (400 vbroad7): W 329 -> 332 (+4 / -1),
  HP +0.23, hard_deck 15 = 15. Pools: mx10 +4, mx8 +3, mut7_v +1, bf7_v -1, bf9_v -1, adv / rf / mut9 identical.
- V standard evidence now: T53 1,344 (+1, HP -0.12), N2 600 (+2, +0.50), E 800 (+6, +0.38) = 2,744 pairs, wins +9 net.
- Blind NI of cycle 55 (c55_ua300urgh vs these V rows, rule T) started 17:01:54 (chain238), ETA ~18:10.

### 11-16 17:51 cycle 55 BLIND NI (rule T): PASS by rule, outcome neutral -> FINAL = c55_ua300urgh (rule: E + V + T pass)
- c55_ua300urgh vs V rows, 800 check-E keys, 0 errors: W 667 -> 662 (flips +17 / -22, net wins lost +5; limit 8),
  HP +56.83 -> +56.72 = -0.11 (limit -1; boot95 [-1.34, +1.02]); cells c0 0, c1 -1, c2 +2, c3 +4 (limit 6);
  382 of 800 games change; hard_deck 19 = 19 (c3 2 -> 4); win median 60.1 -> 53.6 s.
- c3 (118): flips +1 / -5, HP -2.77. The 5 lost games end at 29-300 s (4 vs mut7_v, 1 vs mx_45). Trace mx_45 c3 blue
  2165693851: the lever does its job in pass 1 (foe 98 -> 18.7 HP instead of 38.1, we stay at 100), the loss is a deck
  crash at 64 s in the low turning fight that follows = the known c3 deck weakness reached through a different
  trajectory, not the lever's own action. Confirmation c3 was 56 = 56, HP +1.7.
- Honest reading: first-pass aim gain is proven (confirmation CI), lab wins are neutral (confirmation +1 of 240, blind -5
  of 800, not significant either way), lab HP +3.05 / -0.11. Lab opponents aim poorly, so the tier gain rarely decides
  their games; the lever targets the real-scrim loss class (first-pass trades lost by 0.2-11 HP). Adopted by the
  registered rule; the previous final V stays available (lab/_chk/SUBMIT_r4_final.before_c55.yaml) and the user is told
  that a scrim is the deciding check.

### 11-16 17:55 freeze checks on SUBMIT_r4_final.yaml = c55_ua300urgh: all PASS
- Lab battery: 40-0-0, 120 / 120, 39 kills, HP +85.35; all 40 games identical to b340d_c23_dl2dn.json
  (lab/results/b340d_final_c55.json). Smoke (3 sdk_ex x 4 scrim seeds): final == sweep twin 12 / 12, 12 W; 4 / 12
  identical to V; c3 red HP 73.8 -> 58.8 (energy_fighter) and 79.7 -> 76.2 (starter), c1 red energy_fighter win 118 -> 55 s.
- Validator PASS, state final = c55_ua300urgh, sha256 4395b29d0df36490... (final), 88f89d32ee95aebd... (previous final V,
  lab/_chk/SUBMIT_r4_final.before_c55.yaml), 641f129c73fbd128... (fallback). Scrim copy my_agents/scrim_r4/r4_c55.yaml.
- DEVELOPMENT FROZEN here unless the user's scrim says otherwise (revert target = V).
- 18:13 USER DECISION: "Keep c55 final" -> submission = c55_ua300urgh (sha256 4395b29d0df36490...), fallback dl2dn. Development frozen.

### 11-16 18:20 REAL SCRIMS 6 + 7 (files D:\20261116_165701_* vs The_Chase, D:\20261116_181200_* vs Wild_Turkey)
- 16:57 vs The_Chase: 2-2 (08:31 with c42_dl: 1-3). Agent = stack or V (ho_skip fired 16 ticks; no ho_up).
  c2 blue W 32.8-0 (pass 1 ATA 1.7 vs 5.5), c0 blue W 9.6-0 (1.8 vs 2.8; this cell was L by 0.2 at 08:31),
  c3 red L 0-5.3 (3.3 vs 3.2; from below by 920 ft), c1 red L 0-11.0 (2.3 vs 1.2; co-altitude).
- 18:12 vs Wild_Turkey: 2-2. Agent NOT c55 (no ho_up although c3 / c1 met its conditions) and no ho_skip tick.
  c3 blue W 22.8-0 (from below by 2,876 ft: ATA 6.1 vs 4.6), c0 red W 36.6-0 (2.0 vs 8.7),
  c1 blue L 0-38.8 (from below by 1,785 ft: 5.9 vs 1.9; pass 2 foe only), c2 red L 0-20.2 (2.0 vs 2.5, pass 2 foe shot).
- Every loss = first-pass head-on trade (both jets lose 60-83 HP) + pass 2. 3 of the 4 from-below first passes are in
  the ho_up window; c55 itself has not flown a real scrim yet. No change to the final (user decision 17:5x: keep c55).

### 11-16 18:34 extra validation of the final c55_ua300urgh vs V (user 18:33: "keep going") - registered before any row
- No new lever before the 21:00 freeze (a screen + confirmation + blind chain needs ~3 h). CPU goes to power on the
  open question "is c55 neutral or slightly negative in wins vs V":
  (1) c55_ua300urgh on the 600 N2 keys (lab/_chk/n2_cells.txt, fast) -> lab/results/n2_c55.jsonl; V rows = n2_attr
      c54 rows on the 66 changed keys, vbroad5 c23_dl2dn rows elsewhere (V == pick there by construction).
  (2) c55_ua300urgh on the runner pool, FRESH seeds run_s4c (192; V rows in c54_run.jsonl) -> lab/results/c54_run.jsonl.
- FLAGS (the final is the user's decision; a flag = I recommend the revert to V and the user decides): pooled E + N2
  (1,400 pairs) net wins lost > 14 or HP diff < -1 or c3 net wins lost > 8; runner: c55 wins < V wins - 6.
  chain239, log lab/results/r4c55.log, marker r4c55x.done.

### 11-16 18:50 REAL SCRIM 8 (18:42 vs Wild_Turkey) = first real games of c55 (ho_up fired 256 ticks): 2-2, NOT better
- Same seeds / geometry as 18:12 (previous agent, V-like: no ho_up; its c2 game is tick-identical to today's):
  c1: L 0-38.8 -> W 27.9-0 (from below 1,770 ft; window ATA 5.9 -> 2.8, dealt 61.2 -> 66.9) BETTER.
  c0: W 36.6-0 -> W 18.2-0 (from below 2,840 ft; window ATA 2.0 -> 3.8, dealt 90.4 -> 69.7) WORSE.
  c3: W 22.8-0 -> L 0-47.2 (from below 2,870 ft; entry ATA 3.1 -> 5.5, WEZ time 1.65 -> 1.26 s, dealt 69.1 -> 52.8) WORSE.
  c2: identical L 0-20.2. Sum of HP differentials +0.4 -> -21.3; wins 2 = 2.
- MECHANISM of the two worse games (traces): steep climbs (pitch 50-60 deg). Without the lever the 7 g initial pull
  lands ON the foe (ATA 0.2 at 3,700-4,000 ft); with the lever the approach is better early (c3 5.9 / 4.8 / 3.9 vs 6.8 /
  6.1 / 5.5 deg) but the pull then lands on the offset aim point = 2-3 deg ABOVE the foe (c3 5.5, c0 2.3-3.1 deg at
  3,500 ft), and with the 1 g floor the nose cannot come back down. The lever helps only where the pull under-delivers
  (c1: 3.7 -> 7.6 deg drift without it). The lab mean improved because most lab from-below passes are of the c1 kind.
- VERDICT: aim gain is geometry-dependent, real evidence 1 better / 2 worse, lab wins neutral -> not a reliable
  improvement. Recommendation to the user: revert the final to V = c54_sk35rgh (their 17:5x decision was "keep c55",
  made before this scrim). No new variant: a pull-aware version needs ~1.5 h of gates (past the 20:30 cut-off) and
  would be tuned on two games of one opponent.
- 18:53 USER DECISION: "Revert to c54" -> SUBMIT_r4_final.yaml = c54_sk35rgh again (sha256 88f89d32ee95aebd..., byte-identical to the file that passed validator / battery b340d_final_c54 / smoke); c55 file kept as lab/_chk/SUBMIT_r4_final.c55.yaml. Fallback dl2dn unchanged. Development frozen.

### 11-16 19:20 CYCLE 56 (user 19:1x: "I still want one attempt tonight, the post-pull offset") - registered before any row
- Lever: ho_up with hi=3950 = the aim-above offset armed only AFTER the 7 g initial pull (3,950-3,000 ft), head-on,
  foe >= 300 ft above, undamaged. Rationale (scrim 8): the pull then lands on the foe, not on the offset point; where it
  already lands (steep climbs, ATA ~0.2) the offset angle stays inside the 1 g floor zone and changes nothing; where the
  nose lags after the pull (c1 kind, 3.7 deg) the offset turns the lag into pull. Arms c55_p300 / c55_p500 (on
  c52_sk35), *_rgh on the final. Verified: minus the node == base, validator PASS. chain239 (c55 N2 info run) stopped.
- GATES: (S) screen, 72 c52_x keys vs c52_sk35: pick = best pass-1 net damage diff with wins >= base - 1 and net > 0
  on the below > 300 ft subset; none -> stop. (V) confirmation, 240 c52_v keys: pass-1 net damage boot 95 % CI > 0,
  wins not lower, HP not lower, no cell losing > 3, AND (scrim-8 lesson) below > 2,000 ft subset net diff >= -1.
  (T) blind NI, c55_<pick>rgh vs V on lab/_chk/t56_cells.txt (400 random (59) N2 keys; V rows = n2_attr c54 rows on
  the changed keys, vbroad5 dl2dn rows elsewhere): net wins lost <= 5, HP >= -1, no cell losing > 5.
  All three + freeze checks by 20:45 -> offered to the user as the final (their decision; no real scrim possible in
  time). Otherwise the final stays c54_sk35rgh.
- 20:12: session usage limit hit at 19:20 before the screen was launched; resumed 20:11. The 20:45 cut-off cannot be met
  (screen 11 + confirmation 27 + blind 32 + checks 10 min -> ~21:35). Screen launched anyway (chain240; changes
  nothing by itself). The final stays c54_sk35rgh unless the user extends the cut-off AND all gates pass.

### 11-16 20:30 cycle 56 SCREEN (72 keys vs c52_sk35): weak
- c55_p300: W 61 -> 60 (+1 / -2), pass-1 net -0.0; below subset net -0.0 -> fails (S).
- c55_p500: W 61 -> 62 (+1 / -0), HP +0.6, pass-1 net +0.1; below > 300 ft net +0.2, ata_min 3.8 -> 3.1, < 2 deg 8 -> 11;
  below > 1,000 ft net +2.5. Qualifies by the letter of (S), but the damage effect is ~1/10 of c55_ua300u's (+1.1 on
  the same keys): one second of offset after the pull moves the nose (ata_min) without moving the damage tier time.
- Confirmation of c55_p500 launched (chain241 -> c52_v.jsonl, marker r4c56v.done) as information while the user
  decides on the cut-off; the 20:45 cut-off is missed, so by the registered rule the final stays c54_sk35rgh.

### 11-16 20:58 cycle 56 CONFIRMATION (information): FAIL on the wins clause -> attempt closed, FINAL = c54_sk35rgh, FROZEN
- c55_p500 vs c52_sk35, 240 keys: pass-1 net damage +1.4, boot 95 % CI [+0.3, +2.5] (PASS); HP +56.86 -> +58.84 (PASS);
  cells c0 -1, c1 -1, c2 0, c3 +1 (PASS); below > 2,000 ft subset (22) net -0.7 (>= -1, PASS);
  WINS 205 -> 204 (+4 / -5): "wins not lower" FAILS. < 2 deg tier 90 -> 104 (c55_ua300u: 112), from-below ata_min 3.7 -> 2.9.
- Reading: about half of c55's aim effect, same neutral wins. Cut-off (20:45) missed and gate (V) failed -> no blind run.
- 21:00 FREEZE. Submission = my_agents/SUBMIT_r4_final.yaml = c54_sk35rgh (sha256 88f89d32ee95aebd...), fallback
  SUBMIT_r4_dl2dn.yaml (641f129c73fbd128...). Open for the 11-18 league round: pull-aware vertical lead (offset whose
  angle is bounded, not a fixed height), co-altitude 1 deg vs 2-3 deg trades, second pass at low HP.
- 21:10 USER UPLOADED D:\BlackMamba.yaml = byte-identical to SUBMIT_r4_final.yaml (c54_sk35rgh, sha256 88f89d32ee95aebd..., 58,648 B, validator PASS, no ho_up). Server battery result pending from the user.
