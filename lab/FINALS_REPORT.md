# Finals build report

The full log is in `lab/FINALS_PLAN.md`. These paired lab matches use the same opponents, seeds and sides for both builds.

## Validated build for November 29

Use `my_agents/_checkpoints/osfinal.yaml` with agent name `osfinal`. The fallback is
`my_agents/_checkpoints/osp7b2.yaml`. OSFINAL carries the independently gated OSB2 back-to-back approach change.
OSP2 had no held-out winner. Its lead went from 250 to 246 wins across 252 paired starts, with −0.048 points per
game (95% opponent-bootstrap interval [−0.105, 0.000]) and −2.0 mean HP margin.

| Untouched final role | Paired starts | osp7b2 W–D–L | osfinal W–D–L | Points gained |
|---|---:|---:|---:|---:|
| Neutral | 64 | 63–0–1 | 63–0–1 | 0 |
| Perch attack | 32 | 32–0–0 | 32–0–0 | 0 |
| Perch defence | 32 | 29–0–3 | 29–0–3 | 0 |
| Butterfly | 64 | 59–0–5 | 59–0–5 | 0 |
| Back-to-back | 64 | 61–0–3 | 62–0–2 | +3 |
| **Total** | **256** | **244–0–12** | **245–0–11** | **+3** |

The final scored 732 to 735 points, or +0.188 per 16-game pairing (95% opponent-bootstrap interval
[0.000, +0.563]). Mean HP margin rose from +82.536 to +82.842. Kill wins rose from 231 to 233.
Across 231 matched kill wins, osfinal took 0.96 seconds longer on average. Each build had one hard-deck loss.
Integration matched 91 reference results and the battery scored 120/120. The later 256-start confirmation tied
752–752 with +0.153 HP margin for osfinal. Its child process exceeded the original 45-minute budget before the
complete rows were scored, so it is supplemental evidence. The untouched final is the release decision.

| Checkpoint | SHA256 |
|---|---|
| `osfinal.yaml` | `5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17` |
| `osp7b2.yaml` | `62a417cc1ea9d87f82338d765cad165273c9d533dffb0a3ae963ea7ae0f19719` |

The frozen comparison is recorded in `lab/results/osfinal_final_summary.json`, with raw rows in
`lab/results/osfinal_final.jsonl` and supplemental results in `lab/results/final2_summary.json`.
Re-score with `.venv/Scripts/python.exe lab/r2_tools/osfinal_eval.py score` using the recorded experiment inputs.

### OSE perch-defence screen completed November 29

OSE ran 320 games without errors. Each of three isolated variants and osfinal played the same 80 red perch-defence
starts. All three variants exceeded the incumbent's hard-deck loss count. The closest variant, `osef01`, added one
net win and +3.3 mean HP margin, but its prespecified fitness was +0.047 against a +0.050 minimum.

| Arm | Wins out of 80 | Points per game vs osfinal | Mean HP margin vs osfinal | Hard-deck losses |
|---|---:|---:|---:|---:|
| `osfinal` | 59 | 0 | 0 | 3 |
| `osef01` | 60 | +0.0375 | +3.3 | 4 |
| `osef02` | 59 | 0.000 | +2.6 | 6 |
| `osef03` | 57 | −0.075 | −2.2 | 7 |

The registered screen rejected all three arms before validation. The frozen validation and final pools remain
unused. See `lab/results/ose_r1.txt` and `lab/results/ose_r1_scores.json` for the paired results and uncertainty.

### Cross-panel loss audit before submission

Across the untouched final, supplemental confirmation and November 29 diagnostic panel, butterfly produced 10
non-wins in 128 starts (8 losses and 2 draws). Back-to-back produced 10 in 320 starts, perch 4 in 160 starts,
and neutral 1 in 128 starts. These panels have different scenario weights and purposes. The counts guide diagnosis
without pooling them into a promotion score. Butterfly had a non-win in every panel and the highest non-win rate.
Seven of its eight losses ended at zero HP and one was a hard-deck loss. Use the diagnostic cases to investigate
whether repeated butterfly losses have a shared cause before constructing another candidate. Keep the two recorded
validation panels out of candidate selection.

## Validated recommendation on November 28

The merged `osp7b2` passed the registered release gate. It combines the wider back-to-back tracking gate (30° to 40°)
with the perch-attack `press_always` aim offset (+500 ft). The unchanged `blo_15` is the fallback.

| Role | Paired starts | blo_15 W–D–L | osp7b2 W–D–L | Points gained | Mean HP difference gain |
|---|---:|---:|---:|---:|---:|
| Neutral | 64 | 63–0–1 | 63–0–1 | 0 | 0.00 |
| Perch attack | 32 | 31–0–1 | 32–0–0 | +3 | +3.24 |
| Perch defence | 32 | 25–0–7 | 25–0–7 | 0 | 0.00 |
| Butterfly | 64 | 57–1–6 | 57–1–6 | 0 | 0.00 |
| Back-to-back | 64 | 62–0–2 | 62–0–2 | 0 | +0.91 |
| **Total** | **256** | **238–1–17** | **239–1–16** | **+3** | **+0.63** |

- The untouched final ran 512 games across 16 new opponents in four families. Each arm played 16 games per opponent
  under SDK v3.13.0, engine d925627b and fingerprint c7f2f552dbe1c590. Each symmetric scenario covered both colours,
  perch used both roles on each seed, and each back-to-back energy cell had eight paired starts on each side.
  All 512 rows had matching provenance and completed successfully.
- League points rose from **715 to 718**. The gain was +0.188 points per 16-game pairing
  (95% opponent-bootstrap interval [0.000, +0.563]). Mean HP difference rose from +70.69 to +71.33
  (gain interval [−0.002, +1.546] HP/game), and kill wins rose from 223 to 226. Each arm recorded two
  hard-deck losses and zero no-contact outcomes.
- One perch-attack loss became a kill win against `adv_04` on seed 2775723054. The incumbent lost at 63.94 s,
  with 0.0 HP versus 55.6. `osp7b2` won at 17.06 s with 100 HP. This was the only points change, so the
  estimated gain rests on one opponent. All 160 neutral, butterfly and perch-defence starts matched exactly.
- Among the 222 starts with a kill win for both builds, `osp7b2` was 0.77 s faster on average. Back-to-back
  kills averaged 0.97 s slower overall and 2.19 s slower on blue. On a second perch-attack seed against
  `adv_04` (3357272732), a 75.36 s kill became a 300 s HP win. The 7 perch-defence and 6 butterfly losses
  persist in this pool.
