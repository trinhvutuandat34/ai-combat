# R3 plan - neutral_duel with a widening gun cone (2026-10-13, rule corrected 2026-10-14)

**SUPERSEDED 2026-10-19 (notice 2026-10-19-r3-butterfly, SDK v3.10.0 RULEBOOK §3/§4/§6):** R3 is scenario
`butterfly` (side by side, gap 6,000-12,000 ft, both 45 deg outward = ATA 135 deg, 15,000-20,000 ft, 420-450 KCAS,
mirror-symmetric, 4 seeds per pairing). Gun WEZ: < 2 and < 10 deg tiers open from 0 s, < 20 deg from 60 s, < 30 deg
(12.5 HP/s) from 180 s - built into the engine (`scenarios.wez_profile`), no lab hook needed. New condition
`elapsed {min_s}` makes phase-gated trees legal. Deadline 2026-10-28 20:00 KST; live QF 2026-10-29 10:10 (3 seeds,
all played). Everything below used neutral_duel + the old 5/10/15 rule: geometry and WEZ are both wrong for R3, keep
only as hints.

**Organiser notice (2026-10-14, 예선 3라운드 매치 시나리오 안내):** `neutral_duel`; ATA limit (half angle from our nose
axis, any direction) 5 deg for 0-1 min, 10 deg for 1:00-2:30, 15 deg for 2:30-5:00 (cone apex 10/20/30 deg; the
current WEZ is ATA 30 = apex 60). Range 500-3,000 ft and rates unchanged: < 2 deg 50 HP/s, 2-10 deg 37.5, 10-15 deg 25,
zero outside the limit of the moment. The official SDK with the new WEZ comes later; until then local games use the
current WEZ. The notice says trees cannot tell the phase from conditions and asks for trees that work in all three
phases (see "Time awareness" below - the commit timer is built from documented nodes, but its use contradicts the
notice's premise: ASK THE ORGANISER before shipping a phase-gated tree).
Judging and league format as rulebook 3/5/8 (4 seeds per pairing, sides alternating, W3/D1/L0 -> HP diff -> kills).
SDK v3.9.1 RULEBOOK (2026-10-09): the live stage is a single-elimination bracket and a neutral_duel game there is
BEST OF 3 different seeds (2 wins), so seed-robustness matters more than single-seed luck; stage screening shows both
teams' designs.

**CORRECTION:** everything below dated 2026-10-13 ran with the cone APEX angles as ATA limits ("60:10,150:20,300:30",
twice too wide). Those rows (lab/results/r3_dev.jsonl, r3_val.jsonl) are kept apart by the fingerprint; re-run every
baseline and screen under "60:5,150:10,300:15" (chain93-97 updated; results now go to lab/results/r3o_*.jsonl)
before deciding anything.

## Official-rule baseline (2026-10-15, SDK v3.9.1, lab/results/r3o_dev.jsonl, cone 60:5,150:10,300:15)
ApexV20 vs lab/archetypes/r3_base.txt (117 trees) x 4 real R1 seeds x both sides: 700-0-39-197X (74.8 % W, 2.244
pts/game, HP +63.7). Kills by phase 5 / 219 / 330 (0-60 / 60-150 / 150-300 s), deaths 0 / 5 / 7. NO-CONTACT (double
loss) is now the main failure: 21 % of games. Groups: STRONG lineage 27/64, STRONG_P1 7/24, UNSEEN 88/144,
RF_PRESS_BREAK 16/32, R3PRECISE_AB_CAP 6/16; RED/DIVE/LOW ~100 %.
No-contact anatomy (24 sampled games re-run with the pass scanner, lab/results/r3o_xscan.jsonl): ~7 passes per
game (mostly head-on); our min ATA per pass median 22 deg (10 % <= 12.8), theirs 56 deg; 21 of 168 passes missed the
limit of the moment by < 5 deg; time share 33 % altitude recovery (fights sink to the deck), 36 % offensive.
Screen (chain100, phase-agnostic only): r3_hs, r3_ap, r3_hsap, r3_nold, r3_oc0 vs r3o_scr (100 trees) x 4 seeds,
sides alternating.

Screen result (400 paired cells each, d points/game vs V20 [90 % CI], wins +/-, no-contacts; V20 ~97 per 400):
r3_oc0 (one_circle_slow aim +700 -> 0) +0.128 [+0.007, +0.255] +25/-8, X 84; r3_hsap +0.113 [-0.022, +0.263]
+42/-27, X 99 (losses 19 -> 8); r3_ap +0.060 +28/-20; r3_hs +0.037 +15/-10; r3_nold +0.022 +22/-19. The 5 %-per-
group rule cannot be applied to 8-game groups (one flip = 12.5 %) - judge it on the attack-style / family level.
chain101: combos r3_c1 (oc0 + hsap), r3_c2 (oc0 + ap) on the screen ladder, then VALIDATION of V20 / r3_oc0 / r3_c1 /
r3_c2 on r3_val.txt x r3_val4 (fresh), alternating sides -> lab/results/r3o_val.jsonl. Release gate afterwards (one
shot): rf_test + r3f_test adapted + unseen10 + strong x r3_test8, plus standard-rule neutral 620 and battery.

## Lab rule
`lab/wezsched.py` wraps the engine's per-tick damage call (`aircombat.engine.match._wez_damage`, called twice per
120 Hz tick) and zeroes hits outside the cone of the moment. `AICOMBAT_WEZ_SCHEDULE="60:5,150:10,300:15"` (official) turns it
on for `lab/league.py` and enters the run fingerprint (rows under different rules never mix; unset = official engine,
old fingerprints unchanged). Verified on V20 vs red_basic s137392283: red's 18-25 deg hits before 60 s vanish, our
16-18 deg hit at 78.8 s (20 deg phase) counts. Change the string when the official rule appears.

