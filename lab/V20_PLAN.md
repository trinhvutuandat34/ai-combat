# ApexV20 — analysis of the real ApexV19 training-centre replays and V20 plan

Status: COMPLETE — ApexV20 (§10) is the Round-2 entry; the V21 search (§11, 2026-10-10/11) found no candidate that passed; upload
steps in §9. Started 2026-10-09. Replays: `D:\새 폴더\acmi16` (40 unique files; the 4th upload batch
duplicated batch 3 byte-for-byte and was dropped). Parsed rows: `lab/results/real_apexv19.json`. Tick parser:
`lab/r2_tools/acmi_parse.py` (`--segments --hits --rows`). Replays are for our own study only (rulebook §11) — no
stand-in is fitted to them; every candidate below is a generic rule tested on lab populations.

## 1. Rules that decide what matters

- Round 2 (qualifier, deadline 2026-10-13 00:00 KST) = `perch_offense` geometry, every pairing plays N seeds ×
  2 games with roles swapped on the same seed. Judging §5: 3/1/0 points, 300 s without damage = double loss
  (`no_contact`), timeout = HP lead. Live games (top 4): wins → **faster won game** (a timeout win counts 300 s)
  → summed HP. When both offenses win, the pair goes to the side that **survived longer on defense**.
- The finals-qualification league and the finals use `neutral_duel` → neutral must not regress.
- Gun: 500–3,000 ft, ATA < 30°, 50 HP/s × tier by ATA to the target's CURRENT position:
  < 2° 1.0, < 10° 0.75, < 20° 0.5, < 30° 0.25. Lead aiming costs damage.
- `red_rl` (training centre) = RL policy trained against the round-1 submissions, same doctrine/guidance/flight
  layers as us. It is the best available proxy for strong unseen same-SDK opponents. It cannot be run locally.

## 2. Real V19 results (40 games)

96 pts, 32-0-8, HP +48.3/game, 32 kills — identical to real V18 in 37/40 games (the deck floor change touched
3 perch-defense games: tactician s127047882 L −64.4 → −36.1, rl s296029404 L −31.0 → −74.3 (but survived 72 → 94 s),
tactician s2198939071 W +29.1 → +29.6).

| Scenario | W-L | Median win time | HP/game | Losses (time) |
|---|---|---|---|---|
| perch_offense | 10-0 | 18.6 s (8.7–30.6) | +100.0 | — |
| perch_defense | 7-3 | 75.1 s (69.4–85.5) | +18.0 | rl 10.6 s, rl 93.9 s, tactician 85.6 s |
| headon | 7-3 | 32.9 s | +19.9 | rl 32.5 s / 45.3 s, adaptive 39.1 s |
| neutral | 8-2 | 52.3 s | +55.3 | rl 31.6 s / 41.4 s |

By opponent: adaptive 7-1, prime 8-0, tracker 8-0, tactician 7-1, **rl 2-6** (only the two perch-offense games won).

## 3. Strengths (keep)

S1. **Perch offense 10/10, zero damage taken, every game a kill** (8.7–30.6 s), including both games vs red_rl
    (23.3 s, 25.9 s) whose defense is an AB climbing turn (pitch +40–60°, 345 → 200 kt). The rundown opening
    (`rd_chase`) closes 6 kft in 3–5 s and hands over to the capped tree when the defender breaks.
S2. **Extend-and-reverse defense vs non-AB attackers 7/8**: every game vs adaptive/prime/tracker/tactician extends
    39–45 s with no switch (attacker capped ~465 KCAS falls back to ~16 kft), reverses (`reverse_in` 8 s) at
    640–680 kt and wins the post-reversal passes (kills at 69–86 s, HP +30 … +76).
S3. **Second-pass dominance**: after the first head-on exchange we out-turn the reds (second passes in pd wins:
    dealt 45–70 HP vs 0–23 taken; e.g. adaptive pd s206916440 73.2 s: 69.5 dealt / 23.3 taken).
S4. Deck guards: no own hard-deck / stall loss in 40 games (min altitude 1,792 ft, rl pd s296029404).

## 4. Weaknesses and recurring failure patterns

W1. **Defense vs an AB attacker: the extension fails within 4–10 s and the break comes too late (R2-critical).**
  - rl pd **s1213749940** (V18 = V19): start 4,825 ft, red 447 kt AB vs our 337 kt. `ext_escape` 0–3.9 s
    (337 → 379 kt; red 447 → 474 kt, closure 113–132 kt). At 3.9 s range 3,978 ft → `def_break_lag`: the
    attacker sits at dead six, the lag aim point is behind us, the guidance rolls inverted (dphi 159°) and pulls
    into a split-S (pitch −83° at 8.5 s) while the doctrine power schedule holds 375 KCAS (`pwr=decel`, throttle
    0.2). red_rl follows at ATA 4.5–8.4° from 2,984 ft: **−100 HP between 8.0 and 10.6 s**.
  - rl pd **s296029404**: extension 0–5.5 s, then **15 switches ext_escape ↔ def_break_lag in 4.7 s**
    (5.5–10.2 s, 0.3 s dwell each) at 388–391 KCAS, 4.9 → 3.9 kft — the abort gate (`>390 KCAS & closing ≥150 fps &
    <5,500 ft`) re-arms each time the break's decel pulls us below 390. Neither running nor turning, the break
    finally sticks at 3.6 kft: **−77 HP at 12.6–16.2 s** (red ATA 11–19°). We survived to 93.9 s on 22.8 HP.
  - Same mechanism in the lab: V19 vs `u_stablehead_2__early` s4027091524 (FINAL6) alternates 4.5–9.5 s at
    386–392 KCAS, dies at 21.3 s. The "early" AB family is V19's largest lab loss source (FINAL6: early 52-28,
    snip 41-18, rundown 46-13, u_press 46-14, u_yoyo 39-21).
  - Live-game cost: when both offenses win, survival time decides; 10.6 s on defense loses the pair to anyone
    who survives longer.