- The integration check reproduced all 54 saved component results, including known win gains and regressions.
  The merged battery scored 120/120 (40 wins). On the same battery inputs `blo_15` also scored 120/120.
  Mean HP difference went from +88.44 to +86.45 and kill wins from 38 to 37.

| File | SHA256 |
|---|---|
| `my_agents/_checkpoints/osp7b2.yaml` | `62a417cc1ea9d87f82338d765cad165273c9d533dffb0a3ae963ea7ae0f19719` |
| `my_agents/_checkpoints/blo_15.yaml` | `b07b70d7c3d85f881253d44a3e2c08ce2efdcb59d56fd05901add3391eb0db90` |

The SDK validator passed both read-only files. The run uses `lab/_chk/osp7b2_frozen.json` and its pinned
inputs. Raw games and the per-side, energy-cell and opponent-family scorecards are in
`lab/results/osp7b2_final.jsonl` and `lab/results/osp7b2_final_summary.json`.

```powershell
$env:PYTHONUTF8 = '1'
.venv/Scripts/python.exe tools/validate_agent.py my_agents/_checkpoints/osp7b2.yaml
.venv/Scripts/python.exe -u lab/r2_tools/osp7b2_eval.py run --workers 8
.venv/Scripts/python.exe lab/r2_tools/osp7b2_eval.py score
```

## Previous recommendation from November 26 at 20:24 KST

`my_agents/_sweep/finals/blo/blo_15.yaml` (agent_name `blo_15`, sha b07b70d7, frozen in `my_agents/_checkpoints/`)
= `nx2_b100` with only the butterfly-mode deck guards replaced by the DK-style guard already used in perch defence and
b2b (low_altitude 1,500 ft / 5 s, split: aim 1,500 ft over the foe unless within 6 s of the 1,000 ft deck, then 4,000).
Reason: real GH_StR butterfly 11-25, 4 losses at 191-279 s in a 2-5 kft turn fight where the old guard (2,500 ft /
2.5 s, aim 4,000) took 16-18 % of the fight.

| stage (blo_15 vs nx2_b100) | n | result | dpts / game |
|---|---|---|---|
| design probe, low turners (design data) | 72 | 52-0-19-1X -> 63-0-9, deck losses 14 -> 9 | +0.458 |
| DEV a22 low / fin6 broad | 64 / 104 | 61-0-3 -> 62-0-2 / identical | +0.047 / 0 |
| GATE a23 held-out low / fin7 broad | 128 / 208 | 119-0-9 -> 120-0-7-1X / identical | +0.023 / 0 |
| GATE neutral (bfly latch leak) / b2b + perch identity | 416 / 45 | same points (2 cells differ, same tags) / 45 identical | 0 |
| FINAL a24 untouched low / fin9 untouched bf | 128 / 416 | 120-0-8 -> 127-0-1 (flips +7 / -0) / identical | +0.164 / 0 |
| battery | 40 | 120 / 120 | - |

Generic pools are identical (the guard rarely fires there); the gain is in low fights, which the real GH_StR games
show and the lab pools had missed. Not yet seen in a real game: the 7 pending butterfly scrims (`lab/SCRIMS_1126.md`)
are the real check.

## Previous recommendation (11-26 09:00, replaces the 05:30 fz_p1patnx recommendation)

| | file | agent_name | sha256 (first 8) | status |
|---|---|---|---|---|
| **Strongest validated build** | `my_agents/_sweep/finals/nx/nx2_b100.yaml` | `nx2_b100` | `b710aaff` | NX2 gate PASS, FINAL3-N non-inferior, battery 120; not uploaded |
| Fallback / live league build | `my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml` | `cmb1_a5rl7` | `8564601e` | uploaded 11-24 ~23:15 |

`nx2_b100` = `cmb1_a5rl7` with only the neutral subtree (top child 5) changed. Read-only copies of both are in
`my_agents/_checkpoints/`. Both pass `tools/validate_agent.py`.

**Withdrawn:** `fz_p1patnx` and `fz_p1pat` are no longer recommended. If either was uploaded, revert to `nx2_b100`
(or `cmb1_a5rl7`).
- P1B (the butterfly pass-1 change in both) lost on the untouched FINAL3 pool: -0.147 points / butterfly game
  [-0.274, -0.031] = -0.587 points / pairing.
- P1B's butterfly subtree also changes some neutral games (the mode latch can pick it in some neutral starts; found by
  the MERGE3 identity check, 7 neutral cells). The FINAL3 neutral gain (+0.087) was that leak, not NX2.
- PAT4 (perch-attack deck lookahead) was net zero on 416 fresh perch-attack games and owns one fresh deck crash
  (fin7 tt_05, W -> L hard_deck) -> fz_patnx (cmb1 + PAT4 + NX2) FAILS its FINAL3-N rule (-0.029 / pairing).

### What NX2 changes and what it is worth

Neutral low deck guard: the mild-sink recovery aims level with the foe (aim 0 ft, g 1.0) when the foe is not more than
100 ft below us; otherwise the old aim +500 ft / g 0.8. It fixes late low level-turn stalemates (300 s no-contact
double losses, X), which give 0 points to both sides.

| test | n | cmb1_a5rl7 | nx2_b100 | result |
|---|---|---|---|---|
| probe (stalemate cells) | 65 | 31-0-5-29X | 59-0-5-1X | 28 X -> W |
| NX2R broad pool | 416 | | identical W-D-L | 0.000 |
| NX2R low-fighting families a20 + a21 | 256 | 226-0-14-16X | 239-0-13-4X | +0.152 / game [+0.047, +0.270]; flips +16 / -3; deck losses 0 -> 0 |
| identity (other scenarios) | 60 | | 60 / 60 identical | PASS |
| FINAL3-N untouched neutral (fin6 + fin7) | 416 | 411-0-5 | 411-0-5 | 0.000 (non-inferior) |
| real-path bench (real neutral replays) | 24 | 19 W, 5 X | 24 W | all 5 real stalemates (GH_StR x 4, LOVEATTACK) -> W; 0 / 19 W lost |
| lab battery | 40 | 120 | 120 | unchanged |

League value: 0 against broad generic foes, about +0.6 points / pairing against low level-turn foes. Real scrims
11-23 to 11-25 neutral: 44 W, 5 L, 7 X; the 5 stalemate files checked on the bench (2 unique seeds) all turn into W.

## November 28 parameter searches (back-to-back, perch attack, neutral)

Single-hypothesis lines keep failing because a fix for one real loss costs wins elsewhere. The OS1 method
(one-at-a-time parameter variants, racing on fresh cells, held-out VAL, identity + battery gate) found the perch-defence
break (`os1f_xp19`, adopted 11-23), but it had only been run on the butterfly and perch-defence subtrees. It now runs on
the other three, one after another (each registered in `lab/FINALS_PLAN.md` before any game):