## Time awareness in the DSL
There is no clock condition, but `commit {duration_s: T, cooldown_s: 1000, child: <action>}` succeeds from its first
tick for T s and then fails for the rest of the game; inside a sequence its command is overwritten by the sequence's
own action. Verified: branches switched at exactly 60.0 s. Timers are per node instance (same-name commits do NOT share
state) and start at first evaluation, so the gate must be evaluated on the first tick: mk_r4.phased() puts
`sequence[commit T, selector(<edited copy of the tree>)]` at the top of the selector, followed by the normal tree.

## Evaluation (avoid overfitting)
| set | content | use |
|---|---|---|
| r3_dev | rf_dev (36 replay-informed style trees) + unseen (18 R1-era styles) + perch.txt (31 examples / reds / archetypes) + lineage (V15, V20, BlackMamba baseline) = 88 | screens, x lab/seeds/r3_dev6.txt (4 real R1 seeds + 2), both sides |
| r3_val | rf_val + unseen2 + r2final2 bases + lineage, fresh seeds | validation of screen winners only |
| r3_test | rf_test + unseen11 (fresh) + zoo, fresh seeds | one-shot release gate |

### Baseline and screen A (lab/results/r3_dev.jsonl, cone 60:10,150:20,300:30)
ApexV20 vs r3_dev (88 trees x 6 seeds x 2 sides): 975-0-34-21X (94.7 % W), kills by phase 126/608/198 (0-60/60-150/
150-300 s), deaths 2/15/12. The ladder is easy (R1 real field: 77 %); the hard groups are the R3-adapted lineage
(v14/v15/v20_precise: V20 wins 14/24 - all decided at ~90 s or later) and a few rf trees (rf_33, rf_36: they survive
by extending / zooming, then win low fights where our deck guard interrupts attacks).
Screen A (89 trees x 4 real R1 seeds x 2 sides, paired vs V20): r3_p1hs (stable straight head-on approach t < 60 s)
+0.051 pts/game [-0.008, +0.122], wins +17/-5; r3_hs (whole game) +0.029, +15/-8; r3_p1ap (no approach lead
t < 60 s) +0.025, +15/-9; r3_p1hsg (+ stable gun window) -0.059, +17/-31 (rejected: stable gun mode loses fights).
Validation of r3_p1hs / r3_hs: chain96 (r3_val x r3_val4). Screen B: chain97 (r3_p1oc, r3_p1ld, r3_p12hs).

### STATUS 2026-10-14 ~06:00 - stopped by the user (all jobs killed, files intact)
- Validation (lab/results/r3_val.jsonl) PARTIAL: base complete (712); r3_p1hs 663/712 cells: +0.018 pts/game
  [-0.037, +0.087], wins +11/-7, worst group RF_AB_FULL_ZOOM -12.5 % (8 games) - positive but NOT confirmed;
  r3_hs 0 rows. Resume: `lab/r2_tools/chain96.ps1` (league.py skips finished games).
- Screen B (chain97: r3_p1oc, r3_p1ld, r3_p12hs) not started; candidates built (mk_r4.gen_r3b).
- Not yet done for any R3 release: standard-rule neutral_duel check (rule may change), training-centre battery,
  rf_test/r3f_test + r3_test8 one-shot gate, Codex review + commit.
- Next ideas: phase-2 (20 deg) knobs (most kills/deaths happen 60-150 s), deck-guard interruptions of low attacks,
  a harder neutral ladder (lab ladders are far easier than the real field).

Opponents in R3 will adapt to the cone too (precise / stable nose-on gunnery), so the ladders keep the stable-mode
head-on styles and are scored per group; a candidate must not lose any group by more than 5 % of its games.
Release also needs: standard-rule neutral_duel no worse (in case the cone rule is dropped), training-centre battery
>= 111.
