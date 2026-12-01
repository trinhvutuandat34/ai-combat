# Round-2 Apex plan (SDK v3.8.0, offense/defense) — draft 2026-10-05

Goal: one YAML (ApexV18) that maximises round-2 points: per pairing, N seeds x 2 games on the `perch_offense`
geometry with roles swapped on the same seed. Submit deadline **2026-10-13 00:00 KST**; live games 10-13 10:10.

## 1. Rules — confirmed (notice 2026-10-03, RULEBOOK v3.8.0)

| Item | Value | Source |
|---|---|---|
| Geometry | attacker 6,000 ft behind the defender, +100 kt (= training-centre `perch_offense`) | §3 「예선 2라운드」 |
| Stage 1 | full round robin; per pairing N seeds x 2 games (A attacks, then B attacks, same seed). N announced after the test round | §3 |
| Judging | unchanged §5: kill = win; 300 s -> HP leader wins; no damage on either side = double loss (0 pts both) | §5 |
| Ranking | points 3/1/0 -> mean HP diff -> kill wins -> submit time | §8 |
| Live games | game = 2 role-swapped games; keys: wins -> faster winning game (timeout win counts 300 s) -> summed HP diff -> tiebreak (aim time, mean ATA). If both attackers win, the faster killer = the longer survivor | §8 「현장 경기」 |
| Overtime | abolished. `in_overtime` always false (V17's `ot_gun_track` is dead code, still validates) | §5 |
| New pursuits | `extend`: aim 30,000 ft away from the foe (horizontal), vertical origin = own altitude, `aim_above_ft` < 0 dives, `aim_alt_ft` absolute; `rundown`: `lead` aim. **Both fix max AB thrust and skip the doctrine power schedule**; every other pursuit decelerates above `fighting_kts_hi` (375 KCAS) | §10.4, REFERENCE |
| Organiser measurements | extend without rundown: 90-100 % survive 180 s. With rundown a persistent attacker usually kills the extender in 2-4 min. Rundown at close range overshoots | §10.4 |
| Fuel | AB for 300 s = ~90 % of internal fuel (no fuel-out inside a match) | notice |
| Other v3.8.0 changes | HP-0 epsilon fix (residual < 1e-6 HP = 0, 10-02); simultaneous kills = draw; deadline = latest agent that PASSES the battery after submitting before the deadline; 1 h lockout after a failed validation | §5, §7.2 |
| Docs | `is_defensive` / `foe_threat` are also true head-on (clarified, not changed). Starter pack rewritten (01_build_a_tree, 02_debug_with_replays) | REFERENCE |

Not given: N, whether colours also alternate in round 2 (the perch geometry is asymmetric, so the role swap is what
matters), whether neutral_duel games are mixed in (the notice says round 2 IS offense/defense; neutral_duel remains
the default for the finals pool league and later live games).

## 2. SDK upgrade — done, verified

- Working tree now = v3.8.0 (engine 1377baa) except our `.gitignore`, Codex scripts, and the untracked
  `starter_pack/10_bfm_decision_cues.md`; old starter_pack 01-09 removed (git rm, as upstream). Not committed yet.
- Interpreter: `.venv/Scripts/python.exe` (3.14). Plain `python` is 3.12 and cannot import the .pyd files.
- Regression: V17 on `battery_v340d` = 102, 34-0-6, HP +55.02, 34 kills — same as v3.5.0. 30/40 games identical,
  10 kill 1 tick earlier (HP-0 fix), 1 HP value 19.90 -> 20.00. **Physics unchanged; prior lab conclusions stand.**
- `lab/league.py` fingerprints `aircombat/`, so every old league row is now "stale": baselines must be re-run.

## 3. Probe: V17 vs extend/rundown opponents (lab/results/r2_v380_probe.jsonl)

Archetypes `lab/archetypes/r2/` (generic, from the notice snippet + `a4_press_a`; not replay-fitted):
x1 = notice snippet (bugout + run_down) on press, x2 = pure runner (extend always, aim -500), x3 = press with
rundown everywhere, x4 = press + run_down only. 10 seeds (`perch_screen10`) x both roles.

V17, both roles (80 games): offense vs x1 (snippet) 7W-3X, x2 (runner) 8W-2X — every win came from the RUNNER
hitting the hard deck, zero gun kills; vs press/rundown attackers (x3, x4) 10-0. Defense vs x1/x4 (press) 0-10,
vs x3 (rundown always) 2-8, vs x2 7-3X.

### 3.1 SDK behaviour (E0, `lab/r2_trace.py`, single-action trees in `lab/archetypes/r2/e0/`)

- Non-AB pursuits are capped at **465 KCAS** (throttle cycles 0.2/1.0). `extend`/`rundown` reach 760-830 KCAS.
- `extend` flies unloaded (~1 G): default path descends ~5 deg (16k ft to the deck in ~140 s); `aim_above_ft +2000`
  still descends ~3 deg; `aim_alt_ft` is tracked only weakly. An `extend`-based deck guard does not work.
- `rundown` from the perch start kills a straight extender in 38-50 s (the +100 kt start persists at equal AB).
  Started late (runner already faster) it never catches: both converge at ~830 KCAS.
- `foe_extending(range_ft=R)` is true only when range **> R** and opening — the notice snippet (R = 4,000) starts
  its rundown late.
- Fuel: 4,370 lb at start, AB ~13 lb/s, 290 s of AB leaves ~530 lb: no flameout inside 300 s.
- A pure-pursuit chaser following a diving runner hits the deck itself; V17's deck guard (floor 3,500, lookahead
  2.5 s) is too late after a 630-kt split-S.