| search | subtree (blo_15 top children) | variants | hard pool | held-out VAL | daemon |
|---|---|---|---|---|---|
| OSB | back_to_back cells 0-3 | 12 (gun_track law, head-on window / lead / exit, press, one-circle, opener) | hh3 / hh4 hold-high families | mx9 + mut12 + adv12, hh5 / hh6 | chain372 |
| OSP | perch-attack default tree 7-23 | 8 (rd_chase aim, deck-guard aim / g / floor, level_descend, one-circle, press) | px_low a16-a26 | px2_low2 (a27-a29) + px2_broad2 (untouched) | chain373 |
| OSN | neutral 5 | 10 (gun_track, approach lead, one-circle aim / speed / range, press, overshoot lag) | a16-a22 | fin11 + a27-a29 | chain374 |

Every subtree touches one scenario only, so winners can be combined without cross-effects (other scenarios are checked
for identity in each gate).

**OSB result (06:15): GATE PASS, `osbv02`** (`my_agents/_sweep/finals/osb/osbv02.yaml`, agent_name `osbv02`, sha
9b2fe86f, read-only copy in `my_agents/_checkpoints/`). It is `blo_15` with one b2b parameter changed: gun_track's
envelope ATA goes from 30 to 40 deg, so the gun-tracking law takes over 10 deg earlier inside 3,000 ft.

| stage (osbv02 vs blo_15, b2b only) | cells | W | dpts / game | flips | deck losses |
|---|---|---|---|---|---|
| r1 + r2 + r3 (racing, 12 variants) | 416 | 251 -> 263 | +0.053 | +12 / -0 | 2 -> 1 |
| VAL held-out (hh5 / hh6 + mx9 / mut12 / adv12) | 192 | 138 -> 140 | +0.016 | +2 / -0 | 0 -> 0 |
| GATE broad (mx11 / sa3 / fin11_b2b / rf11, untouched) | 224 | 191 -> 192 | +0.013 | +1 / -0 | 1 -> 1 |
| identity (other scenarios) / battery | 45 / 40 | identical / 120 | - | - | - |
| real-path bench (28 real b2b files, info) | 15 valid | fires in 2: real W -> W both | - | - | - |

Small gain, but it never lost a lab game in 832 cells. Runner-up `osbv11` (cell-0 opener aim -1,500 ft) was stronger on
the hh pools (+0.188) but failed the generic floor by 0.002 and is closed.

**OSP (perch attack) racing result (07:56), VAL pending:** the low-fight trap is a press problem. On all 160 px_low cells
(the low-fighter pools that reproduce the real WhoAmI / GH_StR trap; design data):

| variant (one parameter, default tree) | W (base 119 / 160) | dpts / game | flips | deck losses (base 10) |
|---|---|---|---|---|
| `ospp07` press_always aim 0 -> +500 ft above the foe | 155 | +0.675 | +40 / -4 | 2 |
| `ospp06` one_circle_slow aim +700 -> 0 | 141 | +0.412 | +30 / -8 | 5 |
| `ospp02` rd_chase aim +1,000 -> +500 | 128 | +0.169 | +29 / -20 | 3 |
| (for reference) `px_p4` DK guards, PX line | 130 | +0.206 | +23 / -12 | 14 |

Aiming the default press 500 ft above a low foe keeps us out of the deck band, so the deck-guard climb cycle that loses
the real games never starts. **OSP result (08:40): VAL + GATE PASS, `ospp07`** (sha 5f6d6946). Held-out VAL 252 cells: +0.036 / game (low2 +0.083,
broad2 +0.017), 242 -> 245 W, flips +10 / -7, dHP +4.4, deck losses 1 -> 0; identity 45 / 45; battery 120. The design
gain shrank ~10x on the held-out pools (they are easier for blo_15), but it stays positive with no extra crashes.

**Merged candidate `osp7b2`** (`my_agents/_sweep/finals/combo/osp7b2.yaml`, sha 62a417cc) = blo_15 + osbv02 b2b
children 0-3 + ospp07 press child 23. Each part passed its own gate. The completed merged-file results are above.
OSB2 and OSN stopped before any games.

## 11-28 early: perch-attack low-trap fix tried (PX failed on deck crashes, PX2 closed); BS4 closed

Real perch attack since 11-22 is 17-4; all 4 losses are the same low-fight trap (GH_StR 11-24, WhoAmI x3): the old
deck guard fires every 15-20 s and climbs us to 4-5 kft at ~200 kt while the foe stays at 2.5-3 kft, ~280 kt.

| line | what was tried | cells | result | verdict |
|---|---|---|---|---|
| PX `px_p4` | perch-attack guards (top children 7-9) replaced by the DK guard of `pat4_la10` | 470 + 60 id + battery | LOW +0.206 / game (flips +23 / -12), BROAD 0, pooled +0.070; deck losses 10 -> 15 | FAIL (deck leg: max base + 2) |
| BS4 | butterfly pass-1 edit, real-path playback bench on 37 valid real games | 37 | fired 29, real L -> W 3, real W -> not W 4 (CITYHUNTER x3) | NO QUALIFIER, closed |
| PX2 | `px_p4` + one early pull-out node when diving at a foe below (the PX crash geometry) | probe 160 x 3 | crashes 10 -> 1-4, but -0.11 to -0.39 / game (fights lost when the press stops) | CLOSED, no lead |

PX crash trace: 9 of 14 crashes are one geometry. We dive at a foe 0.5-1.5 kft BELOW us from 2.8-3.7 kft, and the
DK trigger (1,500 ft / 5 s) fires about 1 s later than the old one, by which point the pitch is -42 to -58 deg.

## 11-28 00:40: `spd_v260` FINAL played as information (decision open, the user's call)

`spd_v260` (`my_agents/_sweep/finals/spd/spd_v260.yaml`) = `blo_15` + one neutral node (speed floor: when slow and
the foe is below, unloaded dive). It is the only lever aimed at the LOVEATTACK neutral loss. Its registered line SPDR
is CLOSED: the GATE failed one leg, X <= base + 1, because 2 lab losses became no-contact X (0 points either way). Its
FINAL cells had never been played, so they were played now as disclosed information (not a passing rule):

