# Search audit 11-25 (user 11-25: "the search has plateaued ... change the investigation strategy")

Incumbent stays `cmb1_a5rl7` (frozen copy `my_agents/_checkpoints/cmb1_a5rl7.yaml`, sha256 8564601e...bd90).
Fallback `os1f_xp19` (`my_agents/_checkpoints/os1f_xp19.yaml`). All numbers are measured; sources in brackets.

## 1. Failed lines: what each rules out

| line | scenario / lever | result | rules out | still uncertain | shared cause |
|---|---|---|---|---|---|
| BFA | bf pass-1 lateral drift under stable `ho_pure` | probe: no qualifier; real strong aimers < 2 deg 0 / 12 | a drift fix inside `ho_pure` that lab foes reward | the real approach geometry (never in the lab) | A |
| BFB / BFB2 | bf head-on regulate twin when out-aimed | DEV +0.031 / g, VAL -0.003 [-0.070, +0.070] | an effect > ~0.07 pts / g | anything below the MDE | D |
| BFHS | stable head-on only when aligned | FAIL | this condition split | - | A |
| AIM1 | bf pass-1 aim-law search (R1 / R2) | DEV n 200: -0.10 .. -0.22 / g; mechanism check: window ATA 6.3 -> 7.5-8.5 deg | the R2 leads (R2 edge = selection noise) | laws scored against real approach paths | A, D |
| HG | head-on gun-window soft law | all 4 variants worse, monotone in the aim offset | softer AND (11-18) harder gun window | - | - |
| PX | precise-aimer proxy, turn-in aim 0 / -500 | aim 0 window 3.4 deg, HPd20 +15.1 vs base | a nose-on turn-in being better in the lab | the real case (lab mirror already ~2 deg) | A |
| P3 / P4 / P4b | bf pass-2 plateau, post-pass-1 turn-around | DEV none qualifies; broad dEnd -2.35 | the pass-2 levers left on top of `p2_regld7` | - | - |
| P2B / PL | b2b pass-2 lead twin | twin fires ~1.5 s on fresh seeds; closed | that twin (never fires) | the pass-2 law itself (B2C) | C |
| RX / RX2 | neutral off-nose recovery | DEV FAIL, latch fires in won fights | that trigger | - | C |
| SL | b2b slant route | killed in all 3 cells | the slant | - | - |
| PD / PD2 | perch defence press-low twins | DEV none qualifies; deckL 0 -> 2 | these twins | - | E |
| PDT / PDT2 / PDT3 | perch-defence deck trap | PDT3 pdq_03 +0.206 net-positive flips, closed by dn <= 1 | nothing about the sign of the effect | real size (PDT3b running) | B, E |
| PAT / PAT2 / PAT3 / FAX-p | perch-attack deck trap | +11 .. +15 net flips each, CI > 0 on design cells, closed by dn <= 1 (PAT2 by gate CI lower) | very little: the rule, not the effect, closed them | real size (PAT4 GATE running) | B, E |
| FX2p | pdef mild-sink gate | +20 / -6, dpts +0.263, deckL 5 -> 8 | the version that adds deck crashes | - | E |
| DX | deck recovery with the foe behind (extend wrap) | crash at 24.5 s vs 31.8 s base | extending in a 600 kcas dive | - | E |
| q11-q13, OS4 / OS6, ho_skip, fgg | various | rows identical to base (edit never fired) | nothing | everything | C |

Shared causes:

- **A. Proxy gap (butterfly pass 1).** Real pass 1 (44 real games): our entry ATA median 7.2 deg (never < 2),
  foe 1.6 deg (52 % < 2). Lab vs sa1 / mirror: ours 3.1-3.5 deg, lab foes 9-10 deg. Every bf pass-1 line was scored
  against foes that aim worse than us, from an approach that real foes do not fly. The lab cannot see the problem.
  Butterfly is 0.981 of the 1.702 points cmb1 loses per pairing (FINAL).
- **B. Decision rule vs score.** The strict screen rule `dn <= 1` closed five perch lines with net +11..+15 flips.
  For +20 / -6 the sign test gives p ~ 0.009. A rule that counts down-flips instead of points rejects changes that
  fire often, and favours changes that rarely fire.
- **C. Edits that never reached the engine.** Seven edits had rows identical to base. Now checked before any
  screen with `lab/r2_tools/firecheck.py` (first divergent tick, ticks in new nodes).