### 3.2 Offense screen (30 opponents: 22 extenders + 8 OLD, 5 seeds, candidate attacks)

| Candidate | W-L-X | HP | median kill | vs V17 |
|---|---|---|---|---|
| V17 | 117-6-27 (4 own deck crashes) | +71.1 | 79.5 s | - |
| o_fast50 (rundown if foe within 50 kt) | 141-1-8 | +90.4 | 34.7 s | +28/-4 |
| o_noclose (rundown if not closing) | 141-1-8 | +90.0 | | +29/-5 |
| o_either_gun | 142-1-7 | +94.0 | | +29/-4 |
| **o_always** (rundown whenever in the foe's rear hemisphere, outside 3,000 ft) | **150-0-0** | **+99.7** | **23.4 s** | **+33/-0** |

### 3.3 Defense screen on OLD attackers (6 hard + 6 soft, 5 seeds, candidate defends; V17 = 30-30)

Extend away while the attacker is in our rear quarter between 4,000 ft and R, then a committed 8 s `lead` reversal
when the range passes R (`aim_above` matters: +2000 loops the jet to 20 kft and loses):

| Variant | W-L | hard | soft | vs V17 |
|---|---|---|---|---|
| extend only (no reversal) | 38-0-22X | 14-16 (attackers crash chasing) | 24-6 | |
| R 12k, aim +2000 (c1) | 30-30 | 12-18 | 18-12 | +12/-12 |
| R 9k, aim 0 (c6) | 34-26 | 10-20 | 24-6 | |
| R 12k, aim 0 (c5) | 47-13 | 21-9 | 26-4 | +21/-4 |
| R 16k, aim 0, deck lookahead 4 s (c10) | 50-10 | 22-8 | 28-2 | +22/-2 |
| R 20k / 24k | 47-13 / 38-22 | | | |
| **R 16k, aim 0, V17 deck guard (r16d25)** | **52-8** | **23-7** | **29-1** | **+23/-1** |

Training-centre perch_defense cells V17 loses (prime x2, tactician x2): extend + reverse 12k wins all 4.

### 3.4 Combined candidates (DEV zoo, 5 seeds; defense = 47 attackers x 5 = 235 games, V17 = 145-97-3X)

Candidates are built by `mk_r4.py` (session scratchpad) as ApexV17 + inserted branches, in `my_agents/_sweep/r4/`.

| Candidate | change | defense W | notes |
|---|---|---|---|
| x1 | o_always + extend/reverse 16k (aim 0) | 166 | 14 own deck crashes (split-S reversals), 18 X |
| y1 | + fast-dive deck guard (floor 3,500, lookahead 5 s, only > 520 KCAS) | 164 | crashes 14 -> 9 |
| y2 | + extend aim +1,000 | 175 | |
| y4 | + rundown aim +1,000 and rundown gun tracking | 176 | parked chases close; runners 20-0 |
| y7 | y2 + y4 | 182 | |
| y8 | + abort the extension when the attacker is still closing >= 150 fps inside 5,500 ft (it is on AB) | **188** | battery 105 (abort tripped at t = 0) |
| y13 | abort only after we pass 390 KCAS | | battery 114 |
| **y16** | y13 + rundown-gun only in a tail chase (`behind_foe`) | (running) | **battery 120 / 40-0-0, HP +68.8** |

| y17-y19 | + hand AB rundown back when the foe banks (60/45/75) | | mirror offense 18-2 but DEV offense 309-20X (start bank) |
| y20 | y17 + rundown only in a tail chase (NOT is_head_on 90) | | neutral flip set back to V17 exactly (y16: -8) |
| y25 | hand-over on closing >= 200 fps inside 5,000 ft | | mirror 18-2, extenders 109-1 |
| **y29** | hand-over on (closing 200 & < 5k & banked 45) or (diving 200 & < 6k) | **186** | **offense DEV 330-0 + mirror 19-1, HP +96.9; battery 117** |
| y30 / z4 | + upward reversal when low / AB-dive start | 183 / 172 | no gain |

### 3.5 FINAL (one shot, 2026-10-06): ApexV18 = y29

Frozen unseen zoo `lab/archetypes/r2final` (18 unseen trees, 18 extend/rundown adopters of them, 4 runners) x 20 fresh
seeds (`lab/seeds/final20.txt`), both roles, 3,200 games, paired vs ApexV17:

| | offense | defense | live games | pts/pair | HP/pair |
|---|---|---|---|---|---|
| ApexV17 | 692-24-84X | 329-371-100X (41 %) | 636-12-152 | 3.83 | +73 |
| **ApexV18** | **800-0-0** (HP +99.8) | **574-1-140-85X (72 %)** | **796-0-4** | **5.15** | **+140** |

Defense +299 / -54 wins vs V17, own deck crashes 47 -> 12. Weakest defense groups: runners as attackers 20-60 (mostly
no-contact: they never attack) and early-rundown attackers 41-39. neutral_duel (620 games) identical to V17.

Real training centre after v3.9.0 (acmi14, uploaded ApexV17b): 90 pts 30-0-10; vs the new RL opponent red_rl 2-6 —
perch_defense lost in ~10 s to a precise AB pursuer, head-on/neutral lost on window-entry ATA (ours 8-9 deg vs 0.7-1.5).
Stand-ins `lab/archetypes/rl/rl_like_a/b` reproduce red_rl's perch outcomes (not its head-on). Next: defense vs AB
pursuers (break_max variants, chain26) and a precise head-on approach (h1-h4, chain27).

Rejected: reversal aim > 0 (loops), climbing extension (+3k/+5k), reversal at 9-10k or 20-24k, break-into after the
abort (oracle-derived, single-cell; b1 185 vs y8 188), abort gate 4,500/6,500 ft, high rundown aim beyond 7k
(offense 324-6). Offense: x1, y8, y16 lineage = 330-0-0 on DEV (V17 312-6-27X), median kill ~19-23 s.

## 4. What changes strategically

1. **Offense is no longer safe.** V17 never uses AB above 375 KCAS, so a defender who copies the notice snippet can
   open the range. Outcomes: no-contact double loss (we lose 3 pts we used to bank), a slow kill (worse live key 2),
   or a won-by-HP game. Every team reads the same notice, so expect many `bugout` copies.
2. **Defense is reopened.** Our perch-defense ceiling vs full-G pure attackers was structural (V17: 0-30; "no pursuit
   can fly away", memory `round2-offdef-effort`). `extend` removes that constraint: against attackers without
   `rundown` the extender survives; against `rundown` attackers the close-range overshoot gives a reversal chance.
3. **A survived defense is worth something even without damage**: 0 pts either way, but HP diff 0 instead of -100
   (ranking key 2), the opponent is denied 3 pts, and in live games a longer survival wins key 2.
4. Neutral duel must not regress (finals). New branches must be gated on geometry that neutral games rarely produce,
   or proven neutral on the 880-game identity check.

## 5. Workstreams

### WS0 — infrastructure (day 1)
- Commit the v3.8.0 upgrade through the Codex gate.
- League report: add a **pair view** (same opponent + seed, both roles): pair points, pair HP, and the live-game key
  (wins -> winning-game time -> HP). Extend role metrics with time-to-kill (offense) and survival time (defense).
- R2 opponent zoo, frozen before any candidate is scored (generator with a fixed RNG seed like `lab/unseen.py`):
  - OLD: current 31-tree perch ladder (teams that do not adopt the new pursuits);
  - ADOPT: each TOP/MID archetype + the notice snippet (bugout and/or run_down) with jittered gates (range 3-6k);
  - RUN: runners (extend always / extend while defensive; aim_above 0 .. -2,000; deck guards 2,500-5,000 ft);
  - RUNDOWN: attackers using rundown always / only beyond 4-6k / only while foe_extending;
  - EXT-RE: extend-then-reattack defenders (extend until range > R, then turn in).
- Re-baseline V17 on the zoo (dev seeds, both roles).

### WS1 — offense (priority 1: protect the 3 pts per pair, kill fast)
- O1 rundown branch: foe opening (`foe_extending`, closure < 0) and range beyond the gun envelope -> `rundown`;
  inside, V17's press / overshoot control unchanged. Gates relative to WEZ and closure, not to absolute speed.
- O2 overshoot governor: drop out of rundown when closure is high inside ~2x gun range (lag / existing
  `overshoot_control`), so x3-type counter-reversals do not punish us.
- O3 diving runners: follow below (aim offset) without breaking our own deck guard; let runners meet the deck.
- Metrics: win %, kill %, median time-to-kill, no-contacts, losses to reversals; must stay 100 % vs OLD.

### WS2 — defense (priority 2)
- D1 extend escape: threat in rear quarter, outside the merge gate -> `extend` (aim_above 0 / negative). Sweep the
  merge gate and dive depth; keep V17's lag break inside the gate.
- D2 extend -> reattack: when the attacker gives up (range opening past R, its ATA off), turn in with V17's offense.
  Damage is needed to WIN; otherwise the best case is a no-contact or a long survival.
- D3 exploit rundown attackers: high closure at short range -> V17 lag break / reversal for the overshoot.
- Metrics: def W / X / L, HP diff, survival time in losses; paired vs V17 per group.

### WS3 — neutral and battery guards
- Neutral_duel: 880-game check (holdout40), wins lost <= gained + 2, no new X.
- Training centre battery_v340d >= 111 (its reds never extend, so it only checks for regressions).

### WS4 — selection and ship
- DEV = perch_screen10 + perch_dev2 seeds; SELECT = perch_dev20; FINAL = `lab/seeds/final40.txt` (fresh), one shot.
- Acceptance (FINAL, paired vs V17, all zoo groups): offense >= V17 on every group and no new no-contacts;
  defense dWin > 0 with two-way bootstrap lower bound > 0; no new hard-deck/stall losses in any role; neutral guard.
- validate_agent, Codex review + adversarial review, commit, user uploads. Target upload **10-11** (2 days margin;
  1 h lockout after a failed validation), then compare real training-centre perch cells with the lab.

## 6. Timeline

| Day | Work |
|---|---|
| 10-05 | upgrade + probe (done), WS0 report + zoo, V17 re-baseline |
| 10-06 – 10-07 | WS1 offense screens -> pick O-variant |
| 10-08 – 10-09 | WS2 defense screens on top of the O-variant |
| 10-10 | SELECT, neutral + battery guards |
| 10-11 | FINAL, review, commit, upload; real training-centre check |
| 10-12 | buffer (fixes only) |

## 7. Open decisions (user)

1. Round-2 target = perch only, neutral as a no-regression gate? (recommended)
2. Defense objective when a win is out of reach: survive (no-contact / long loss) rather than trade? (recommended:
   yes — HP diff, opponent denied, live key 2)
3. Commit the v3.8.0 upgrade now (Codex gate)?

## 8. ApexV19 (2026-10-08)

Method: paired re-tests of ApexV18's own recorded games (`league.py --cells`, `lab/r2_tools/mk_cells.py`: 50 % of
V18's defense losses, 10 % of its wins, 3 % / 25 % of offense games from FINAL, FINAL2, FINAL3 and WIDE; weighted net
by `wnet.py`). Re-running V18 reproduced 40/40 stored games exactly.

| candidate | change vs V18 | result |
|---|---|---|
| d1 | deck recovery = extend away when the foe is behind | -146 +- 46 (V18's dives lure attackers into the deck) |
| bm15 / bpu / b0 | break aim -1,500 / pure -1,000 / 0 | -136 / -88 / -86 |
| hp1 / hps / gs | no 0.5 s lead on straight head-ons / + stable gun / stable gun only | neutral on 1,600 (FINAL2+3 def) |
| ds30 | normal deck-guard floor 3,000 | -2 +- 24 |
| dl25 | both deck-guard floors 2,500 | FINAL4: def +53/-24, but 1 offense deck crash (fast guard late) |
| **ds25** | **normal deck-guard floor 2,500, fast guard stays 3,500** | lossA +50 +- 21, offense 719-0 |

FINAL5 (fresh zoo r2final5 x unused seeds final5_20, both roles, 3,200 games): ds25 offense 800-0 (V18 800-0),
defense 668-0-85-47X (643-1-110-46X, +36/-11), points 4404 (4330), HP diff +79.5 (+77.4), live games 797-0-3
(798-0-2). Released as `my_agents/SUBMIT_apex_v19.yaml`. FINAL3, FINAL4 and FINAL5 are spent.