| check | cells | blo_15 | spd_v260 | note |
|---|---|---|---|---|
| SPDR GATE (11-27) | 440 | 380-0-2-58X | 380-0-0-60X | points identical; X leg fails |
| SPDR FINAL (now) | 272 | 258-2-12 | 260-0-12 | +0.015 pts / game, 2 draws -> wins, 0 wins lost: CONFIRMS |
| nx_id identity / battery | 60 / 120 | - | 60 / 60 identical, 120 | |
| real playback, other modes (11-27 files) | 20 | - | 20 / 20 identical | node is neutral-only |
| real playback, LOVEATTACK neutral | 4 (8 incl. repeats) | 0-4 | 4-0 | open loop after 36-48 s: optimistic |
| real playback, WhoAmI neutral | 4 | 4-0 | 4-0 | two wins thinner (100-0 -> 77-0, timeout 100-22 -> 100-94) |

All 11-27 LOVEATTACK games are exact repeats of the 11-26 ones, so the real case rests on 4 unique games. Lab over
712 cells: +4 points, no win lost. The recommendation stays `blo_15` unless the user chooses the override.

## 11-27 evening: four more b2b lines, all closed; recommendation unchanged (`blo_15`)

| line | target (real evidence) | what was tried | stopped at | key number |
|---|---|---|---|---|
| UPA | b2b pass 1 with the foe 1-2.4 kft above: our nose 5-10 deg below it from 6 kft | foe-above approach node (stable mode or aim 500 / 800 ft above), 6,500-4,520 ft | real-path bench (16 unique games) | upa_a8 aim error 3.6 -> 1.9 deg, pass-1 net -0.9 -> +9.3 HP, but 2-3 real wins turn non-wins (rule <= 1) |
| UPA2 | same; upa_a8 sent to the lab anyway (disclosed override) | upa_a8 | DEV (644 cells) | -0.161 pts / game, flips +18 / -60 (hh4 -0.531): the fix removes the 7 G initial pull that also nulls azimuth |
| UPW | gun-window nose drift | aim 100-300 ft above the foe inside the gun window | real-path bench | aim gets worse where it fires (1.0 -> 2.7-9.7 deg) |
| PMS | after a won pass 1 we zoom over the top to ~210 kcas while the foe splits low; it wins pass 2 | cell-1 nose-low turn-around after the merge | probe (172 cells) | -0.30 to -0.44 pts / game, every variant |

11-27 scrims (16 files: b2b The_Chase 3-1, neutral WhoAmI 4-0, butterfly Wild_Turkey 2-2, perch WT 3-1): blo_15
reproduces 11 / 16 exactly in playback; the losses are the known ones (butterfly pass-1 azimuth, b2b pass 2 after an
even pass 1, one perch-defence crossing hit). Lesson: b2b pass-1 / pass-2 changes that help on recorded real paths do
not survive closed-loop lab fights, so the lab b2b tree sits at a local optimum against every proxy family we have.
UPA GATE / FINAL cells are still unplayed.

## 11-27: six more lines tested, all closed on their registered rules; recommendation unchanged (`blo_15`)

Every line was registered in `lab/FINALS_PLAN.md` before its games; nothing below changed the build.

| line | target (real evidence) | what was tried | stopped at | key number |
|---|---|---|---|---|
| XB / XB2 | Wild_Turkey neutral deck Lufbery stalemates (X = 0 pts) | yo-yo / lead break-out of the low guard after T s | probe / DEV | XB2 DEV deck losses 0 -> 2; real bench converts 0 / 4 WT X |
| DGF | The_Chase neutral low deck fight (we die in the deck guard) | allow firing inside the neutral deck guard | probe | real L stays L, real W lose HP |
| PLN | LOVEATTACK neutral energy fight (real 0-8) | lead pursuit in press | probe | broad pool L 3 -> 21, dHP -13.3 |
| SPD / SPDR | LOVEATTACK: we enter each merge 3-5 kft above and 50-90 kt slower | neutral speed floor (slow + foe below -> unloaded dive) | DEV (gain) / GATE (non-inferiority) | real bench LOVEATTACK 0-4 -> 4-0 (open loop); lab 0 / 304 DEV changes; GATE 440 cells identical points but 2 L -> X (X rule fails) |
| GSB | b2b pass 2 lost on aim | stable gun law only at large ATA | real-path bench (24 fresh b2b files) | pass-2 ATA 7.97 -> 7.97 (rule needs -1.0), dealt +5.4 HP |
| HH | b2b slow cells (seed % 4 = 1 / 3) | softer / higher turn-around instead of the split-S opener | DEV (440 fresh cells) | probe +0.175 / g, DEV -0.032 (mut11 -0.562, deck losses 2 -> 4) |

Real-data findings from the 11-26 scrims (kept for the next cycle):
- Back-to-back is the biggest real points sink: 16-11 (59 % W) on unique 11-18..11-26 files, against 96 % W in the
  lab b2b pools. In the slow cells our opener (2 s extend, then press_always) is a split-S that drops 3.5-5 kft; real
  foes make a level knife-edge turn, arrive at pass 1 1.3-2.4 kft above us and win the pass-1 trade by about 6.6 HP in
  cell 1 (our elevation aim error 5-6 deg against their 1-2). With a level pass 1 we win the trade but lose 6 of 10
  games on pass 2.
- New lab proxies `lab/archetypes/hh3`..`hh6` (blo_15 mirror mutants with a hold-high opener in the slow cells,
  `lab/r2_tools/mk_hh3.py`) are the first lab b2b opponents as hard as the real field there (blo_15 vs hh4 26-4-34).
  HH GATE / FINAL cells (`lab/_chk/hh_g_*`, `hh_f_*`) are registered and still untouched.
- Butterfly, real 11-22..11-26: 33-19 on 56 unique files, decided at passes 1-2; our pass-1 azimuth error is 6.5 deg
  vs the foe's 4.8 (P1L tried this and failed on strong aimers).

## Lines tested and closed on 11-25 / 11-26
- AIM1 (bf pass-1 aim-law search): DEV fail (-0.10 to -0.22 / g). HG (gun-window soft law): closed at micro.
- DX (deck recovery with the foe behind), FX2p (perch defence fix): closed at micro / screen (deck losses up).
- PDT3b (perch defence vs low pressers): DEV fail (+0.010, no lead). B2C-gs (b2b pass-2 gun law), P2H (bf pass-2
  hand-off): closed at the real-path bench.
- P4c (bf split-down follow on top of P1B): DEV +0.105 did not replicate, GATE -0.067 [-0.130, -0.007]. S4X (2 x 2
  of s4 and p9): negative interaction -0.120, never combined.
- NX (neutral aim 0 everywhere): DEV no lead, deck crashes 0 -> 2 (aim 0 dove at a foe 600-750 ft below) -> NX2 keeps
  aim 0 only when the foe is level.
