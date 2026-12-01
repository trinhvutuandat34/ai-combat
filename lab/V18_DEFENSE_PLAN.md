# V18 defense-first plan: evidence, experiments, acceptance criteria (draft 2026-10-01)

Scope: raise ApexV17's win rate against other teams' agents, defense first (perch starts), head-on/neutral second,
without giving up offense (620-0-0) or neutral_duel (871-1-8). Training-centre results may relax (battery >= 111).
Everything below is lab evidence (deterministic engine v3.5.0, env fingerprint 242b52cc93926cba) unless marked REAL.
"Observation" = measured; "hypothesis" = causal claim not yet tested by an intervention.

## 0. Summary

1. **The baseline holds, but the uncertainty is wider than reported.** V17 defense = 361-0-248-11X (58.2%). Wilson
   (iid) CI [54.3, 62.0]%; a two-way (opponent x seed) cluster bootstrap gives [41.6, 74.7]%. The 58% mostly reflects
   how many hard attackers the ladder contains. V17 vs V16 on identical games: +39 / -21. McNemar exact p = 0.027
   (assumes independent games); the two-way bootstrap dWin is [-1.5, +8.5] pp, so the gain is **not established**. The
   HP gain is: +5.1 HP/game, opponent-cluster CI [+1.2, +10.1].
2. **Defense is bimodal by attacker type, and one attacker parameter controls it** (controlled experiment E3). The
   parameter is the attacker's `g_full_ata_deg` in its tail-chase node. At <= 30 deg V17 wins 0/20; at 35, 5/20; at 40,
   14-15/20; at 50 (doctrine default; the SDK examples use 70-75), 20/20. `g_burst` 1.0 vs 0.8 barely matters.
3. **The engine-ceiling hypothesis is rejected in its strong form** (experiment E1, oracle search). On 1 of 3 dev
   seeds vs a4_press_a, where V17 dies at 12.4 s, an open-loop schedule (then V17) **wins the full game** (6/6 top
   schedules, 4 of them at 100 HP). It does this with a diving extension, a "drag race": we lose 11 kft, reach
   535 KCAS, and the attacker's +100 kt advantage disappears. On the other 2 seeds the search more than doubled
   survival time but found no win in 672 evaluations, so there the question is open.
5. **The dive works through the opponent's deck guard, and running hurts against soft attackers.** A YAML version
   (dxE) lifts dev wins vs hard attackers from 4 to 36 of 240. A controlled test (E6) shows it wins only when the
   pursuer's own deck guard (floor > our 3,500 ft) makes it pull out first. Applied to every pursuer, it loses many
   soft-attacker games V17 wins (+5/-53 of 202). Gating it on the pursuer's nose tightness (foe ATA < 20/15/10 deg)
   does not fix that: on the same 10 seeds and all 31 attackers, every variant is net negative (-5 to -23 wins).
   **The dive-extension family is rejected.**
6. **No change is ready to ship.** V17 stays the release candidate. The next lever to test is a *damage-gated*
   post-pass reversal (rank 2, E5): it only fires after we are hit, so soft-class games (rarely hit early) stay
   untouched by construction.
4. **Most hard-attacker losses survive the first pass.** In 168 of 232 (72%), V17 survives the first damaging pass
   (median -77 HP) and is killed on the attacker's second attack while still at ATA 90-130 deg. We deal 0 damage
   against 10 of 12 hard attackers.

## 1. Baseline validation (done)

| Check | Result |
|---|---|
| Source | `lab/results/perch_holdout.jsonl`: 2,480 rows, all fresh (hash + env match), 0 duplicate keys |
| Candidate identity | `my_agents/SUBMIT_apex_v17.yaml` == `my_agents/_sweep/r2/e3_lo5.yaml` (tree identical, only agent_name differs) |
| Schedule | 31 opponents (`lab/archetypes/perch.txt`) x 20 seeds (first 20 of `lab/seeds/league_holdout40.txt`) x {perch_offense, perch_defense}; sides alternate by seed index, so each (opponent, seed) gives exactly 1 defense + 1 offense game: 620 + 620 per candidate |
| No-contact | Rulebook 5 #6: 300 s, no damage on either side = **both lose, 0 points**. `lab/arena.score` returns tag X / 0 points / HP 100:100 (HP diff 0). Win rates count X as a non-win. All 11 V17 X rows are `no_contact` at 300 s, 100:100 |
| V17 defense | 361 W (354 kills + 7 timeouts) / 0 D / 248 L (all health_zero) / 11 X. 1,083 of 1,860 points. HP +11.14/game |
| V16 defense | 343 / 0 / 262 / 15 X = 55.3% [51.4, 59.2]. HP +6.05 |
| Offense | both 620-0-0, HP +99.96; **620/620 games identical** |
| Neutral_duel holdout (`r2_neutral_holdout.jsonl`, 40 seeds x 22) | both 871-1-8, HP +68.78; **880/880 games identical** |