W2. **Head-on gunnery: we always enter the window at tier 0.75, a precise opponent at tier 1.0.**
  - All 10 real head-on first passes: our mean window ATA 3.8–11.2° → 47–53 HP dealt. red_rl 1.2–2.0° → 65 HP.
  - rl headon **s2802846966**: `press_always` (pure) holds ATA 0.1–0.4° from 7 to 6.1 kft (16.5 s); at 17.0 s
    `one_circle_slow` (aim +700 ft) 4.5° at 5.2 kft; 17.5–18.0 s `approach_lead5` (0.5 s lead) 10.6–10.9°;
    window 18.2–19.6 s 7.7 → 6.8° (mean 7.3) vs red 2.0° → **dealt 52.5, took 66.0**. Died 32.5 s, red at 9.7 HP.
  - rl headon **s4118521139**: ATA 1.2° at 5.4 kft (20.5 s) → `approach_lead5` 4.8–9.1° → window mean 5.9° vs
    1.2° → 51.3 dealt / 65.3 taken; died at 45.3 s with red at 9.6 HP. One equal first pass wins both games.
  - adaptive headon **s3630558635** pass 2 (35–38 s, slow 240 kt, red 1,500 ft above): ATA 2.4° at 5.3 kft under
    pure → `approach_lead5` 18.1° → 30.5° at window entry: **0 dealt, 44 taken** — the game's deciding pass.
  - The same passes decide perch defense: first post-reversal pass tactician pd s2198939071 (55.4 s) 11.8° vs
    2.3° → 37.9 dealt / 67.0 taken; tactician pd s127047882 (56.0 s) 18.1° vs 5.6° → 34.5 / 53.5 (the loss).
W3. **Neutral merge vs an RL-grade opponent**: rl neutral s540779695 — red's nose is on 4 s earlier (12 s: ours
    50°, red 31°); window 16.1–18.4 s 17.6° vs 4.7° → 53.6 dealt / 85.3 taken. rl neutral s2019449503 —
    symmetric ~21° passes, red edges each by 3–7 HP (tier boundary at 20°), three passes, lost by 16 HP.
W4. **High-speed reversal into a split-S** (tactician pd s127047882): `reverse_in` starts at 670 KCAS with the foe
    slightly low → nose to −62°, fast deck guard 45.6–55 s at 3.3 kft, first pass nose-high at 498 kt.
    Earlier lab tests of speed-gated reversals (rv1–3) were negative → not a V20 target without new evidence.
W5. **Offense kill speed** (live tiebreak only): first bursts at ATA 17–23° (tier 0.25–0.5) vs crossing defenders
    (HCA 90–105), kills need a second pass. Offense is already 100 % — low priority; offense stalemate breakers
    (ly/lt, 10-09) were rejected.

## 5. V20 changes (prioritised)