- P9E (restore p9's removed post-merge turn-back): DEV -0.056 / -0.059 vs p1_h9np, closed.
- P1L (bf pass-1 lateral fix: free-roll pure pursuit 4.0-3.0 kft when the stable head-on drifts > 3 deg): real-path
  bench +4.2 HP dealt, DEV +0.045, but GATE FAIL on held-out strong aimers sa3 -0.203 / game (flips +5 / -18), pooled
  -0.105 [-0.196, -0.015]. The open-loop bench cannot see the strong aimer's reaction. Closed 11-26 10:45.

## Earlier validation: `cmb1_a5rl7` (11-24)

`cmb1_a5rl7` = `os1f_xp19` with two mode subtrees replaced. The mode latch commits inside 1 s and holds for 300 s,
so every other scenario plays row-for-row identical to `os1f_xp19` (checked on 216 + 168 identity cells and on the
FINAL rows: perch attack, perch defence and back_to_back are identical).

- **neutral_mode, LO `lo_a5`.** The low-altitude deck-recovery aim drops from 1,500 ft to 500 ft above the foe. The
  steep-dive branch is unchanged. The old aim tilted the lift vector out of a low level turn for 3 s on mild sink;
  real 11-23 neutral losses / stalemates were all low level turns.
- **bfly_mode, P2 `p2_regld7`.** From 20 s, a head-on approach at 6.5-3 kft (HCA >= 120, closing >= 600 fps) flies
  plain pure regulate (`ho_reg2`) instead of the stable / lead laws. The `level_descend` band shrinks from 9-5 kft to
  9-7 kft. Pass 2 used to arrive 1.5-2.5 kft above the foe with the nose drifting to 10-15 deg off.

## Measured results

### FINAL untouched test
Pool `lab/archetypes/fin.txt`: 104 fresh opponents, 8 generic generators reseeded, never played before the
candidate was fixed. 10 games per opponent, 1,040 games per tree. Rule (registered before any game): gain >= 0 and
no scenario losing more than 0.25 points per 16-game pairing.

| scenario | n | os1f_xp19 W-D-L-X | cmb1_a5rl7 W-D-L-X | flips | pts lost / pairing |
|---|---|---|---|---|---|
| neutral | 208 | 208-0-0-0 | 207-0-1-0 | +0 / -1 | 0.000 -> 0.058 |
| perch attack | 104 | 103-0-1-0 | 103-0-1-0 | identical | 0.058 -> 0.058 |
| perch defence | 104 | 101-0-3-0 | 101-0-3-0 | identical | 0.173 -> 0.173 |
| butterfly | 208 | 183-2-22-1 | 191-0-15-2 | +17 / -9 | 1.404 -> 0.981 |
| back_to_back | 416 | 401-0-15-0 | 401-0-15-0 | identical | 0.433 -> 0.433 |
| **all** | 1,040 | W 95.8 % | W 96.4 % | | **2.067 -> 1.702 of 48 (gain +0.365, 95 % CI -0.21 / +1.00)** |

Verdict: PASS.

### FINAL2 confirmation (11-24, second untouched pool)
Pool `lab/archetypes/fin2.txt`: 104 more fresh opponents (same 8 generators, new seeds), 2 fresh shared seeds per
scenario, neutral + butterfly only (the two scenarios the build changes; the others are row-identical). Rule
registered before any game: same as FINAL.

| scenario | n | os1f_xp19 W-D-L-X | cmb1_a5rl7 W-D-L-X | flips | pts lost / pairing |
|---|---|---|---|---|---|
| neutral | 208 | 205-0-3-0 | 204-0-4-0 | +0 / -1 | 0.173 -> 0.231 |
| butterfly | 208 | 178-0-30-0 | 194-0-14-0 | +21 / -5 | 1.731 -> 0.808 |
| **all** | 416 | W 92.1 % | W 95.7 % | | **1.904 -> 1.038 of 48 (gain +0.865, 95 % CI +0.29 / +1.50)** |

Verdict: CONFIRMS. Pooled FINAL + FINAL2 (1,456 paired games): gain +0.615 pts / pairing, 95 % CI [+0.15, +1.03];
butterfly +38 / -14 flips, neutral +0 / -2 (both neutral losses are single low fights, -0.06 pts / pairing).

### Line gates (fresh cells, before the FINAL)
| gate | LO `lo_a5` (neutral) | P2 `p2_regld7` (butterfly) |
|---|---|---|
| (a) broad held-out | n 664: 654-0-10 -> 655-0-9, +0.005 pts/g, CI lower +0.000 | n 416: +0.087 pts/g [+0.002, +0.173] |
| (b) targeted held-out | low band n 192: 96-0-35-61X -> 173-0-3-16X, +1.203 pts/g | held-out strong aimers sa2: +0.281 pts/g |
| (c) identity, other scenarios | 216 / 216 identical | 168 / 168 identical |
| (d) lab battery | 120 / 120 | 120 / 120 |

Lab battery of `cmb1_a5rl7`: 120 / 120 (40-0-0), mean HP difference +88.44.

## Lines tested and closed on 11-24
- PD / PD2, perch defence press-low vs following attackers: DEV fail. D1 gained, D2 lost, plus deck crashes.
- P2B, back_to_back pass-2 lead twin: zero effect on fresh seeds (0 flips in 472 games; the node barely fires).
- P4 / P4b, butterfly post-pass-1 turn-around when the foe split-S's (nose-low follow instead of the pure vertical
  pull-up): closed at the design probe. `p4h_sd` had the best strong-aimer effect (+10 / -0 flips on 43 cells, our
  pass-2 ATA 13.4 -> 5.7 deg) but lost HP on the broad set (-2.35 per game, bar -1.0); `p4_sd` / `p4_ld` flipped
  3 strong-aimer wins to losses.
- P3, butterfly pass-2 approach when the foe is >= 500 ft above: `p3_ab2` (aim 200 ft above) and `p3_rl5` (lead
  0.5 s) failed the probe. `p3_st` (stable head-on law in that case) passed it (+8 / -1 strong-aimer flips), but 6
  of the 8 were on one opponent, and it failed DEV on fresh cells: strong aimers n 56 +0.054 pts / game (+1 / -0),
  broad n 208 -0.115 (+0 / -8). It gives away pass-2 kills that the plain regulate law gets. Closed.

## Lines tested and closed on 11-24 / 11-25 (after the cmb1_a5rl7 upload)
- PDT, perch defence vs low pressers (the proxy reproduces the trap: cmb1_a5rl7 loses 52 / 160 design cells, killed
  at 62-67 s right after the 20 deg cone opens): every variant failed the probe (`pdt_a5` +7 / -3 flips).