Paired defense V17 vs V16 (620 games): 39 wins gained, 21 lost, 557 identical outcomes (2 identical games).
25 of the 39 gains are against the a1_noseon family, 11 of them V16 no-contacts that became wins. The 21 losses are
spread out: 10 noseon (5 are new X on seed 1914160614), 8 red stand-ins, 1 V1, 2 other. Many flips are knife-edge:
in case F1 V16 "won" with 0.1 HP left.

| Statistic (V17 - V16, defense) | 95% interval |
|---|---|
| dWin, seed-cluster bootstrap | [-0.8, +6.3] pp |
| dWin, opponent-cluster bootstrap | [+0.6, +6.0] pp |
| dWin, two-way (opponent x seed) bootstrap | [-1.5, +8.5] pp |
| dHP/game, opponent-cluster | [+1.2, +10.1] |

## 2. Failure taxonomy (V17 defense non-wins: 248 L + 11 X)

| Class | Attackers | Games | V17 W-L-X | Observations | Hypotheses (untested unless noted) |
|---|---|---|---|---|---|
| **H: hard pursuers** | a4_press_a/b/d, a4_press_c (gf 30), V12, V14, V15, BlackMamba, a5_dive_b/c, red_prime_v6b, red_tactician_v8d | 240 | 8-232-0 | 207/232 deaths < 30 s (median 21.8 s). 72% survive pass 1 (median -77 HP) and die on the 2nd attack. 0 damage dealt vs 10/12. Attacker enters 3,000 ft at ATA 10-20 deg | H1 (supported by E3): the attacker's `g_full_ata_deg` <= 30 keeps its ATA under 20 deg through the window. H2 (supported by E1 on one seed): V17's turning break is the wrong response; a nose-low extension can deny the window. H3: after pass 1 V17 never reverses (ATA stays > 90 deg) |
| **N: a1_noseon family** | noseon_a/b/c/d/e | 100 | 81-8-11 | All 11 X are vertical "wheel" stalemates on 3 ICs (s1914160614 x5, s1925358503 x4, s124530366 x2). Losses come late (60-110 s) | Stalemate depends on the IC. Earlier wheel breakers lost 26-49/120 dev games, so a narrow fix is unlikely |
| **C: chaotic flips** | red_phangman (3 L), red_tracker (2 L), SUBMIT_apex (3 L) | 60 | 52-8-0 | Flips go both ways between V16 and V17. Late losses with HP close | No single mechanism. Treat as noise unless a general change moves them |
| **IC effects** (exploratory, n = 20 ICs) | all | | | Per-IC wins correlate with the defender's initial heading offset from the threat axis (r = +0.47), HCA (+0.44), altitude (+0.42) and attacker overtake (-0.36). Hard-class wins only at ICs with large offset/HCA | Higher start altitude = more room for the dive extension (consistent with E1) |

Recordings (deterministic; regenerated with scratchpad `cases.py`) in `lab/results/v17_def_cases/` (gitignored):
`H1_press_a_pass1_survived_then_killed` (perch_defense s1035619645), `H2_v12_fastest_kill` (8.9 s),
`C1_noseon_b_same_ic_win` (same IC as H1; the gf-default attacker drifts to ATA 31-36 deg by 3,000 ft),
`X1_noseon_a_wheel_no_contact`, `F1_prime_v17_L23s` / `F1_prime_v16_W163s` (knife-edge pair), `S1_phangman_late_loss`,
`W1_tactician_hard_win`.