- **D. Selection noise.** Multi-variant screens on ~80-200 games picked leads that did not hold up (AIM1 R2, BFB
  DEV -> VAL). Butterfly paired noise (FINAL rows, n 208): sd 1.05 points / game, flip share 0.13, so the 80 %
  MDE at n 208 is 0.81 points / pairing. A real +0.2 needs about 3,400 bf games.
- **E. Deck-crash residual.** In a 600 kcas vertical dive with the foe passing behind, the base bottoms out at
  1,031 ft (31 ft margin). Every tree is marginal there, so perch changes trade a few deck crashes against
  their gains.

## 2. Does a config change reach the engine?

- `firecheck.py` on the 16 b2b design cells (scratchpad fire_b2c_*.txt):
  - `b2c_la7` diverges on 12 / 16 cells, median 12.4 s (pass 1, not only pass 2 as intended).
  - `b2c_gs` fires `gun_stable2` on 8 / 16, median 30.8 s (pass 2).
  - `b2c_td1` diverges at 1.2 s on 6 / 6 cell-0 cells and 0 / 10 others (built for c0 only).
- **Playback bench** (`lab/r2_tools/playback.py`): our tree flies closed loop against the foe's RECORDED real path.
  - `os1f_xp19` vs the real 11-24 GH_StR butterfly s3483118924 reproduces our real flight with no divergence
    > 50 ft / 3 kt over 20 s.
  - It also reproduces the pass-1 damage exactly: lost 69.8, dealt 54.4, entry ATA 9.0 / 0.8.
  - So the local engine = the server engine on this file, and the bench measures our law against the real approach.
  - Bugs fixed while building it:
    - Match drives opponents via `step_physics()` at 120 Hz;
    - server ACMI colors are Grey / Orange, so side is taken from the IC;
    - server CAS is m/s;
    - server ACMI is 30 Hz, so both sides are read on a 0.1 s grid.

## 3. Evaluation audit

- **Representativeness (real games, bench-checked, since 11-14).**

  | scenario | real record | where real points go | lab says |
  |---|---|---|---|
  | butterfly (32 unique) | 15-0-17 | pass 1 even (~60 / 55 HP, our window 7.2 vs 1.6 deg); pass 2 decides (ours 12-21 vs foe 7-12 deg in the L) | lab foes aim worse than us at pass 1 (A) |
  | butterfly, cmb1 only (8, 11-24 22:xx) | 6-0-2 | pass-2 ATA 1.3-7.1 deg: the P2 part works in real games (os1f-era 4-0-8 vs the same two teams) | FINAL +0.42 / pairing bf |
  | back_to_back (300) | 254-3-43 | pass 1 is OURS in every cell (window 4.5-5.7 vs 11.5-19.0 deg); L = strong aimers winning pass 2, or long low-slow fights | c0 hot spot; real agrees on pass 2 only |
  | perch attack / defence (127) | 52-2-10 / 41-7-15 | every L is health_zero; no real deck crash | deck crashes are the lab residual (E) |

  The bf pass-1 gap is the main lab / real mismatch the lab cannot see. The perch deck-trap work fixes a lab-only
  pattern.
- **Noise.** See D. Bf effects of 0.1-0.3 points / pairing are below the MDE of every single-line gate run so far.
  A gate can only confirm such a change when it fires on a known subset (paired, so identical games add no
  variance) or when n is in the thousands.
- **Gate alignment.** Pairing = 16 games: neutral 4, perch 2 attack + 2 defence, butterfly 4, b2b 4. dpts per
  game x 4 = points per pairing for every scenario except perch attack / defence (x 2 each). Decision gates stay
  as registered: dpts >= 0, CI lower > -0.03, identity cells, battery >= 117, untouched FINAL. Only the design-data
  screen rule changed (PAT4 / PDT3b: lead = up - dn >= 5, deck_c <= deck_b, dHP >= 0). The decisions keep using the
  untouched cells.

## 4. Ranked hypotheses