- PDT2, timed extension before the 60 s cone: closed at design (the extension from 305 kt at 2 kft is a steady target).
- PAT, perch attack deck trap (real 11-24 GH_StR perch losses): `pat_lo` +18 / -3 flips, +0.28 pts / game on the design
  cells, but the rule allows at most 1 down flip. The 3 down flips were traced: the mild-sink recovery branch pursued a
  foe behind us at 2.8 kft (deck crash) and held a 1.6 kft stalemate at 0.8 g. PAT2 targeted both.
- PAT2 (`pat_fag`: recovery branch only with the foe ahead, full g): DEV PASS (pooled +0.115 pts / game), GATE FAIL on
  the broad set (n 294, +0.010, CI -0.069 / +0.081, deck losses 2 -> 5). Residual = early hard-deck crashes chasing
  vertical divers.
- PAT3 (PAT2 + stronger / earlier steep recovery) and FAX (the PAT2 fix in neutral, perch defence, back_to_back): all
  closed at the probe by the 1-down-flip rule. Perch defence in FAX: +20 / -6 flips, +0.26 pts / game on the design
  cells, deck losses 5 -> 8. Neutral and back_to_back: no effect.
- Traced residual (11-25): at 600 kcas in a vertical dive the mild-sink test (6 s linear lookahead) calls it "mild" and
  the branch keeps the nose on the diving foe for 1 s. The base survives the same cell by 31 ft, so these crash cells
  are near-misses for every tree. PAT4 / FAX2p (10 s lookahead + speed gate on that branch) are running.

## Known open weaknesses (lab + real evidence, not fixed)
1. **Butterfly vs strong aimers.** This is the largest remaining loss. Real strong aimers beat us about 3-13. Two
   mechanisms:
   - (a) the regulate law's pass-2 plateau (our nose stops 10-13 deg off; before 60 s only < 10 deg deals damage);
   - (b) the post-merge vertical split. The foe split-S's and our pure pursuit loops straight up, gaining 3-4 kft and
     dropping to 210-260 kt, so the foe's nose comes around first. Real 11-23 scrims show a milder form: vs The_Chase
     and Wild_Turkey we climb ~1.8 kft and bleed from 373 to 270 kt while the foe dives at -77 deg, then pass 2 is
     lost at 25-27 s.
2. **Perch defence V-pdef.** A patient attacker holds 15-25 deg at 1.5-3 kft until the 20 deg cone opens at 60 s.
3. **Neutral W1.** A speed-capped (375 kt) pure-pursuit tail chase of an extending foe (FINAL bb_14).
4. **Butterfly W2.** A low-energy vertical stalemate that ends in a no-contact double loss (FINAL rlf_11).
5. **back_to_back.** Rare low-energy-cell deck crashes.
6. **Butterfly late low turn fight (real GH_StR, found 11-26).** 4 of 6 real bf games vs GH_StR on 11-25 end in a level
   turn fight at 2-5 kft after 140 s, lost at 191-279 s. Same turn rate as the foe, foe 22-50 kt faster, we spend
   16-18 % of the fight in recover_hard_deck: bfly_mode kept the old 2,500 ft / 2.5 s guard (aim 4,000 ft over the
   foe) that DK / LO fixed in neutral. The lab missed it (long lab bf games 39-1). Line BLO (blo_15) addresses it.
7. **Butterfly nose-low reversal deck crash (lab only, 0 real).** Vs presser opponents that dive to 1.5-2 kft, the
   descending scissors on seed 3483118924 ends in a press_always nose-low reversal at 3.5 kft and a crash at ~51 s.

Status 11-26 (with `fz_p1patnx`):
- 1 is partly addressed by P1B (pass 1 only), at the cost of the generic-pool weakness above. Pass 2 is still open:
  AIM1, HG, P2H, P3 and P4/P4c all failed.
- 2 is still open. Real perch defence vs GH_StR: 0-2. Every PDT / PDT3b / FAX-pdef variant failed its rule; most
  added deck crashes.
- Neutral stalemates are fixed by NX2 in the late level turn. Still left: narrow timeout HP wins that become
  stalemates or timeout losses (3 of 256 low cells).
- The lab battery is saturated: every build scores 120 / 120, so it no longer tells builds apart. The real-path
  bench is optimistic, and perch files do not reproduce on it.

## Reproduce the earlier experiments
- Historical builds can be rebuilt with `PYTHONPATH=. python lab/r2_tools/mk_nx.py nx2_b100` (sha256 `b710aaff...`), then
  `python lab/r2_tools/mk_merge.py fz_p1patnx my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml my_agents/_sweep/finals/p1b/p1_h9np.yaml my_agents/_sweep/finals/pat/pat4_la10.yaml my_agents/_sweep/finals/nx/nx2_b100.yaml`
  -> sha256 `7f82f035...` (= `my_agents/_checkpoints/fz_p1patnx.yaml`).
- Gate reads: `lab/results/nx2_rgate.txt` (NX2R), `lab/results/p1b_final.txt` (P1B), `lab/results/pat4_final.txt` (PAT4);
  merge identity: `python lab/results/finals_scratch/mergecheck.py fz_p1patnx lab/results/nxm.jsonl fz_p1pat:lab/results/fz_merge.jsonl nx2_b100:lab/results/nx2_probe.jsonl`.
- Battery: `lab/results/batt_fz_p1patnx.json`.
- Build: `python lab/r2_tools/mk_combo.py cmb1_a5rl7 lo_a5 p2_regld7`. The result must match
  `my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml`; check with the scratchpad `cmbchk.py`.
- FINAL read: `PYTHONPATH="lab;lab/r2_tools;lab/results/finals_scratch" .venv/Scripts/python.exe lab/results/finals_scratch/finread.py cmb1_a5rl7`
  -> `lab/results/fin_read_cmb1.txt`.
- Battery: `lab/results/batt_cmb1_a5rl7.json`.

## 11-28 16:32 OSP2 results
- VAL winner none; GATE not applicable (no VAL winner). {}; battery not run.

OSP2 after val (cumulative valL+valB, 252 cells) - VAL PASS: no missing cell, pooled dpts >= 0, LOW2 dpts > 0, dHP >= 0, deckL <= base + 1, flips- <= flips+; winner = best F
osp2p04 n  252 (G 180 H  72) F -0.058  dG -0.033 dH -0.083  dpts -0.048 opp-CI [-0.105,+0.000] dHP   -2.0  W 250 -> 246 flips +1/-5 deckL 0 -> 1 same 1 miss 0  
survivors: none