Code paths (`my_agents/SUBMIT_apex_v17.yaml`): `def_break_lag` (is_defensive 120 & nose_far 120 -> lag 3,000 ft,
aim -500, burst 1.0) fires only while ATA > 120. After that `press_always` (pure, burst 1, gf 20) flies the break. That
node accounts for 22,908 of the defensive HP lost against all attackers. `deck_guard` floor 3,500 ft / 2.5 s. The
L2 doctrine (`initial_pull_g` 7, `g_fraction` 0.95, `energy_backoff_floor` 0.5) sets G during the break: 5.3-6.5 G at
293-340 KCAS in H1.

## 3. Engine-ceiling hypothesis: evidence and controlled experiments

Claim under test: "against hard pursuers from the perch, defense is unwinnable in this engine".

| # | Experiment | Status / result | Supports or rejects |
|---|---|---|---|
| prior | 48 random 1-2-phase YAML openings x 3 attackers x 10 seeds | 1 win / 1,440 | weak support (narrow search) |
| E3 | Attacker dose-response: a4_press_a with tail-chase `g_full_ata_deg` 20..50 x burst {1.0, 0.8} vs V17/V16, 20 dev seeds | gf <= 30: 0/20; 35: 5/20; 40: 14-15/20; 50: 20/20 | Rejects a scenario-wide ceiling. Any limit belongs to the attacker class |
| E1 | **Oracle**: open-loop L1 action schedule (12 segments <= 4 s + doctrine overrides; V17 after the schedule) searched per (attacker, seed): 672 evaluations, 40 s smooth objective, top 6 replayed over the full 300 s. Any tree emits some schedule, so the best schedule is an upper bound for every tree on that cell | vs a4_press_a: **s137392283: 6/6 top schedules WIN the full game** (5 gun kills, 4 at 100 HP; 1 attacker hard-deck), using a diving extension (13.2 -> 2.2 kft, 347 -> 535 KCAS, range never < 3,190 ft) vs V17 dead at 12.4 s. **s2212468480**: survives 40 s at 84 HP (vertical climb at WEZ edge), full game still lost at 54-68 s (V17: 22.8 s). **s2309352802** (+136 kt overtake, attacker 9 deg off dead astern): best = death at 35 s (V17: 11.1 s) | Rejects the ceiling on 1 of 3 cells; open (search-limited) on the other 2. The ceiling depends on the IC, not a universal property |
| E1-LH | Long-horizon oracle (20 segments <= 5 s, 90 s objective) on the unconverted cells | **a4_press_a s2212468480: 3/6 top schedules WIN** (kills at 74/104/165 s; V17 L at 22.8 s). Mechanism: take the pass-1 hit, steep dive drag race (282 -> 453 KCAS) holding 3,600-4,400 ft range, second hit (-53 HP), then dive to **1,177 ft** (177 ft above the hard deck); the attacker's 4,500 ft deck guard breaks it off, we reverse and kill. Same deck-guard asymmetry as E6, flown at the limit. Remaining cells running | press_a s2309352802 (hardest IC, +136 kt): 0 wins (best death 32 s, V17 11.1 s). **a5_dive_b s2212468480: 6/6 WIN** (V17 L 21.4 s) via a slow **vertical scissors** (86-135 KCAS, pitch +50-69 deg, min altitude 10,042 ft, no deck use). **red_prime s2309352802: 6/6 WIN** (V17 L 15.6 s). Totals: 4 of 5 hard cells converted by some schedule; mechanisms are deck asymmetry (press_a) or slow vertical scissors (dive_b) | The strong ceiling is false for 3 of 4 attacker styles tried. Queued control: the same oracle vs press_a with a 2,500 ft deck floor |
| E5b | Post-hit oracle with an end-state objective (rewards finishing the horizon offensive), 16 segments, 70 s | **red_prime s798244510: 6/6 WIN** (kills 76-112 s, up to 71 HP; E5 was 2/6). a4_press_a s2731312636: best deals 41 HP but dies at 97 s (V17 24.7 s, 0 dealt). a5_dive_b s3159920272: death 44 s (V17 26.1). V12 s3589870563 (E5 rerun): death 40 s (V17 21.8) | Post-hit conversion is robust vs red_prime only; vs press-core / BlackMamba / V12 types the opening decides |
| CTRL | Long-horizon oracle vs a4_press_a with its deck floor lowered to 2,500 ft, on the two seeds that converted vs the normal attacker | s137392283: **0 wins** (normal press_a: 6/6) -> that win was pure deck asymmetry. s2212468480: **6/6 WIN**, 3 by the attacker **stalling** (<100 KCAS for 10 s, lured into a slow vertical fight; press_a has no speed guard) and 3 by gun kills | Two mechanisms beat full-G pursuers: their deck guard (E6) and their missing speed guard (stall bait). Both are opponent-specific |
| SG | Stall-guard ablation (the scissors flies below V17's 190 KCAS stall_guard): V17 / rvA / rvD with stall_guard 150 and 130, 12 hard x dev20 | v17s150/s130 **identical to V17** (+0/-0); rvAs150/s130 +0/-3; rvDs150 +2/-4; rvDs130 +0/-4 with 3 stall/deck losses | **Rejected**: the stall guard is not what blocks a tree from the scissors. The oracle wins are seed- and timing-specific; geometry-gated branches built from them (dxE/dxG, rv, SG) all fail to generalize |
| E1' | Same search over constant actions only (the first run, caused by a clock bug: `ctx.t_s` is always 0) | ~400 evals: best = death at 21 s | Constant actions are not enough; sequencing matters |
| DX | YAML expression of E1's dive: branch `dive_extend` above `def_break_lag` (is_defensive 120 & nose_far 120 & range > 3,000 & closing -> pure, mode stable, burst 0, gf 80, aim below the foe), 5 variants + 2 doctrine variants, 12 hard attackers x 20 dev seeds | V17 4/240. **dxE (aim -2,500) 36/240: +34 / -2 paired, +21.6 HP/g, two-way bootstrap dWin [+2.9, +26.7] pp**, all gun kills, no deck losses. dxA (-4,000) 30, dxC (lag) 28, dxF (foe_faster gate) 27, dxB (no stable mode) 17. Doctrine g_fraction 0.81 + backoff floor 0.7: alone 0/240; with dxA, **32 own hard-deck losses** -> rejected. dxE wins span 11 of 12 attackers but 27/36 come from 3 ICs (start altitude 12.2-12.7 kft, range 6.6-7.1 kft) | A tree can realize part of the oracle gain |
| E6 | **Mechanism test**: a4_press_a with only its deck-guard floor varied (2,500..5,500 ft; ours is 3,500), dxE vs V17, 20 dev seeds | dxE: floor <= 3,500: **0/20**; 4,000: 2/20; 4,500: 3/20; 5,500: 11/20. V17: 0/20 everywhere | **Mechanism confirmed: the extension wins when the pursuer's own deck guard (more conservative than ours) makes it break off first.** Against pursuers with a guard as low as ours, the ceiling stands for this family |
| E5 | Post-hit oracle: V17 flies until its first damage + 0.5 s, then a searched schedule (12 segments, 40 s objective, no doctrine change), top 6 replayed over 300 s. Cells chosen per attacker style with typical hit-to-death gaps (probe: 155/236 dev hard losses leave >= 8 s) | **red_prime_v6b s798244510: 2/6 top schedules WIN the full game** (kills at 160-169 s, HP 44-58; V17 alone L at 49.9 s): a post-hit **vertical scissors** (pitch +76 deg, 115-130 KCAS at 18 kft, then nose-down), attacker overshoots in the vertical. a4_press_a s2731312636: survival 24.7 -> 52-54 s, 0/6 wins. a5_dive_b s3159920272: 26.1 -> 41 s, 0/6. V12 s3589870563: 21.8 -> 35 s at 288 evals (process died; rerun queued) | Conversion after pass 1 exists vs one attacker; vs press-core/BlackMamba types only delays. Objective improved for E5b (rewards ending the horizon offensive; 70 s horizon) |
| E2 | Positive control: 84 library trees (ladder, all SUBMIT_apex versions, all red stand-ins) defend vs a4_press_a / a5_dive_b / red_prime_v6b on 20 dev seeds | not run (lower priority after E6) | Does any existing tree already defend? |
| E4 | Kinematic margin: from E1 and holdout traces, compare the attacker's turn-rate margin and closure at window entry for extension vs break | planned | explains why the dive works and where it cannot (altitude, overtake) |

Decision rule. The ceiling is **supported** for a class only if E1 finds no zero-damage or winning schedule in >= 600
evaluations on >= 3 seeds x >= 3 attackers, E5 finds no conversions, and E2 finds no defending tree. It is
**rejected** for a class when the oracle finds damage-free or winning schedules on multiple seeds and a
geometry-gated YAML branch reproduces part of that on unseen seeds.

**Oracle totals (2026-10-02).** V17 loses all 9 hard cells tried. Some open-loop schedule wins 6 of them: press_a
2/3 (deck asymmetry), press_a with a 2,500 ft floor 1/2 (stall bait), dive_b 1/1 (slow vertical scissors), red_prime
2/2 (opening and post-hit). Unbeaten: press_a s2309352802 (+136 kt overtake, attacker nearly dead astern), press_a
floor2500 s137392283, and the post-hit phase vs press_a / dive_b / V12. **The engine does not impose a ceiling. The
barrier is generalization:** every geometry-gated branch built from these wins (dxE, dxG, rv, stall-guard ablations)
failed on the dev ladder. The winning maneuvers depend on seed and timing and exploit opponent-specific guards.

**Current verdict (evidence, not proof).** "Defense is impossible in this engine" is false. Defense is decided by
three attacker properties: its tail-chase `g_full_ata_deg` (E3: <= 30 means no win for V17), its deck-guard floor
relative to ours (E6: the only winning escape found so far needs the pursuer to pull out first), and the IC (start
altitude, range, overtake). Against a pursuer with gf <= 30 *and* a deck guard no higher than ours, no winning
policy has been found (oracle: 2 cells x 672 evals with a 40 s horizon; DX: 0/20 at floors <= 3,500). For that
sub-class the ceiling is plausible but not proven. Still to test: E5 post-pass conversion, a longer-horizon oracle
(90 s, schedule up to 60 s), and E2.

## 4. Ranked improvements (expected benefit x probability / effort; regression risk)

| Rank | Change | Benefit (games in play, defense) | P(success) | Effort | Regression risk | Gate to proceed |
|---|---|---|---|---|---|---|
| 1 | **Identification-gated drag-race extension** (`my_agents/_sweep/r3/dxG160/165/170.yaml`): dive (pure, mode stable, burst 0, gf 80, aim 2,500 ft below the foe) only while the pursuer's nose is *tight* on us (foe ATA < 20/15/10 deg via is_defensive aspect 160/165/170), it is outside 3,000 ft and closing. Otherwise V17's turning break | Hard (dev20, 240 each, paired vs V17): dxE +34/-2, dxG160 +33/-2, dxG165 +29/-1, dxG170 +13/-3, but 27/36 of dxE's wins come from 3 ICs. **Same 10 seeds, all 31 attackers (hard + soft): dxE net -23 of 222 (dHP -23.5), dxG160 -14 of 310, dxG165 -5 (dHP -5.6), dxG170 -15 (4 new X). ALL REJECTED** | none found: at the moment the dive must start, hard and soft pursuers both look nose-on; the escape also needs the pursuer's deck guard above ours (E6) and a favourable IC | done | high, confirmed: soft-class losses vs noseon/leadturn/turnfight | closed. Reopen only with a better identification signal |
| 1b | **Widen the deck asymmetry**: lower our own deck-guard floor/lookahead (3,500/2.5 -> e.g. 3,000/2.0) only inside the extension | extends 1 to attackers with floors of 3,500-4,000 ft | unknown | low | **high**: the hard deck is an instant loss; dxAdoc showed weaker pull-outs crash 32/240 | sweep with a zero-crash requirement over all roles |
| 2 | **Post-pass reversal**: after the first pass (attacker's ATA > 30, opening range) reverse into it instead of re-breaking with lag. Gate on our own damage taken (`low_health`) or the attacker's overshoot (closure < 0, its ATA > 30), so soft-attacker games, where V17 rarely takes a first-pass hit, stay untouched | up to 168 survived-pass-1 losses | unknown (E5) | medium | low-medium: fires only after damage | E5 finds conversions |
| 3 | **Doctrine energy knobs** (`g_fraction` 0.81, `energy_backoff_floor` ~0.7: common to all zero-damage schedules) | none: **REJECTED** (alone 0/240 vs hard; with the dive, 32 own hard-deck losses) | - | - | high, confirmed | closed |
| 4 | Noseon wheel breaker (11 X, 8 L) | 19 games | low (prior attempts -26..-49/120) | medium | medium | only as a side effect of 1-3 |
| 5 | Chaotic red flips | 8 | low | n/a | n/a | do not target |
| 6 | Head-on / neutral (secondary): 8 L + 1 D of 880, concentrated on seeds 1577509026 / 827277468 (noseon_a/d, red_basic) + BlackMamba / V1 pass 2 | <= 9 | low-medium | medium | medium (neutral is chaotic) | after defense; keep 880-game identity check |

## 5. Rules of thumb treated as hypotheses

| Hypothesis | Test | Current evidence |
|---|---|---|
| "Speed/energy first" | Paired dose-response of the extension dive depth (aim -1,000..-5,000 / floor) and of `g_fraction` | E1: the zero-damage schedule spends 11 kft of altitude to buy 190 kt. Energy is *traded*, not hoarded |
| "Avoid unnecessary climbs" | Measure climb (dAlt, time at pitch > 30) in V17 wins vs losses by class; intervention = cap the climb in the nodes that climb | V16 break flaw (oblique loop to +39 deg pitch) fixed in V17; no data yet on V17's remaining climbs |
| "No absolute thresholds" | Every new gate is relative (aspect, ATA, range vs WEZ, closure, foe_faster) except the deck floor (a rule constant) | n/a |

## 6. Generalization protocol

| Set | Seeds | Opponents | Use |
|---|---|---|---|
| DEV | 20: `lab/seeds/perch_screen10.txt` + dev2 (league_screen 11-20) | 31-opponent ladder + 12 E3 dose attackers + oracle cells | tuning, sweeps, ablations |
| SELECT | hold20 (first 20 of league_holdout40): **burned**, it now informs development | 31 ladder | choose among <= 3 finalists only; never tune on it |
| FINAL | 40 fresh: `lab/seeds/league_holdout.txt` entries 41-80 (checked: none appears in any `lab/results` file) | 31 ladder + **>= 12 unseen policies** made blind by a scripted generator (fixed RNG seed, DSL vocabulary: pursuit/gf/burst/aim/lag ranges plus R1-node-inspired types, e.g. lead-turn burst 1.0, stable-mode head-on), hashed and committed **before** the first evaluation | one-shot go/no-go, all roles (def, off, neutral_duel) |

Ablations: every branch in the final candidate must hold up leave-one-out on DEV, and the doctrine changes are tested
separately from the branches.

## 7. Acceptance criteria (on FINAL, paired vs V17)

Report for each role (def / off / duel): W-D-L-X, points, win rate with Wilson and two-way cluster-bootstrap CIs,
HP diff per game, kills, wins gained/lost; per-group rates (TOP/MID/LOW/LIN/DIVE/RED/UNSEEN) and the worst group.

Accept only if all of these hold:
1. Defense: two-way bootstrap lower 95% bound of dWin > 0, and dHP > 0.
2. Breadth: gains in >= 3 groups and >= 5 distinct attackers; no single attacker gives > 40% of the net gain;
   leave-one-attacker-out keeps dWin > 0; the worst-group defense rate does not drop (tolerance 1 game).
3. Offense: >= 99.5% wins, at most 1 W->L per 620.
4. Neutral_duel: wins lost <= wins gained + 2 per 880, no new X, HP diff >= V17 - 1.0.
5. Safety: no new hard_deck/stall losses in any role; no-contacts not above V17 in any role.
6. Training centre (secondary): battery_v340d >= 111.

## 8. Missing evidence

- No REAL perch games exist for V17 or any other team. The rulebook says every participant match is neutral_duel,
  and no round-2 document confirms perch starts. Defense work is a hedge on an unconfirmed format.
- How other teams attack from the perch cannot be observed. R1 replays (acmi12) carry L1 fields, but the duels have
  almost no tail-chase phases, and since v3.5.0 replays strip opponent fields. A weak proxy: about 7 of 55 R1 teams fly
  pure pursuit >= 60% of the time with burst >= 0.85 when nose-on, including R1 finalists The_Chase and horse_power.
  Their tail-chase `g_full_ata_deg` (the decisive parameter) is not logged.
- The hard class over-weights our own lineage (V12/V14/V15 are 3 of 12) and archetypes we built.
- V17 has not been uploaded, so there is no training-centre confirmation.

## 9. Next steps (ordered)

0. **Status 2026-10-01 night.** DONE: unseen set frozen (`lab/unseen.py` seed 20261001 -> 18 trees in
   `lab/archetypes/unseen/`, SHA-1 `MANIFEST.txt`, list `lab/archetypes/unseen.txt`; validated; smoke vs
   examples/starter 18/18 ran, 0 failures/DQ; never scored against our candidates). DONE: `lab/seeds/final40.txt`.
   DONE: E5 on 3.5 cells (above). PAUSED by user (all runs stopped): damage-gated vertical reversal screen
   `rvA..rvE` (`my_agents/_sweep/r3/`; low_health 95 & is_defensive 120 & range < 4,000 [& opening] -> pure
   stable burst 1 gf 50 aim +4,500/+2,500) vs 12 hard x dev20, V17 = 4/240: rvA 1 (+0/-3), rvB 1 (+0/-3),
   rvC 2 (+0/-2), rvD 5 (+5/-4, dHP +0.7: noise), rvE (4 s commit) 2 (+1/-3) -> **reversal family REJECTED**
   (the single-cell oracle conversion does not generalise as a geometry-gated branch). 2026-10-02: resumed;
   long-horizon oracle (4 cells), E5b (3 cells), V12 E5 rerun RUNNING (scratchpad chain9.sh).
   Real perch replays (user will supply): parse with `lab/real_battery.py <folder> --agent ... --out ...` and
   pair with local runs via `lab/compare.py`. Training-centre perch = 5 reds x 2 seeds per role, so it checks
   lab fidelity, not win rates.
1. (done) dxG screen: all gates net negative, so the extension family is closed.
2. E5: post-first-damage oracle on 3 dev seeds x a4_press_a (scratchpad `oracle_e5.py --after-damage 2.5`). If it
   converts, decode the schedules (as with E1) into a damage-gated reversal branch (rank 2) and screen it like dxG.
3. Longer-horizon oracle (schedule up to 60 s, 90 s objective) on the 2 unconverted cells plus 1 cell each vs
   a5_dive_b and red_prime_v6b, to settle the ceiling for the gf <= 30 / low-deck-guard sub-class.
4. Build the FINAL unseen opponent set (blind generator, fixed seed; vary pursuit, gf 20-75, burst, aim offsets and
   **deck-guard floor 2,500-5,500 ft**, which E6 shows is decisive) and commit it before any candidate is scored on it.
5. SELECT on hold20 among <= 3 survivors; FINAL once; ship only if section 7 holds; otherwise keep V17.

### Next options after the 2026-10-02 runs (decision needed)

A. **Opponent-guard probes as identification.** Both mechanisms target attacker guards we can't see directly. Test
   whether a short, cheap probe (e.g. a shallow dive that a 4,000+ ft deck guard reacts to, visible as the foe
   pulling up / foe_climbing) can identify exploitable attackers before committing. Controlled like E6:
   dose-response over the attacker's deck floor and speed guard, then the hard + soft dev ladder.
B. **Distil the oracle into a tree.** Run the oracle on many (attacker, seed) cells, label the winning trajectories'
   observable states with the action family flown, fit a shallow decision tree, compile it to YAML, screen it like
   dxG. Uses only our own simulations, not replays. Cost: about a day of compute.
C. **Stop defense work here.** Keep V17 and spend the remaining time on neutral_duel/head-on and on lab fidelity once
   the real training-centre perch replays arrive. Those replays also show whether real opponents are hard or soft
   attackers, which decides whether A/B are worth it.

## 10. Experiment log (this session)

- Tools (session scratchpad): `base.py` (baseline/paired stats), `taxo.py` (taxonomy), `oracle.py` /
  `oracle_e5.py` (schedule oracle; a tick counter replaces `ctx.t_s`, which the engine never sets), `fastrun.py`
  (no-ACMI batch runner, ~18x real time), `cases.py` (recordings), `r1style.py` (R1 proxy).
- Harness checks: an empty schedule reproduces the league row exactly (L 23.73 s); a scripted constant action equals
  the same one-node YAML exactly; first-damage time from the tick clock (7.95 s) matches the ACMI.