| rank | hypothesis | evidence | impact ceiling | cost | status |
|---|---|---|---|---|---|
| 1 | **H1 P1B**: butterfly pass-1 azimuth. The stable law (level-priority roll) nulls the turn-in azimuth too slowly; we enter the window 7.2 deg off vs the foe's 1.6. | 44 real games: window az 7.8 vs 2.1 deg, el 2.5 vs 3.4; 3 s before entry still 17-26 deg off at ~7 kft; pass-1 HP 61 lost / 57 dealt. Lab cannot see it (A). | bf = 0.98 of 1.70 points lost / pairing; pass-1 HP also feeds the 2nd tiebreak and the finals HP tie rule | bench ~16 s / game (32 unique real games), then a lab non-inferiority gate | bench screen + holdout PASS: hand-off 9 kft + no stable; window 8.2 -> 2.8 deg design, 8.2 -> 3.2 holdout, dealt +14.6 / +20.0; scoped to pass 1 (`p1_h9np`, bench-identical); closed-loop DEV running |
| 2 | **H2 B2C**: b2b c0 pass-2 law (`la7` / `gs` / `td1`). | lab loss map: c0 14-21 % loss; FINAL b2b 0.43 points / pairing. Firecheck: all three edits fire. Real b2b since 11-19: 21-0-3 (all 3 losses vs one foe, 11-19) = thin. | <= 0.43 points / pairing | lab screens at the bf-level MDE problem (D); ~3-4 h / round | `gs` bench CLOSED (pass-2 ATA 10.0 -> 9.0, dealt +1.6; bimodal); `la7` / `td1` alter the real-good b2b pass 1 -> low prior, deferred |
| 3 | **H3 perch deck-trap** (PAT4 / PDT3b). | design screens +11..+15 net flips; PAT4 DEV PASS +0.158 / g [+0.047, +0.273]. | perch attack 0.06 + pdef 0.17 points / pairing (FINAL) | already running (gates on untouched cells) | PAT4 `pat4_la10` PASS DEV / GATE / FINAL (FINAL F2 +0.000, F1 +0.029 / g); PDT3b DEV running; real record has no perch deck crash, so real value small |

H3 keeps running because its cost is already paid and its decisions use untouched cells. H1 runs now. H2
waits for an H1 verdict, so the two butterfly / b2b lines do not compete for CPU with the perch gates.

## 5. Addendum 11-26 05:10 (outcomes and one process error)

- H1 P1B: passed DEV / GATE / FINAL (FINAL n 540 +0.156 / g). On all 1,052 untouched post-fix bf rows it is +0.054
  [-0.023, +0.129], and it is negative on every fresh generic pool (fin3 / fin4 / fin5, about -0.09). It is kept on
  its rule; this is the main risk in the recommendation. The P9E repair attempt (restoring the post-merge turn-back)
  failed DEV.
- H3: PAT4 is in the build. PDT3b failed DEV.
- New line: NX2, the neutral late low stalemate. A mild-sink deck guard held us +500 ft over a level foe.
  - `nx2_b100` (aim 0 only when the foe is level) passed lab non-inferiority, a +0.152 / g gain on the fresh low
    families (X 16 -> 4), and the real-path bench (5 / 5 real stalemate files -> W).
  - Merged with fz_p1pat as `fz_p1patnx` (identity 166 / 166, battery 120).
- Process error, cause E (proxy and set design): the first NX2 DEV low set (a17 / a19) had 0 / 128 base non-W, so
  "dpts > 0" could not pass. I registered the low set without checking base headroom.
  - Rule from now on: before registering a "gain" set, check the base's non-W rate on its family. That check uses base
    rows only and fixes no candidate row. If the non-W rate is ~0, the set is a harm check and its rule is
    non-inferiority.
  - The NX2R re-registration made that switch openly, and the later untouched low sets (a20 / a21) did show a gain.

## §6 addendum (11-26 08:58): the P1B neutral leak and the FINAL3 correction
- What happened: FINAL3 scored fz_p1patnx's neutral rows as "the NX2 part" (+0.087 / pairing) on the assumption
  that the mode latch makes each scenario fly exactly one owner's subtree. The MERGE3 identity check found 7 neutral
  cells where fz_p1patnx != the NX2 owner; a leak probe showed P1B's butterfly subtree (child 4) changes those neutral
  games (the bfly_mode latch can fire in some neutral starts). Earlier P1B identity checks (216 / 216) missed it
  because the leak is seed-dependent.
- Cause E (proxy / design): identity was checked on a sample of cells, not on the cells the FINAL actually scored.
- Correction (registered before its games): FINAL3-N replayed fz_patnx and nx2_b100 on the same 416 neutral and 208
  perch-attack cells. Pure NX2 part = 0.000; fz_patnx = -0.029 (one PAT4 deck crash) -> FAILS. The +0.087 was the leak.
- Rule from now on: when a FINAL scores a merged tree's scenario as one line's part, the identity of that scenario
  vs the line's own tree is checked on ALL of the FINAL's cells of that scenario (cheap: one extra tree), not a sample.
  P1L's registered FINAL includes a neutral identity check on all 416 f3_neu cells for this reason.