## 11-28 19:44 OSB2 results
- VAL winner osb2w10; GATE PASS. {"identity": true, "battery": true, "broad": true}; battery 120.

OSB2 after val (cumulative val, 192 cells) - VAL PASS: F > 0, dG >= -0.02, dHP >= 0, deckL <= base, flips- <= flips+ + 2; winner = best F
osb2w02 n  192 (G 128 H  64) F +0.277  dG +0.023 dH +0.531  dpts +0.193 opp-CI [+0.083,+0.312] dHP   +0.3  W 125 -> 142 flips +19/-2 deckL 0 -> 1 same 88 miss 0  
osb2w10 n  192 (G 128 H  64) F +0.234  dG +0.047 dH +0.422  dpts +0.172 opp-CI [+0.099,+0.250] dHP   +0.5  W 125 -> 140 flips +15/-0 deckL 0 -> 0 same 103 miss 0  KEEP
survivors: osb2w10


## 11-28 Late-fight stalemate work (registered; games waiting for OSFINAL)
- Replay root cause: early passes miss the timed-WEZ cone; later neutral deck-recovery loops hold ATA>=40.1 degrees, while b2b press orbit holds ATA>=41.5 degrees. Enemy nodes are hidden; both sides show no sampled legal firing window. Three new X, three older X audited privately.
- Four late/full-own-HP variants per neutral/b2b ownership, plus two separate .3-second lead transfers registered. Enemy HP/pass-count trigger is unavailable. Strict regression gates protect existing wins. Ten trees load, four tests pass; no new games yet. Historical 9,736 no_contact rows are heterogeneous counts, not a BASE rate.
- Runner: lab/r2_tools/stalemate.py run. Waits for osfinal daemon done, then freezes BASE/cells, races, gates, merges disjoint winners and performs one 512-game held-out evaluation. No validated replacement or final SHA256 yet; checkpoints unchanged. Current status: lab/results/stalemate_status.txt.
- Continuation verified at 21:12 KST: detached watcher PID2368 waiting, zero new games. osp7b2 SHA256 unchanged (62a417cc1ea9d87f82338d765cad165273c9d533dffb0a3ae963ea7ae0f19719). 07:00 readiness is at risk: OSN first round still in progress. Results will append automatically; no candidate has passed this new search yet.

## 11-28 22:11 OSN results
- VAL winner none; GATE not applicable (no VAL winner). {}; battery not run.

OSN after r2 (cumulative r1+r2, 192 cells) - VAL qualify: F >= +0.05, dG >= -0.02, dHP >= 0, deckL <= base + 1, flips- <= flips+; top 2
osnn03  n  192 (G  96 H  96) F +0.047  dG +0.000 dH +0.094  dpts +0.047 opp-CI [-0.016,+0.125] dHP   +0.5  W 180 -> 183 flips +4/-1 deckL 1 -> 0 same 33 miss 0  
osnn01  n  192 (G  96 H  96) F +0.047  dG +0.000 dH +0.094  dpts +0.047 opp-CI [+0.000,+0.109] dHP   +0.2  W 180 -> 183 flips +3/-0 deckL 1 -> 0 same 34 miss 0  
osnn06  n  192 (G  96 H  96) F +0.016  dG +0.000 dH +0.031  dpts +0.016 opp-CI [+0.000,+0.047] dHP   +0.6  W 180 -> 181 flips +1/-0 deckL 1 -> 0 same 167 miss 0  
survivors: none


## 11-28 22:55 OSFINAL results
- my_agents/_sweep/finals/combo/osfinal.yaml; SHA256 5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17; evaluation PASS.
- 512/512 final games, integration 91 cells; checks {"integration_identity": true, "official_keys_improve": true, "unchanged_roles_identical": true, "changed_role_points_nonnegative": true, "no_extra_changed_role_deck_losses": true, "battery": true}.
- Points 732->735, W-D-L-X 244-0-12-0->245-0-11-0, HP difference 82.536->82.842, flips +1/-0, deck 1->1; battery 120/120.
- Full role/side/family/energy-cell statistics and intervals: lab/results/osfinal_final_summary.json.


STALEMATE an r1: sman0: n=32, points 66->66, W 22->22, X 8->8, dHP -1.48, deck 2->2; sman1: n=32, points 66->54, W 22->18, X 8->12, dHP -13.98, deck 2->2; sman2: n=32, points 66->60, W 22->20, X 8->10, dHP -13.24, deck 2->2; sman3: n=32, points 66->66, W 22->22, X 8->0, dHP -18.82, deck 2->2

STALEMATE ab r1: smab0: n=128, points 311->311, W 97->97, X 0->0, dHP -0.03, deck 2->2; smab1: n=128, points 311->311, W 97->97, X 0->0, dHP -1.15, deck 2->2; smab2: n=128, points 311->305, W 97->95, X 0->0, dHP -2.71, deck 2->2; smab3: n=128, points 311->311, W 97->97, X 0->0, dHP +0.00, deck 2->2

STALEMATE bn r1: smbn0: n=32, points 66->60, W 22->20, X 8->8, dHP -8.98, deck 0->0

STALEMATE bp r1: smbp0: n=16, points 36->36, W 12->12, X 0->0, dHP +0.00, deck 0->0

STALEMATE no GATE winner; retain BASE my_agents\_sweep\finals\stalemate\smbase.yaml SHA256 bef217f7d40f0348f1c024c991432ece1c1701be503bd281997aceb719dd48a7

## 11-29 00:17 CYCLE2 launched
- Diagnosis: all8 neutral X cells are self/own-lineage opponents, not the sampled mutant opponents. Two 120Hz diagnostic replays reproduce persistent deck-recovery cycles; after120s minimum gun-range ATA is49.0/50.1 degrees and grows to58.3/59.1 by240s. Arm3 climbs into worse relative nose position: six gun deaths, two timeout losses, no damage dealt. Representative first hit199.59s has ATA115 vs30; late speed253KCAS, altitude1437+ft. Thus loss is geometric/energy disadvantage, not new deck deaths.
- osfinal has11 non-wins (not12): butterfly4gun+1deck, perch defence3gun, b2b1gun+1timeout, neutral1gun. Butterfly gun losses concentrate on adv02 (3); trace gun_track takes98.8HP/deals81 with equal2.175s WEZ and inferior precise ATA. Perch defence low-turner trace is a separate slow defensive spiral (206KCAS, ATA102+, zero damage). One butterfly deck loss occurs without gun damage. Reported real red_rl head-on2/neutral1 losses remain external-domain failures despite lab battery120; no supplied real red_rl replay was located in the referenced scratchpad, no fitting performed.
- Registered two levers/four arms: neutral safe recovery release or shorter late recovery commits; butterfly head-on gun_track stable mode or gentler G saturation. Ownership top5/top4 only. Four tests and four engine loads PASS. Fresh salt11378, paired32/40/56/72-cell stages; full per-role gate/identity/OSP+OSB2 controls/battery>=117, disjoint merge, then512-game final with new archetypes/salt11379. No checkpoint edit or promotion.
- Hidden detached chain PID18364 verified; an_r1 started00:16:29,96 games queued, one blocking league job at a time/eight workers. Status lab/results/cycle2_status.txt. Expected r1 5-12min each, r2+VAL15-30min, GATE1-2h per survivor, final1-2h; full chain roughly04:00-08:00 if both survive, much sooner if rejected, target before16:00. No new search group after12:00 or panel/battery after17:00. BASE remains checkpoints/osfinal.yaml SHA2565bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17; no validated cycle2 winner yet.