| # | Change | Evidence | Expected benefit | Implementation | Validation |
|---|---|---|---|---|---|
| P1 | Sticky extension abort (no ext/break chatter) | W1 (rl s296, lab early s4027) | defense vs AB attackers: fewer early deaths, longer survival | candidates a360 / a340 (abort speed below the break's 375 KCAS), ac5 (5 s commit), anb (no abort, reference) | FINAL6 AB-family defense cells (380, V19 rows), then FINAL7 both roles |
| P2 | Precise straight head-on approach | W2 (10/10 real first passes at tier 0.75; RL 1.0) | +10–17 HP per straight pass; head-on/neutral vs precise opponents; post-reversal passes on defense | hs65 / hs60 / hs70 / hs65n (pure `mode: stable` at HCA ≥ 160–170, 3–6.5 kft), ns5/ns8 (stable only when the nose is already on), np5/8/12, hp65/hpg (plain pure) | V19 mirror (headon/neutral/neutral_duel both sides), RL-style stand-ins, battery ≥ 111, neutral_duel 620, FINAL7 |
| P3 | (deferred) reversal speed, offense kill speed | W4, W5 | small | — | only with new evidence |

Do NOT do: seed patches for the 8 real losses, red_rl stand-ins fitted to these replays, changes judged on the
40-game battery alone (single cells flip chaotically: e.g. adaptive headon s284030679 flips W→L for every head-on
variant from a 2 HP difference in pass 2).

## 6. Test protocol

1. Identical conditions: every candidate plays the exact (opponent, seed, side, scenario) cells V19 played
   (`league.py --cells`, deterministic engine), paired per cell.
2. Screens on spent sets only (FINAL6 defense cells, perch_screen10 mirror / RL-style / neutral).
3. Generalisation gate on unused data: FINAL7 = `lab/archetypes/r2final7` (40 opponents) × `lab/seeds/final7_20`,
   both roles (3,200 games, paired vs V19) + neutral_duel 620 + battery ≥ 111.
4. Metrics per role: W-D-L-X, median time to win, median survival time in losses, HP diff, paired flips (+/−).

## 7. Round-2 objective and benchmark (user direction 2026-10-09)

Optimise, in this order, exactly what Round 2 counts (rules §3, §5, §8):
1. stage-1 points per pair (3 per won game; no-contact = 0 for both),
2. mean HP diff per game (a defense loss at −100 vs −60 matters; violations record our HP 0),
3. kill wins,
4. live pair (top 4): wins → faster won game (timeout win = 300 s) → summed HP → WEZ time / mean ATA.
   When both offenses win, the side that survived longer on defense wins the pair → offense kill time and
   defense survival time are first-class metrics.

Tool: `lab/r2_tools/r2score.py` (pairs = same opponent and seed, both roles; paired vs V19; opponent-cluster
bootstrap 90 % CI for Δpoints/pair and ΔHP/game; flips; live-game outcome per pair).

**red_rl benchmark.** red_rl runs only on the server: every upload replays the same 4 perch seeds (offense
3032637278 / 3494223685, defense 1213749940 / 296029404; `perch_defense` seed S = `perch_offense` seed S with roles
swapped, attacker speed jitter +10 kt), so it is a confirmation, not a development set. Development proxy =
**RL-grade family** `lab/r2_tools/mk_rlfam.py` (generic randomised trees with red_rl's observable traits: AB pursuit
toggling around a 470–530 KCAS cap, precise gun tracking, AB-zoom / break / extend defense, stable head-on).
`rlfam_dev` (seed 20261009, 12 members) for development, `rlfam_val` (seed 20261010, 12 different members) only for
validation. Realism check on the 4 real red_rl perch seeds (V19, `lab/cells/rlreal4.txt`): offense W 19.9–25.2 s
for 10/12 members (real 23.3 / 25.9 s); defense s1213749940 L at 11.1–11.8 s vs rlf_04/05/08 (real L 10.6 s) with the
same chatter + split-S mechanism; s296029404 8/12 L (real L).

V19 vs rlfam_dev × perch_dev20 (240 pairs): OFF 240-0 (kill 21.9 s); DEF 146-94 (61 %), death median 31.7 s, HP(L)
−100 always; live 216-24; 4.83 points/pair. Killers = gun_track attackers (rlf_04/05/08/12: 11–16 L of 20).

## 8. Results (paired vs V19; RL family = rlfam_dev × perch_dev20, 240 pairs / 240 defense games)

Intervals: "opp" = opponent-cluster bootstrap; "2-way" = opponents and seeds resampled independently (per-seed geometry
effects are large, e.g. a360 −6 on seed 334703041, +10 on 2902462125) — decisions use the 2-way interval.

### 8.1 W1 defense vs AB attackers — extension abort (hypotheses: chatter / abort timing / no abort / commit)

| cand | change | RL-family defense W-L | Δpts/game [2-way 90 %] | surv(L) | FINAL6 AB-zoo (380) |
|---|---|---|---|---|---|
| V19 | abort 390 KCAS (chatters) | 146-94 | — | 31.7 s | 246-94-40X |
| a370 | abort 370 KCAS (sticky) | **162-78** | +0.200 [−0.150, +0.562] | 44.7 s | — |
| a360 | abort 360 KCAS (sticky) | **158-82** | +0.150 [−0.163, +0.487] | 43.3 s | +14/−16, ΔHP +0.7 |
| a350 | abort 350 KCAS | 142-98 | −0.050 | 28.3 s | — |
| a340 | abort 340 KCAS | — | — | — | +13/−20, ΔHP −1.9 |
| ac5 | 5 s committed break on abort | 140-100 | −0.075 [−0.450, +0.287] | 36.1 s | +8/−7 |
| anb | no abort (extend to 4 kft) | 134-106 | −0.150 | 48.2 s | +15/−16, ΔHP −2.6 |
| az4 | abort → AB zoom (red_rl's own defense) | 50-190 | −1.20 | 24.6 s | — |

Mechanism of the gain (rlf_08 s2573426495): V19 chatters to 8 s, breaks at 3.6 kft, dies at 13.3 s; a360 breaks at
4.8 kft (2 s) and stays in the break, the attacker arrives with 350–370 kt closure, crosses the window fast and
overshoots (we survive on 13 HP, win at 108.9 s). 360–370 works (a brief 1–3 s extension, then a committed break);
350 breaks at once and loses the benefit. Not yet significant on 20 seeds → 40 more dev seeds (rldev40) queued.

60 dev seeds (perch_dev20 + rldev40, 720 defense games): a370 484-236 vs V19 445-275 (+0.163 [2-way −0.100,
+0.429], flips +102/−63, survival 29.1 → 44.9 s); a360 468-252 (+0.096).

**Abort gate neighbourhood (a360 base, dev20):** closing 200 fps −0.21, 150 (a360) +0.15, **100 fps +0.388
[2-way +0.013, +0.762], defense 177-63** (a36f100); range 6,500 −0.13, 4,500 −0.05. But a36f100 FAILS the lab
battery (108 < 111): prime pd ×2 and tactician pd s127047882 W → L at 8–22 s — the early break kills the
extend-and-reverse that beats speed-capped attackers (V19's strength S2). Trade-off confirmed: AB attackers punish a
late break, speed-capped precise attackers punish an early one.

**Discriminator 1 — attacker much faster (abf*, V19 abort kept + a second sticky abort that needs foe_faster ≥ K):**

| K | battery | RL-family defense (dev20) | Δpts/game |
|---|---|---|---|
| 90 | 114 (tactician s127 W→L) | 155-85 | +0.113 |
| **100** | **117, HP +68.7** (V19 +67.4; phangman pd W +47.8 → +100) | **157-83** | **+0.138** [opp +0.025, +0.250] |
| 110 | 117 (= V19) | 153-87 | +0.087 |

The speed gate cannot separate a 470-KCAS-capped AB attacker from a 465-KCAS non-AB one, so abf100 keeps only part of
a36f100's gain. **Discriminator 2 — memory instead of an earlier detection point:** V19's own detection point (closure
≥ 150 fps when we pass 390 KCAS) already separates the classes (a capped attacker has dropped below 150 fps by then);
only the 0.3 s re-arming is wrong → `cooldown` on ext_escape (ecd10/20/30, abfcd20) queued.

Dev results so far: abf100 on 60 RL-family seeds 463-257 (+0.075, flips +80/−62) — weaker than a370 (484-236,
+0.163); abf100 on the FINAL6 zoo (400 pairs) identical to V19 (+0.000, def flips +2/−2, live +1); a360 zoo +0.008.
ecd20 battery 117 HP +68.7 (= abf100's battery: capped-red games unchanged, phangman pd W +47.8 → +100).

**Pre-registered selection rule (written 2026-10-10 01:50, before any fresh-set result):**
1. Eligible: lab battery ≥ 117 with no W → L vs V19; FINAL6 zoo Δpoints/pair ≥ −0.02; RL family (60 dev seeds) Δ > 0.
2. Pick the eligible candidate with the largest RL-family Δpoints/game (ties: battery/zoo HP). One candidate only.
3. Gate on unused data, paired vs V19, both roles: `rlfam_val` × `final7_20` and FINAL7 (`r2final7` × `final7_20`):
   Δpoints/pair ≥ 0 on each set; neutral_duel 620: wins lost ≤ wins gained + 2; battery ≥ 111.
4. Pass → ApexV20 = that candidate. Fail → V19 stays; one retry allowed with the runner-up on the reserve gate
   FINAL8 (`unseen8` seed 20261080, `r2final8` 20261081, `final8_20` Random(20261082), frozen 10-10 00:45, unused).

### 8.2 W1 — break geometry (V19 base)

| cand | break | RL-family defense W-L | Δpts/game [opp 90 %] |
|---|---|---|---|
| vbp25 | lag, aim +2,500 (climbing) | 41-199 | −1.31 |
| vbp10 | lag, aim +1,000 | 54-186 | −1.15 |
| vbrd | rundown (max thrust) at the attacker | 14-25 (partial) | −0.85 |
| vbpure | pure at the attacker | 122-117 | −0.30 |
| vblead | lead at the attacker | 132-108 | −0.18 |
| **V19** | lag 3 kft, aim −500 (split-S) | **146-94** | — |

Climbing or turning into the AB attacker is much worse; the nose-low lag break is the best family so far →
aim −1,500 / −3,000 (alone and with a360) queued.

### 8.3 W2/W5 gunnery and offense kill time

- hs65 (stable straight head-on): perch R2 vs RL family identical to V19 (0 flips); head-on mirror vs V19 19-1 —
  only matters for head-on/neutral (training centre, finals league) → parked, needs the neutral_duel guard.
- gs8 (stable gun when ATA < 8): no change (kill 21.7 vs 21.9 s; FINAL6 offense 23.9 vs 24.3 s).
- okeep (no rundown hand-over): FINAL6 offense median 25.6 vs 24.8 s (slower). orp (rundown instead of capped press):
  2 offense losses on FINAL6 → rejected. Offense stays V19 (vs RL family 240-0; long kills only vs extend-type
  defenders rlf_01/03/12: 60–300 s).

## 9. Release checklist (Round 2 deadline 2026-10-12 10:00 KST; minimum resubmission interval 30 min)

1. Gate passed (section 8.1 rule) — numbers recorded in this file.
2. `PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tools/validate_agent.py my_agents/SUBMIT_apex_v20.yaml` → pass.
3. Codex review via the pre-commit gate (`.githooks`), fix valid findings, commit (lab tooling, then the YAML).
4. User uploads `my_agents/SUBMIT_apex_v20.yaml` to the site; wait for the training-centre battery (40 games).
5. Check the real battery against real V19 (96 pts 32-0-8; red_rl 2-6, perch_defense s1213749940 L 10.6 s,
   s296029404 L 93.9 s). The 4 red_rl perch seeds are fixed — a confirmation, not a tuning set.
6. If the real battery shows a regression the lab did not predict: re-upload ApexV19 (≥ 30 min after the last
   submission) before 10-12 09:00. The latest battery-passed submission at 10:00 is the Round-2 entry.

## 10. Release gate (pre-registered rule §8.1) — candidate ecd20 (= my_agents/SUBMIT_apex_v20.yaml)

Eligibility: battery 117 39-0-1 HP +68.7, no W→L (V19 117 +67.4) ✔; FINAL6 zoo +0.105 points/pair
[+0.015, +0.210] (≥ −0.02) ✔; RL family 60 dev seeds +0.463 points/game [2-way +0.188, +0.746] ✔ (largest).

| Fresh set (never tuned on), paired vs V19, both roles | V19 | ApexV20 (ecd20) | Δ |
|---|---|---|---|
| held-out RL-grade family rlfam_val × final7_20 (240 pairs, 960 games) | 4.950 pts/pair, def 156-84, live 230-10 | **5.375**, def **190-50**, live **239-1** | **+0.425 [2-way +0.175, +0.725]**, HP +15.9/game [+7.4, +25.9], def flips +41/−7, survival in losses 73 → 84 s |
| FINAL7 r2final7 × final7_20 (800 pairs, 3,200 games) | 5.336 pts/pair, def 629-102-69X, live 792-8 | **5.411**, def **649-83-68X**, live **793-7** | **+0.075 [2-way +0.007, +0.169]**, HP +2.9/game [+0.6, +6.1], def flips +26/−6, offense identical (794-6) |
| neutral_duel 620 guard (perch.txt × perch_screen10, both sides) | 612-4-4 | 612-4-4 | **identical game for game (620/620)** |
| lab training-centre battery (40 cells) | 117 39-0-1 HP +67.4 | **117 39-0-1 HP +68.7** | no W→L (phangman pd W +47.8 → +100) |

**VERDICT (rule §8.1): PASS on every condition → ApexV20 = ecd20 (`my_agents/SUBMIT_apex_v20.yaml`).**

FINAL7 by family: rundown 64 → 80 W (16 → 0 L), early 44 → 46, snip 58 → 60, every other family identical.
Rows are hash-checked (lab/r2_tools/freshrows.py: candidate, opponent and environment hashes match the current files).

## 11. Real ApexV20 battery (uploaded 2026-10-10, match 14:55) and the V21 screen

Replays `D:\새 폴더\acmi17` (40 unique; one upload duplicated as `_1`). Server engine is now `3a06796` (V19's
replays: `0261a86`), but 39/40 games are identical to real V19 tick for tick, so the environment did not move.
**Real ApexV20 = 96 pts 32-0-8, HP +47.7/game (V19 96, +48.3).** The only changed game: red_rl perch_defense
s296029404 — V19 L 93.9 s (−74.3), V20 **L 14.4 s (−100)**, diverging at 6.3 s. s1213749940 is identical (L 10.6 s:
one ext_escape → def_break_lag switch, no chatter, so the cooldown never acts there).

Mechanism (acmi_parse rows): with the cooldown the lag break is held; red_rl climbs with us at ATA 4–7° and the break
goes nose-high (pitch +28°, 390 → 271 kt, 17.3 → 18.8 kft) — tier-0.75 hits from 11.3 s, dead at 14.4 s. V19's
0.3 s chatter between extend and break had turned the same break nose-low (pitch −60°, 375–390 kt), red_rl's ATA rose
to 10–12° (tier 0.5) and V19 survived the attack on 23 HP.

The lab missed it: on the real seeds (`lab/cells/rlreal_tc.txt`, training-centre geometry, 24 RL-grade members)
V19 16-8 / V20 17-7 on s296029404 and 13-11 / 13-11 on s1213749940; offense 48-0 both. The members' ATA drifts to
10–15° in the 3–5 kft band where red_rl held 4–7° (their gun node starts at 3,000 ft). → tight-tracking family
`mk_rlfam.py --tight` (gun node from 3.5–5 kft, g_full_ata 20–25°, aim ±200 ft, cap 480–540): `rltt_dev` (seed
20261011, dev) and `rltt_val` (20261012, VALIDATION ONLY).

### 11.1 Candidates (ApexV20 base, `mk_r4.gen_v21b`)

| cand | change |
|---|---|
| w_bm15 | def_break_lag aim −1,500 |
| w_bm30 | def_break_lag aim −3,000 |
| w_ffbm15 | nose-low break (aim −1,500) only vs an attacker ≥ 60 kt faster, V20 break otherwise |
| w_ffbm30 | nose-low break (aim −3,000) only vs an attacker ≥ 60 kt faster |

### 11.2 Pre-registered selection rule (written 2026-10-10 15:30 KST, before any candidate result)

Base = ApexV20 (ecd20 rows, game-identical). Dev screens: lab battery (40), RL family `rlfam_dev` defense 60 dev
seeds (perch_dev20 + rldev40), tight family `rltt_dev` defense × perch_dev20, FINAL6 zoo pairs (`r2s6`, spent set).
1. Eligible: battery ≥ 117 with no W → L vs ApexV20; FINAL6 Δpoints/pair ≥ −0.02; rlfam_dev Δ ≥ 0; rltt_dev Δ > 0.
2. Pick the eligible candidate with the largest rlfam_dev + rltt_dev Δpoints/game. One candidate only.
3. Gate on unused data, paired vs ApexV20, both roles: FINAL8 (`r2final8` × `final8_20`) Δpoints/pair ≥ 0;
   `rltt_val` × `final8_20` Δpoints/pair ≥ 0; neutral_duel 620: wins lost ≤ wins gained + 2; battery ≥ 117.
4. Pass → ApexV21 = that candidate (upload, then check the real red_rl perch seeds). Fail or nothing eligible →
   ApexV20 stays the entry. The real-seed cells are reported but never used to select.

### 11.3 Gunnery candidates and combination rule (written 2026-10-10 16:30 KST, before any gunnery result)

FINAL7 defense losses of ApexV20 (83/800) cluster at 72–82 s in head-on gun passes after the reversal (u_examplelike
14/20 seeds, u_yoyo, u_press, early, u_leadturn). ecd20 vs u_examplelike_2 s1602878637, pass 2: ATA 1.2° at 4.7 kft,
`approach_lead5` (0.5 s lead) drags it to 13° at window entry — damage is scored on ATA to the target's CURRENT
position — while the plain-pure opponent holds 8–10°: 62.9 HP taken vs 44.4 dealt, dead at 79.1 s. Candidates
(`mk_r4.gen_v21c`, ApexV20 base): w_ap150 / w_ap135 (lead only when HCA < 150 / 135, otherwise press_always = pure,
g_full 20), w_lead2 (lead 0.2 s), w_nolead (no approach_lead5). No `mode: stable` (v21hs lost u_yoyo 18 → 9 W).

Dev screens (FINAL6 and FINAL7 are spent → dev): battery, FINAL6 r2s6 (400 pairs), FINAL7 subset r2final7 ×
final7_5 (200 pairs), RL family rlfam_dev × perch_dev20 both roles (240 pairs).
1. Eligible: battery ≥ 117 with no W → L vs ApexV20; RL family Δpoints/pair ≥ −0.02; FINAL6 + FINAL7-subset
   pooled Δpoints/pair > 0.
2. Gunnery winner = the eligible candidate with the largest pooled FINAL6 + FINAL7-subset Δpoints/pair.
3. Combination: break winner (11.2) and gunnery winner both present → V21 = both changes (one build), gated as in
   11.2 step 3 (FINAL8 + rltt_val + neutral 620 + battery). If it fails, one retry with the single winner whose dev Δ
   is larger, same gate. Only one winner → gate it alone. Nothing passes → ApexV20 stays.

**11.2 result — RL family 60 dev seeds, defense (720 games, paired vs ApexV20 = ecd20 556-164):** w_bm15 516-204
(−0.167), w_bm30 523-197 (−0.138), w_ffbm15 546-174 (−0.042), w_ffbm30 536-184 (−0.083) → condition rlfam_dev Δ ≥ 0
fails for every candidate: **no break winner**; the held lag break of ApexV20 stays. All four are identical to
ApexV20 on the lab battery (117). Survival in losses rises (30 → 39–43 s) but wins fall: the nose-low break delays
the kill without converting it.

**11.2 result, tight family `rltt_dev` × perch_dev20, defense (240 games, ApexV20 189-51):** w_bm15 211-29 (+0.275),
w_bm30 211-29 (+0.275), **w_ffbm15 216-24 (+0.338 [2-way +0.087, +0.637])**, w_ffbm30 213-27 (+0.300). The proxies
split: nose-low breaks lose vs the lazy-aim family (attacker ATA drifts to 10–15° during our break) and win vs the
tight-tracking one (and real red_rl held 4–7°). Rule 11.2 stands — no break winner from gen_v21b. FINAL6 step for
these four was skipped (user-approved stop of chain78 at 19:55; it could not change the outcome).

### 11.4 Live-aim discriminator (written 2026-10-10 19:55 KST, before any result)

`mk_r4.gen_v21d`: nose-low break (aim −1,500) only while an attacker ≥ 60 kt faster holds its nose within 6 / 8 /
10° of us (`foe_threat` aspect ≥ 174 / 172 / 170): w_tt6, w_tt8, w_tt10; ApexV20's break otherwise.
1. Eligible: battery ≥ 117 with no W → L vs ApexV20; rlfam_dev (60 seeds) Δ ≥ 0; rltt_dev Δ > 0; then FINAL6 r2s6
   Δpoints/pair ≥ −0.02 (run for the pick only).
2. Break winner = the eligible candidate with the largest rlfam_dev + rltt_dev Δpoints/game. If the pick fails the
   FINAL6 check, the next-largest is checked (at most once more).
3. The break winner enters the 11.3 step-3 combination with the gunnery winner (or is gated alone).

**Fallback check (chain79):** tight family `rltt_dev` × perch_dev20 defense — ApexV19 175-65 vs ApexV20 189-51
(V19 −0.175 pts/game, HP −14.3). ApexV20 beats V19 on both RL-grade proxies → it stays the fallback entry; the real
s296029404 loss is one geometry, not a trend.

**11.3 result (gunnery):** battery — w_ap150 / w_ap135 / w_nolead 111 (adaptive headon s284030679 and tactician
perch_defense s2198939071 W → L: the 0.5 s lead does pay in some geometries), w_lead2 117 (no W → L). w_lead2
FINAL6 −0.022 (def flips +6/−9), FINAL7 subset ±0.000 → pooled −0.015 pts/pair over 600 pairs: condition "> 0"
fails → **no gunnery winner**; approach_lead5 stays. chain80 / chain80b stopped early (user-approved, 21:30 and
00:12) once their remaining steps could not change the outcome.

**11.4 battery:** w_tt8 117 and w_tt10 117 (no game changed), w_tt6 111 (tactician headon + neutral W → L).
Tight family dev20 defense: w_tt8 209-31 (+0.250 [2-way +0.025, +0.537]), w_tt10 208-32 (+0.237), w_tt6 205-35.

**11.4 result — RL family 60 dev seeds, defense (720 games, ApexV20 556-164):** w_tt8 541-179 (−0.062 [2-way
−0.221, +0.108]), w_tt10 536-184 (−0.083), w_tt6 548-172 (−0.033). The first 20 seeds read +0.100 / +0.075 / +0.037;
the other 40 reversed it. Condition rlfam_dev Δ ≥ 0 fails for all three → **no break winner, no gunnery winner →
ApexV20 stays the Round-2 entry (rule 11.3 step 3).** FINAL8 and rltt_val stay unused for candidates (chain82a only
ran the ApexV20 base rows there).

Summary of the V21 search (2026-10-10/11): nose-low breaks trade wins between attacker types — better vs attackers
that keep their nose within ~8° through our break (tight family +0.20…+0.34 points/game), worse vs ones whose aim
drifts (−0.03…−0.17); gating by speed (foe_faster) or live aim (foe_threat 6–10°) did not separate them well enough.
Head-on approach without the 0.5 s lead loses 2 battery games; a 0.2 s lead is neutral. ApexV20 beats V19 on both
RL-grade proxies (tight family V19 175-65 vs V20 189-51).

Integrity note (Codex review 2026-10-11): chain81 started while chain80b / chain82a were active (its wait pattern
missed chain80b), so `mk_r4.py --all` and appends to r2_rlfam.jsonl overlapped for ~7 min. Checked afterwards: every
result file parses, every candidate has its full row count (720 per RL-family candidate), freshrows reports no
conflicting duplicates. Fixed at the root: candidates are now written atomically (`mk_r4.write_tree`, outputs
byte-identical), chain81/82b wait on every chain that writes the same files, chain82b runs the reserve sets only
after `zoocheck.py --base ecd20` passes, and mk_rlfam records gun_rng only for --tight (test_r2tools checks that
all four families regenerate byte for byte).

### 11.5 Head-on gun phase (written 2026-10-11 08:00 KST, before any result)

Trade losses on defense (u_examplelike / u_yoyo / u_press: both jets damaged, dead at 72–82 s) are decided in the
second head-on gun pass; in the window the plain-pure opponents hold 4–9° where gun_track (g_burst 1.0, track_ata
30) holds 10–13°. `mk_r4.gen_v21e`, ApexV20 base, a `gun_headon` node in front of gun_track only for passes
(is_head_on 120 inside 3,000 ft / 30°), approach untouched: h_g6 (g_burst 0.6), h_ta20 (track_ata 20), h_stab (pure
stable), h_gf35 (g_full_ata 35).
1. Eligible: `battcheck.py` PASS (≥ 117, no ApexV20 win lost) — candidates failing it are dropped before the other
   screens; RL family rlfam_dev × perch_dev20 both roles Δpoints/pair ≥ −0.02; FINAL6 r2s6 + FINAL7 subset pooled
   Δpoints/pair > 0.
2. Winner = the eligible candidate with the largest pooled FINAL6 + FINAL7-subset Δ.
3. Gate: `chain82b.ps1 -cand <winner>` — FINAL6 zoocheck, base completeness, FINAL8 + rltt_val + neutral 620 +
   battery, verdict by `gatecheck.py` (FINAL8 / rltt_val Δ ≥ 0, neutral lost ≤ gained + 2, battery). PASS → ApexV21
   upload candidate; FAIL → ApexV20 stays. No other candidate goes to the reserve sets.

**11.5 result:** battery — h_g6 117, h_ta20 117 (no ApexV20 win lost), h_stab 108 (3 W → L), h_gf35 114 (tactician
perch_defense W → L). FINAL6 400 pairs: h_g6 +0.015 [+0.000, +0.045] (def flips +2/−0), h_ta20 ±0.000 (+2/−2).
FINAL7 subset 200 pairs: both +0.030 (+2/−0). Pooled: **h_g6 +0.020**, h_ta20 +0.010. RL family dev20 both roles:
h_g6 −0.012 (one def flip, ≥ −0.02 ✔), h_ta20 ±0.000. → **winner h_g6** (gun_headon: pure, g_burst 0.6, inside 3,000 ft
on head-on passes) → gate `chain82b.ps1 -cand h_g6`. Expected effect is small (+4/−1 flips in 840 dev pairs).

**11.5 gate (`chain82b.ps1 -cand h_g6`, 2026-10-11 10:49–12:10, reserve sets used once):** FINAL6 zoocheck +0.015 ✔;
base rows complete ✔; FINAL8 (800 pairs) −0.004 [−0.022, +0.011], def flips +1/−2 ✘; rltt_val (240 pairs) ±0.000
(identical) ✔; neutral_duel 620: wins gained 0, lost 11 ✘; battery 117 ✔ → **GATE FAIL — ApexV20 stays the Round-2
entry.** The lighter head-on gun pull costs neutral merges.

ApexV20 on the fresh FINAL8 (never tuned on): 5.314 points/pair, offense 800-0 (median kill 20.6 s), defense
617-99-84X (84 no-contacts: bugout 44, runner 40), live pairs 796-4; tight validation family 5.037 points/pair,
offense 240-0, defense 163-77.

**Status 2026-10-11 12:15: V21 search closed. Entry = ApexV20 (my_agents/SUBMIT_apex_v20.yaml, uploaded 10-10, battery
passed). FINAL8 is now spent.**

Tooling (Codex review 2026-10-11): batteries now run through `lab/r2_tools/battery.py`, which stamps the agent /
opponent / cells hashes and the environment fingerprint next to the arena.py result; `battcheck.py` accepts a result
only if that stamp still matches, its games are exactly the 40 battery cells, and it recomputes the points. ApexV20's
base battery was re-run stamped: 117 39-0-1 HP +68.7 (identical). The h_g6 gate verdict above predates the stamp; it
failed on FINAL8 and neutral regardless. Chains 81-83 and 82a/82b share one lab mutex (one writer of lab/results).

## 12. Defense no-contacts vs bugout attackers (written 2026-10-11 21:50 KST, before any candidate result)

FINAL8 ApexV20 defense non-wins include 84 no-contacts (double loss, 0 points): 40 vs pure runners (unreachable) and
**44 vs `bugout` attackers** (u_leadturn_3 17/20, u_lagenergy_2 10/20, u_examplelike_1 10/20, u_leadturn_1 7/20).
A bugout extends while our nose is within 60° (aspect 120) or 45° (135) of it and range > 2.7–4.5 kft, so after
our 16-kft reversal it runs, and `rd_chase` sits 7–9 kft behind at an equal ~770 KCAS for the rest of the game
(u_leadturn_1 s448587364: reversal pass reached 3.9 kft at ATA 20°, then 235 s of chase). Any damage turns the
timeout into an HP-lead result, so one hit converts X (0 points) to W (3).

Candidates (`mk_r4.gen_v21f`, ApexV20 base): bait turn = committed `extend` for 3 / 6 / 10 s (bt3 / bt6 / bt10,
re-entry blocked 25 s) in front of `rd_chase`, only while behind_foe 60, range > 6 kft, closing < 50 fps, the foe at
most 30 kt slower and we are above fighting speed (a chase that cannot close). Single-game check s448587364: bt10's
turn reached ATA 83°, the bugout's base tree turned back in, the second chase closed 10 → 3.1 kft by 300 s (still X).
Added 21:58, before any screen result: `gen_v21g` bl10 / bz10 = bt10 with the extend aimed −1,000 ft / 0 (bt10's turn
climbed +33°, 700 → 460 kt). Single-game check s448587364: bl10 W 172.6 s (no damage taken; the turn still climbed),
bz10 X. bl10 / bz10 enter the same screens and rules as bt3 / bt6 / bt10.

**bugoutX8 (22:19):** bt3 6 W / 2 L / 36 X, bt6 20 / 11 / 13, **bt10 25 / 11 / 8** (HP +26.1/game; ApexV20 0 W).
Every L (11 for bt6 and bt10) is our own hard-deck crash at 73–84 s: the bait fired right after the reversal pass,
low and slow (u_lagenergy_2 s438960009: 5.6 kft, 385 kt, the attacker pulling out of its deck guard faster than us)
and the extend rolled nose-down through −81°; recover_hard_deck took over at 3.8 kft, too late. Added 22:25 (before
any result): `gen_v21h` bf10 / bf15 / bf10s = bait only above 550 / 550 / 600 KCAS and with altitude predicted 5 s
ahead above 5,000 ft (the fruitless chase runs at 600–770 KCAS), extend 10 / 15 / 10 s. Same screens and rules.
A bt10 eligibility chain (chain85) started 22:21 stopped at its first step (a concurrent `mk_r4 --all` race) before
producing any result.

**bugoutX8 final (23:14, 352 rows, all parse, 44 per candidate):** bt3 6 W / 2 L / 36 X; bt6 20 / 11 / 13; bt10 25 / 11 /
8; bl10 29 / 12 / 3; bz10 = bt10 game for game; bf10 27 / 1 / 16 (HP +58.5); **bf15 35 / 1 / 8 (HP +74.5)**; bf10s
29 / 0 / 15. The speed / altitude gate removes the deck crashes. Rule step 2: bf15 has the most wins, so it is the
winner if eligible → `chain85.ps1 -cand bf15` (eligibility, then FINAL9 once the ApexV20 base rows are complete);
`go_bf15.txt` written with it, since the chain only reaches FINAL9 after bf15 passes every eligibility check.

Dev screens (spent sets): `lab/cells/bugoutX8.txt` (the 44 FINAL8 bugout no-contacts), battery, FINAL6 r2s6 (400
pairs, both roles), RL family rlfam_dev × perch_dev20 both roles (240 pairs).
1. Eligible: `battcheck.py` PASS (≥ 117, no ApexV20 win lost); bugoutX8 converts ≥ 5 of 44 to W; FINAL6 r2s6
   Δpoints/pair ≥ 0; RL family Δpoints/pair ≥ −0.02.
2. Winner = the eligible candidate with the most bugoutX8 wins (tie: larger FINAL6 Δ). One candidate only.
3. Gate on the fresh **FINAL9** (`unseen9` seed 20261090, `r2final9` 20261091, `final9_20` Random(20261092),
   generated 21:50, never run), paired vs ApexV20, both roles: Δpoints/pair ≥ 0 and offense wins lost ≤ 1;
   neutral_duel 620: wins lost ≤ wins gained + 2; battery ≥ 117 (battcheck PASS).
4. Pass → ApexV21 upload candidate (deadline 10-12 10:00 KST; upload is the user's action). Fail or nothing eligible
   → ApexV20 stays the entry.

**Section-12 result (chain85, finished before 06:38 2026-10-12):** eligibility PASS — battery 117, no ApexV20 win lost;
FINAL6 r2s6 +0.135 pts/pair (400 pairs); RL family dev20 ±0.000 (240 pairs, offense wins lost 0). **GATE FAIL on
FINAL9** (800 pairs, paired vs ApexV20): −0.008 pts/pair (rule ≥ 0); offense identical (799-1 both); neutral_duel 620
identical (gained 0 / lost 0); battery 117. Defense V20 652-78-1D-69X → bf15 650-133-1D-16X: **53 runner no-contacts
became our own hard-deck losses** (zoo_runner_1 20, _4 18, _2 15 — 0 points either way, but −100 HP each), runner_3
1 W→L; bugout/extre X→W +5, W→X 4, W→L 1. FINAL9's bugouts rarely produced V20 no-contacts, so the lever had little
to convert, and the bait's 15-s extend while chasing descending runners at 700+ kt still ends in the deck (the 5-s
altitude look-ahead gate at bait start does not cover the whole commit). **ApexV20 stays the Round-2 entry.**
FINAL9 is spent. Lesson: a bait / break-off must keep altitude for its whole duration (or not commit), and runners
must be in the screen set, not only in the gate.