CYCLE2 an r1: c2an0: n=32, points 66->66, W 22->22, X 8->8, dHP +0.00, deck 0->0; c2an1: n=32, points 66->66, W 22->22, X 8->8, dHP -0.36, deck 0->0

CYCLE2 bf r1: c2bf0: n=32, points 69->75, W 22->25, X 0->0, dHP +3.19, deck 0->0; c2bf1: n=32, points 69->66, W 22->21, X 0->0, dHP -4.29, deck 0->0

CYCLE2 bf r2: c2bf0: n=40, points 74->78, W 23->26, X 0->0, dHP +6.77, deck 0->0

CYCLE2 bf val: c2bf0: n=56, points 122->105, W 40->35, X 0->0, dHP -8.97, deck 0->0

CYCLE2 no GATE winner; retain BASE my_agents\_sweep\finals\cycle2\c2base.yaml SHA256 2386edd693ffd4742c74e5e986909b9e7c551325d746ce5916861381fe16ae76

CYCLE3 W3 REPRODUCED 4/32; needs evidence-based variant registration, no automatic replay-fitted arm; W1/W2 searches continue.

CYCLE3 pd r1: c3pd0: n=16, points 48->45, W 16->15, X 0->0, dHP -9.40, deck 0->0; c3pd1: n=16, points 48->48, W 16->16, X 0->0, dHP +0.52, deck 0->0

CYCLE3 nu r1: c3nu0: n=32, points 96->90, W 32->30, X 0->0, dHP -23.13, deck 0->0

CYCLE3 pa r1: c3pa0: n=64, points 155->147, W 51->49, X 0->1, dHP -1.60, deck 0->0

CYCLE3 no GATE winner; retain BASE my_agents\_sweep\finals\cycle3\c3base.yaml SHA256 3bcb555cc70bb41da560152df953497662d27364c0ad50048b80e4c4f97a1f6e

CYCLE4 frozen before first game: salt 11385; BASE 5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17; arms {"bf": ["c4bf_press14", "c4bf_press60"], "pa": ["c4pa_cutlow", "c4pa_cuthigh"]}; manifest lab/_chk/cycle4_frozen.json; r1 BF 144 games, PA 72 games; r2 same; VAL 64 BF/32 PA pairs (87.5% non-mx); broad GATE 448 pairs; archetype battery 40 games. All stage opponent paths disjoint; all starts fresh.

CYCLE4 bf r1: {"c4bf_press14": {"v": "c4bf_press14", "n": 48, "miss": 0, "nG": 16, "nH": 32, "dG": 0, "dH": 0.09375, "dpts": 0.0625, "dhp": 1.2282986111111243, "up": 6, "dn": 4, "deck_b": 0, "deck_v": 0, "wb": 35, "wv": 37, "same": 11, "F": 0.046875, "ci": [-0.375, 0.5625], "xbase": 0, "xcand": 0, "points_base": 108, "points_cand": 111, "losses": 7, "identical": false, "own_hp_base": 29.615885416666632, "own_hp_cand": 31.781684027777732, "mean_time_base": 53.39704861111111, "mean_time_cand": 48.32447916666666, "ld_base": 13, "ld_cand": 11}, "c4bf_press60": {"v": "c4bf_press60", "n": 48, "miss": 0, "nG": 16, "nH": 32, "dG": 0, "dH": 0.09375, "dpts": 0.0625, "dhp": 0.13888888888889292, "up": 6, "dn": 4, "deck_b": 0, "deck_v": 0, "wb": 35, "wv": 37, "same": 21, "F": 0.046875, "ci": [-0.375, 0.5625], "xbase": 0, "xcand": 0, "points_base": 108, "points_cand": 111, "losses": 7, "identical": false, "own_hp_base": 29.615885416666632, "own_hp_cand": 30.429687499999954, "mean_time_base": 53.39704861111111, "mean_time_cand": 46.05329861111111, "ld_base": 13, "ld_cand": 11}}

CYCLE4 bf r2: {"c4bf_press14": {"v": "c4bf_press14", "n": 48, "miss": 0, "nG": 16, "nH": 32, "dG": -0.1875, "dH": -0.25, "dpts": -0.22916666666666666, "dhp": -3.2291666666666288, "up": 1, "dn": 4, "deck_b": 0, "deck_v": 0, "wb": 39, "wv": 36, "same": 12, "F": -0.21875, "ci": [-0.5833333333333334, 0.0625], "xbase": 0, "xcand": 0, "points_base": 120, "points_cand": 109, "losses": 6, "identical": false, "own_hp_base": 39.4596354166666, "own_hp_cand": 38.02517361111106, "mean_time_base": 48.263020833333336, "mean_time_cand": 49.96753472222222, "ld_base": 9, "ld_cand": 12}, "c4bf_press60": {"v": "c4bf_press60", "n": 48, "miss": 0, "nG": 16, "nH": 32, "dG": -0.1875, "dH": -0.25, "dpts": -0.22916666666666666, "dhp": -3.2291666666666288, "up": 1, "dn": 4, "deck_b": 0, "deck_v": 0, "wb": 39, "wv": 36, "same": 21, "F": -0.21875, "ci": [-0.5833333333333334, 0.0625], "xbase": 0, "xcand": 0, "points_base": 120, "points_cand": 109, "losses": 6, "identical": false, "own_hp_base": 39.4596354166666, "own_hp_cand": 38.02517361111106, "mean_time_base": 48.263020833333336, "mean_time_cand": 46.57847222222222, "ld_base": 9, "ld_cand": 12}}

CYCLE4 no winner; retain read-only osfinal 5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17
