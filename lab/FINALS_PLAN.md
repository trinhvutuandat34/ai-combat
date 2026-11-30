# Finals league / finals (11-18 ... 12-01) - working log (KST)

Format and rules: memory finals-format.md (notice 11-09, re-pasted 11-16) + docs/RULEBOOK.md "결선 형식", 7.3, 8.
Start point: R4 submission c54_sk35rgh (my_agents/SUBMIT_r4_final.yaml, sha256 88f89d32ee95aebd..., uploaded 11-16).
R4 log: lab/R4_PLAN.md, lab/R4_REPORT.md.

### 11-16 21:26 M1 = measurement of the current tree outside back_to_back (user: "go ahead with the measurement")
- No tree change. Question: is c54_sk35rgh worse than ApexV23 in neutral, butterfly or perch under the timed WEZ
  (v3.13.0 default; AICOMBAT_WEZ_SCHEDULE unset = official engine, metadata sdk v3.13.0 / engine d925627b)?
- Exact tree difference vs ApexV23 outside the four b2b cell branches (verified by YAML comparison):
  (1) doctrine: ApexV23 has none (defaults slant_ft_lo / hi 4000 / 6000, energy_backoff_floor 0.5); c54 has
      slant 4000 / 4500 (initial-pull band 6,000-4,000 -> 4,500-4,000 ft) and energy_backoff_floor 0.8 - GLOBAL;
  (2) a deck_stab commit (3 s stable recovery when low and the foe >= 1,000 ft below) in the butterfly branch and
      the outer tree; everything else identical (butterfly latch, butterfly branch, outer tree).
- Smoke (hoprobe, vs vbroad7 opponent 1): neutral_duel, butterfly, perch_offense run on both sides; 0 b2b nodes outside
  b2b (butterfly start ATA 135.0 < the b2b latch 137).
- RUNS (non-fast, paired, same opponents / seeds / sides), opponents lab/archetypes/vbroad7.txt (166: adv9_v, bf9_v,
  mut9_v, mx10, rf9_v), fresh seeds random 20261117 (lab/_chk/fm1_*.txt):
  neutral_duel 2 seeds alternating sides (332 games / agent) -> lab/results/fm1_neutral.jsonl
  butterfly 1 seed x both sides (332)                         -> lab/results/fm1_bfly.jsonl
  perch_offense 1 seed x both roles (332)                     -> lab/results/fm1_perch.jsonl
  agents my_agents/_sweep/r4/c54_sk35rgh.yaml (body == the submission) and my_agents/SUBMIT_apex_v23.yaml.
  chain242, log lab/results/fm1.log, marker lab/results/fm1.done.
- READ-OUT (registered before any row): per scenario (and role / side) W-D-L, points per game, HP diff, kills, undecided
  games (timeout / no damage), damage dealt and taken in the first 60 s, win time; paired diff c54 - V23 with a
  bootstrap 95 % CI over opponents. FLAG a scenario as a regression if the CI of the points diff or of the HP diff
  lies entirely below 0. A flag is information for the 11-18 decision (keep c54 / hybrid); nothing changes by itself.

## 11-16 22:50 M1 STOPPED by user order ("stop all")
chain242 killed (process tree), three waiters stopped. Saved: lab/results/fm1_neutral.jsonl 336 rows (c54 all 332 neutral + 4 ApexV23 rows; 0 errors) -> no paired read-out yet; butterfly / perch not started.
Resume = rerun chain242 (league skips rows it has). Do not resume without user order.
Note: machine also runs the user's other job (Desktop/cplan dfxai train_es, 7 workers since 21:16) -> M1 rate was depressed.

## 11-17 07:16 M1 RESUMED (user: "Resume M1 measurement")
R4 result: not in the stage-1 top 4 (LOVEATTACK, maechuri_6, The_Chase, Wild_Turkey) -> finals-qualifying league
(ranking 11-29 24:00) is the only path. chain242 relaunched detached, PID 6332, -Workers 8 (machine free: user's
train_es job not running; worker count does not change results). Neutral: 328 of 664 rows left (resumes existing rows),
then butterfly, perch. Same read-out / flag rule as registered 11-16. Marker lab/results/fm1.done.

## 11-17 STRATEGY ADOPTED (user: "Adopt and log it")
Facts (RULEBOOK 7.3, 8; notice 11-09/16):
- Only the 11-29 24:00 ranking counts; closes 11-18 / 11-22 / 11-25 are recomputed from scratch, each = a free
  full-field measurement of our current file (rank + W/D/L only, no replays).
- Keys in order: points (W 3 / D 1 / L 0) -> avg HP diff -> kill wins -> submit time. Wins first, HP = tiebreak,
  kill speed irrelevant.
- Seats: every round winner + league top fill the rest; prizes imply >= 7-8 finalists (inference) -> target roughly
  top 4-6 among non-winners. Exact seat count / R1 + R3 winners: asked the user, unknown.
- 16 g / pairing, 4 per scenario: back_to_back = 25 %; neutral + perch + butterfly = 75 % (R4 work was b2b only).
Principles:
1. Generalist: remove losses that cost points in several scenarios; catastrophic losses (deck crash, lost pass 1,
   no-damage timed-WEZ games) before kill speed.
2. Measure first: M1 decides keep c54 doctrine vs hybrid (c54 b2b branch + V23 behaviour elsewhere).
3. Real data > lab: scrims (fixed seeds per scenario = clean A/B) in all 4 scenarios vs top teams; league closes =
   full-field check; lab only ranks candidates; nothing tuned to named teams.
4. Gates as R4: screen -> confirm -> blind NI -> real scrim -> battery; read per pool (vbroad ~1/3 mirrors);
   butterfly both sides (asymmetry 13.6 %).
5. Validated fallback always ready; every upload passes validator + lab battery + smoke.
Timeline:
- 11-17 M1 (~10:45), Codex review + commit of R4 lab files, scrims with c54 in all 4 scenarios (user opens).
- 11-18 M1 decision + per-scenario loss audit, max 2 levers; 24:00 close = c54 baseline.
- 11-19..21 cycle A -> upload by 11-22 evening if gates pass; 11-22 close measures it.
- 11-23..25 cycle B; 11-25 close = LAST full-field check -> 11-25 file ~ final.
- 11-26..29 low-risk only; freeze ~11-29 noon, upload by evening with margin.
Lever candidates (confirm after M1 + scrims): 1 perch defence (role swap, historically weak); 2 pass-1 head-on aim
tier (< 2 deg full damage; rejected so far: c55 ua300u, c55_p500); 3 low-HP second pass / HP margin; 4 butterfly
side asymmetry.

## 11-17 R4 lab work committed (user: "Yes, start review"; Codex gate on every commit)
c52b2ec SDK v3.13.0 upgrade; 6ba0746 lab R3 / R4 / finals code + plans + agents (gate FAIL 1st try: rulev2 accepted
partial panels [HIGH], fm1score ignored provenance [MEDIUM] -> fixed); c3af3e8 fm1score scores the exact M1 schedule
(opponent x seed x side), PARTIAL files get no flag; 694bab8 opponent pools + lab/evo data. Open MEDIUMs, not fixed
(by design): self-play pool lists and lab/evo/state.json point to my_agents/_sweep (gitignored, regenerated by
mk_r4 / bfevo); chain242 writes fm1.done from the perch exit code only -> read the per-stage exit lines in fm1.log.
Not pushed. Left untracked: root .jpg, lab/_chk/*.jsonl result rows.
M1 neutral COMPLETE (332 pairs, exact schedule): c54 - V23 pts +0.172 [+0.018, +0.316], HP +9.7 [+3.3, +16.1],
win flips +44 / -25 -> no regression, c54 better in neutral. Butterfly / perch running.
M1 butterfly COMPLETE (332, both sides, exit 0 08:31): c54 - V23 pts +0.271 [+0.072, +0.473], HP +3.7 [-0.6, +8.2],
flips +57 / -28 -> c54 better. Side asymmetry: c54 blue 2.464 pts/g (136-1-29) vs red 2.108 (116-2-48); V23 2.02 / 2.01.
Perch running.

## 11-17 08:43 SEATS (user screenshots of the site's round page)
Round winners: R1 The_Chase (09-29), R2 maechuri_6 (10-13), special round 성무제 (10-29 = R3 butterfly) GH_StR; R4 winner
decided live 11-17 (top 4: LOVEATTACK, maechuri_6, The_Chase, Wild_Turkey). Finalist list: slots 1-3 = winners, 4..12
shown "미정" (list cut at 12 in the screenshot -> >= 12 seats). League fills >= 8 seats (>= 9 if the R4 winner is a
repeat) -> target = top ~8 among NON-winner teams at the 11-29 close. Consequence: consistency beats peak; avoid any
regression; no risky late changes.
User confirmed: exactly 12 seats -> league fills 8 (new R4 winner) or 9 (repeat winner) seats = top 8-9 non-winners.

### 11-17 10:15 M1 perch COMPLETE (chain242 perch exit 0 09:26) -> M1 DONE
- perch (332 paired, 166 opp x 1 seed x both roles): c54 256-0-75 2.313 pts/g vs V23 236-0-90 2.133;
  pts +0.181 [+0.063, +0.307], HP +13.5 [+8.5, +18.6], flips +34/-14 (cand better).
  blue (attacker) 2.910 vs 2.747 (+0.163); red (defender) 1.717 vs 1.518 (+0.199 [+0.000, +0.416], HP +19.8).
  No sub-pool flags; mx10 weakest pool (c54 1.694 pts/g) but biggest gain (+0.250).
- M1 verdict: c54 >= V23 in neutral (+0.172), butterfly (+0.271), perch (+0.181); b2b = R4 submission. Keep c54
  doctrine, no hybrid. Biggest remaining gap = perch defence (red 1.717 pts/g, 70 L / 166) then butterfly red (2.108).

### 11-17 11:18 Neutral port screen (user: "Improve the V15 and V14 to the new SDK then run the neutral screen ... against c54")
- Finding: c54's default (neutral + perch) subtree = V16 (V15 + headon_stable_low + level_descend) + R2 perch-defence
  branches (reverse_in, ext_escape, def_break_lag, rd_gun, rd_chase) + deck stack + doctrine. V15 is a subset of it;
  V14 is the separate R1 40-branch lineage.
- Ports (lab/r2_tools/mk_port.py -> my_agents/_sweep/port/v15n.yaml, v14n.yaml, load_policy OK): dead overtime
  branch dropped; c54 deck stack (deck_stab, deck_guard 2,500, fast_deck_guard) replaces the old deck_guard; c54 doctrine
  (backoff 0.8, slant 4,000 / 4,500); V14n also aim 0 on 10 actions without aim (doctrine +750 ft = outside the timed
  < 10 deg tier) and the 4 head-on gun aims +150 -> 0.
- Screen: lab/r2_tools/chain243.ps1, detached PID 6812, 8 workers, M1 neutral panel (vbroad7 x fm1_neutral, sides
  alternate), rows appended to lab/results/fm1_neutral.jsonl (c54 rows reused) -> 664 games, ~1.5 h.
  Score: python lab/r2_tools/fm1score.py lab/results/fm1_neutral.jsonl --base c54_sk35rgh --cand v15n (and v14n).
- Chain243 died at 325/664 (~12:00 by the log clock; no done marker, 0 errors; machine clock then read 11-17 00:37 =
  ~12 h back). Relaunched detached PID 7944 (00:37 clock), 332 games left (V14n).
- V15n COMPLETE (332 paired vs c54): 270-0-46 2.440 pts/g vs 248-0-64 2.241; pts +0.199 [+0.117, +0.289], HP +8.6
  [+4.3, +12.8], flips +25/-3 (cand better). blue +0.289, red +0.108; mut9_v +1.031 (23-7 vs 12-16), mx10 +0.139,
  no pool negative. -> c54's extra neutral-subtree branches (V16 P1 + R2 perch-defence) cost points in neutral;
  candidate = neutral-only latch running V15n (perch / bfly / b2b untouched). Not built - needs user order.
- V14n COMPLETE (neutral done exit 0, 0 errors): 195-0-135 1.762 pts/g vs c54 2.241; pts -0.479 [-0.642, -0.316],
  HP -37.3, flips +21/-74 FLAG regression (mx10 -1.028, red side -0.669). V14 lineage dead; screen DONE.

### 11-17 Neutral latch (user: "Build the latch")
- Start ATA, 3,000 seeds per scenario: neutral / neutral_duel 60-120 deg both sides; headon / duel 0-30 both; perch
  0-30 one side, 150-180 the other; butterfly 135; back_to_back 139.4.
- c56_v15nl (lab/r2_tools/mk_port.py -> my_agents/_sweep/finals/c56_v15nl.yaml, load_policy OK) = c54_sk35rgh +
  commit `neutral_mode` (first tick: own ATA in (45, 130] and foe ATA in (45, 130]) after the bfly latch, flying the
  V15n selector; doctrine shared (identical).
- Identity check chain244 (detached PID 14732; 12 vbroad7 opponents lab/_chk/nl_opps.txt): c56 == V15n in neutral,
  == c54 in bfly / perch / b2b (4 seeds, one per cell). Compare: python lab/r2_tools/nlident.py (exit 0 = identical).
- Identity check DONE 13:41 (exit 0, 0 errors): nlident.py OK in all 4 - c56_v15nl == V15n in neutral (48 games),
  == c54 in bfly (48), perch (48), b2b (48). So on the M1 neutral panel c56 = V15n (+0.199 pts/g vs c54) and c56 = c54
  in the other three scenarios. Not uploaded, not committed.

### 11-17 perch-defence diagnosis (user "work on perch defence"; read-only, no runs)
- M1 perch = ONE seed (1006179720, start 12.8 kft; perch starts span ~12-17.5 kft) -> the 70 c54 defender losses are
  one geometry x 166 opponents, not a broad sample.
- c54 red (defender) 95-0-70-1X: mx10 9-45 (V23 2-52), mut9_v 5-10, rf9_v 29-7, adv9_v 18-6, bf9_v 34-2.
  Losses: 37 timeouts on HP (mx10 32, mut9_v 5; ALTRECOVER share 0.43-0.70) + 33 kills (60-81 s = two head-on
  trades at the 60 s 20-deg tier, ~55 HP each way, we lose the 2nd; then 121-293 s).
  Damage taken by our node: press_always 2,483, gun_track 1,226, recover_hard_deck 1,119 HP.
- Trace c54 red vs mx_11 (lab/r2_trace.py): def_break_lag / press_always spiral nose-low (pitch -20..-70)
  12.8 kft -> deck in 45 s; then a slow (220-330 kt) rolling scissors at 2-5 kft with both jets bouncing off
  their 2,500 ft deck guards; hits on us at 88-92 s and 106-110 s (range 1-2 kft, 20-deg tier open from 60 s);
  timeout L 25:100. mx10 = mutations of our own c14 tree -> same deck stack, no deck asymmetry.
- Next (needs order): multi-seed defence baseline (c54 red, fresh perch seeds x vbroad7 subset) before any lever.

### 11-17 16:17 perch-defence fix, dev screen (user "Fix it")
- Candidates (lab/r2_tools/mk_pd.py -> my_agents/_sweep/finals/pd/): c56_v15nl + perch-defence-only latch (first tick,
  own ATA > 145 & foe ATA < 35; no other scenario start matches) flying a one-knob copy of c54's default subtree:
  pd_same (sanity, = c56), pd_brk0 / pd_brkp1k / pd_brkm15 (def_break_lag aim -500 -> 0 / +1000 / -1500),
  pd_dk2k (deck guards 2,500 -> 2,000, fast 3,500 -> 3,000), pd_dk2k_b0 (both), pd_pr700 (press_always aim +700).
- Data: dev = lab/_chk/pd_opps.txt (every 4th vbroad7, 42) x lab/_chk/pd_dev.txt (6 fresh seeds, random 20261118,
  start 12.2-17.6 kft), defender only (perch_offense --side red), --fast. GATE reserved: lab/_chk/pd_gate.txt
  (8 seeds, random 20261119, unused) x full vbroad7, plus identity check outside perch defence.
- chain245 detached PID 9356 -> lab/results/pd_dev.jsonl, marker pd_dev.done; ~0.33 wall/sim -> ~3.5 h.
  Read-out: PYTHONPATH=lab:lab/r2_tools python lab/r2_tools/pdscore.py lab/results/pd_dev.jsonl
- Rule (pre-registered): lead = best dpts vs c56 with opp-CI lower > 0 and no deck-L increase; then gate.
- 19:45 DEV RESULT (2,016 games, 0 errors; vs c56 on 252 paired defender games, c56 134-2-115-1X 1.603 pts/g):
  pd_same identical 252/252 (latch wiring OK). pd_brkm15 +0.524 pts/g opp-CI [+0.298,+0.750], dHP +33.1, flips +50/-6,
  X 1 -> 9 (former losses, same 0 pts), deckL 2 -> 3 (mut_09 s3567785002 W -> L hard_deck 68 s) = fails the strict
  "no deck-L increase" clause by one game -> re-checked at the gate (n 1,328). Gain by pool: mx 0.29 -> 1.54, mut
  0.62 -> 1.88, rf +0.05, adv 0, bf -0.11; every seed up. Others: brk0 +0.107 [-0.036,+0.262], dk2k_b0 +0.119
  [-0.024,+0.274], dk2k +0.071 [0,+0.155], brkp1k -0.083, pr700 -0.151 -> nose-low break is the lever.
- 19:50 round 2 = break-aim dose pd_brkm10 / brkm20 / brkm25 (chain246, same dev data, c56 rows reused).
- 20:55 DOSE RESULT (chain246, 0 errors; same 252 paired defender games vs c56 1.603):
  aim -500 (c56) 1.603 | -1000 1.794 (+0.190 [+0.048,+0.357]) | -1500 2.127 (+0.524) | -2000 2.377 (+0.774 opp-CI
  [+0.452,+1.083], dHP +45.8, flips +71/-6, deckL 2 = base, X 8) | -2500 2.282 (+0.679, X 13). Plateau -1500..-2500,
  peak -2000 -> LEAD = pd_brkm20 (passes the dev rule incl. deckL). Gain again only vs our-lineage pools
  (mx 0.29 -> 2.21, mut 0.62 -> 2.12); bf -0.11, rf +0.05, adv 0.
- GATE RULE (pre-registered 20:55, before any gate game): lead vs c56 on full vbroad7 x pd_gate (8 fresh seeds),
  defender, 1,328 paired games. PASS = points diff opp-CI lower bound > 0 AND dHP > 0 AND hard-deck losses
  <= base + 2 AND identity outside perch defence (neutral / butterfly both / perch attacker / b2b on nl_opps: every
  game identical to c56). Also reported (not pass/fail): per-pool diff, flips, X.
- 11-18 03:40 GATE RESULT (chain247 exit 0, 0 errors; 1,328 paired defender games, full vbroad7 x pd_gate):
  c56 653-6-655-14X 1.480 pts/g HP -5.1 deckL 13 | pd_brkm20 827-6-404-91X 1.873 HP +24.6 deckL 23.
  dpts +0.393 opp-CI [+0.305,+0.486] cell-CI [+0.323,+0.461] PASS; dHP +29.6 PASS; flips +220/-46; every seed up
  (1.25-1.83 -> 1.54-2.25); no pool down: bf 2.60 -> 2.65, rf 2.24 -> 2.28, adv 1.91 -> 1.94, mut 0.80 -> 1.50,
  mx 0.24 -> 1.16. Identity outside perch defence: neutral 24, butterfly 24, perch attacker 12, b2b 48 all identical
  PASS. HARD-DECK clause FAIL: 23 > 13 + 2 (cand-only deck L 13: 8 former wins (bf_07, bf_19, rf_10, rf_11, rf_22 x2,
  rf_27, rf_30, at 36-104 s) + 5 former losses; base-only 3). X 14 -> 91 (72 from L, 16 from W).
  -> VERDICT per pre-registered rule: FAIL (deck clause only). pd_gate seeds now SPENT. Decision to user:
  override, or deck-safe variant (dev screen, then a new fresh gate).
- 11-18 07:00 user "Try deck-safe variant". CRASH DIAGNOSIS (r2_trace, the 8 former-win brkm20 deck losses): every
  one = low fight at ~3,500 ft after the break; press_always / gun_track pulls the nose from ~+10 to -50..-87 deg in
  ~3 s; deck_stab (mode stable = unload-to-roll, Nz -0.5..-3 for ~3 s, pitch stays -50) or deck_guard (pulls with
  the lift vector low, pitch keeps falling) fires at 2,900-3,400 ft = too late. Same class as R4 cycle 7c / c24_dg5
  (global lookahead changes hurt b2b; here they act inside the perch-defence latch only).
- ROUND 3 (mk_pd.py, latch only, all = brkm20 + one deck knob): pd_b20_la4 (deck_stab / deck_guard lookahead
  2.5 -> 4 s), pd_b20_dk3k (floors 2,500 / 3,500 -> 3,000 / 4,000), pd_b20_nostab (deck_stab dropped), pd_brkm19
  (break -1,900 = chaos control: new trajectories, same deck logic). chain248: (1) crash panel = the 18 opponents
  with any gate deck loss (lab/_chk/pd_crash_opps.txt) x pd_gate seeds (spent for gating, dev use only) ->
  lab/results/pd_crash.jsonl, base / brkm20 rows from pd_gate.jsonl; (2) dev panel (pd_opps x pd_dev) for la4 /
  dk3k / nostab -> pd_dev.jsonl.
- DEV RULE (pre-registered): a variant qualifies if crash-panel deck losses < pd_brkm20's AND < pd_brkm19's
  (control) on the same 144 games, AND dev-panel pts/g >= brkm20 - 0.15 with opp-CI lower > 0 vs c56. Lead = fewest
  crash-panel deck L among qualifiers (tie: dev pts/g). Then a NEW fresh gate (new seeds, same pass rule as 11-17).
- 07:56 CRASH PANEL (chain248 stage 1, 576 games, 0 stale; 18 opps x 8 pd_gate seeds = 144 defender games each):
  deck L: c56 13 | brkm20 23 | brkm19 (control) 21 -> new trajectories alone do not remove the crashes, panel is
  informative | la4 10 | dk3k 8 | nostab 19. pts/g: c56 1.917, brkm20 2.021, brkm19 2.167, la4 1.979, dk3k 1.854
  (W 89, below c56), nostab 2.104. Crash clause: la4 / dk3k pass clearly, nostab marginal (19 < 21). Dev panel next.
- 09:08 DEV PANEL (chain248 stage 2, 756 games, 0 errors; 252 paired defender games vs c56 1.603, brkm20 2.377):
  la4 1.734 (+0.131 [+0.012,+0.250], deckL 0) | dk3k 1.591 (-0.012, deckL 1) | nostab 2.365 (+0.762 [+0.429,+1.095],
  dHP +46.2, flips +72/-8, deckL 2). -> earlier / higher deck recovery gives back almost all of the brkm20 gain: the
  gain IS the low fight (same attacker deck-guard asymmetry as V18 dxE). Deck safety and the gain conflict.
- DEV RULE VERDICT: la4 / dk3k fail the points clause (< 2.227); nostab is the only qualifier (crash panel 19 < 21
  control < 23, dev 2.365) -> LEAD = pd_b20_nostab, but its crash-panel cut (19 vs control 21) is within noise.
- GATE 2 RULE (pre-registered 09:15, before any gate-2 game; same as gate 1): pd_b20_nostab vs c56 on full vbroad7 x
  lab/_chk/pd_gate2.txt (8 fresh seeds, random 20261120, no collision with any lab/results seed), defender, 1,328
  paired games. PASS = dpts opp-CI lower > 0 AND dHP > 0 AND hard-deck L <= base + 2 AND identity outside perch
  defence (pdid2_*.jsonl on nl_opps). pd_brkm20 runs in the same gate games as a fresh-seed replicate (-Also):
  reported, not gated. chain249 -> lab/results/pd_gate2.jsonl, marker pd_gate2.done.
- 11-18 14:29 SCRIM BUILD my_agents/SCRIM_c57_nostab.yaml (agent_name F_c57_nostab, = pd_b20_nostab tree, validator
  PASS, sha256 7813de54...). User scrim 14:33 vs Wild_Turkey, perch_offense 2 seeds x both roles (D:\20261118_143301_*):
  3-1. Defender 2-0 (latch confirmed: def_break_lag aim -2000, no deck_stab): s3138421709 W 82.4 s HP 11.6 (hit 88.4
  at 8.5-10.9 s, foe ATA 5-6, right after def_break_lag -> press_always; our kills 60.8 / 80.9 s at ATA 16-17),
  s4103905860 W 51.3 s HP 51.9 (hit 48.1 at 10.2-11.4 s; head-on kill 49 s ATA 0.6-2.6). Attacker (= c54, unchanged)
  1-1: s3138421709 W 192.8 s 100:0; s4103905860 L 74.9 s (head-on trades at 40 / 60 / 75 s, WT ATA 4-7 / 10-12 vs ours
  8-9 / 15-17). Every game went down to the deck-guard band: our min 1,936-2,561 ft, foe min 1,779-3,101 ft; no crash.
- 11-18 16:20 GATE 2 RESULT (chain249 exit 0, 0 errors / stale; 1,328 paired defender games, full vbroad7 x pd_gate2):
  c56 633-7-684-4X 1.435 pts/g HP -8.7 deckL 6 | pd_b20_nostab 802-7-487-32X 1.817 HP +14.8 deckL 7.
  dpts +0.382 opp-CI [+0.294,+0.474] cell-CI [+0.316,+0.450] PASS; dHP +23.5 PASS; deckL 7 <= 6 + 2 PASS; identity
  outside perch defence (pdid2: neutral 24, butterfly 24, perch attacker 12, b2b 48 all identical) PASS.
  -> VERDICT: PASS (all four clauses). Flips +215/-46; X 4 -> 32 (26 from L, 5 from W). Pools: adv 1.80 -> 1.85,
  bf 2.59 -> 2.65 (dk 2 -> 0), rf 2.20 -> 2.34 (dk 4 -> 6, rf = the crash pool again), mut 0.82 -> 1.27, mx 0.17 -> 1.06.
  Seeds: 7 of 8 up, s2229673195 1.80 -> 1.67 (dk 0 -> 3).
  Replicate pd_brkm20 (not gated): 1.803, +0.368 [+0.285,+0.459], deckL 7; identical to nostab in 1,251 / 1,328 games
  (deck_stab rarely fires in the latch), nostab - brkm20 +0.014. Gate-1 deck excess (23 vs 13) did NOT replicate on
  fresh seeds (7 vs 6); brkm20 over both gates 30 vs 19 deck L in 2,656 games.
  Candidate c57 = pd_b20_nostab = my_agents/SCRIM_c57_nostab.yaml (agent_name F_c57_nostab). Not uploaded / committed.
- 11-18 user "Adopt c57" -> LEAGUE CANDIDATE = c57_nostab: my_agents/SUBMIT_finals.yaml (agent_name F_c57_nostab,
  tree == pd_b20_nostab, validator PASS, no ho_up, 70,539 B, sha256 3273f6a4160594503bfa...). Scrim file
  SCRIM_c57_nostab.yaml = same tree (older header). Live on the site until the user uploads: c54 (R4 BlackMamba.yaml).
  Not committed (Codex gate owed for the latch / perch-defence lab files).
- 11-18 user rule "just keep the code name of the agent": SUBMIT_finals.yaml / SCRIM_c57_nostab.yaml agent_name F_c57_nostab -> c57_nostab (tree unchanged, validator PASS); SUBMIT_finals.yaml sha256 now c87467bf1953...

### 11-18 BUTTERFLY RED SIDE (user "Butterfly red side")
- Rules: IC mirror-symmetric (blue right / red left of the formation, both 45 deg outward, ATA 135 both); real data
  blue win rate 49.4 % (rulebook). R3 (old engine, Earth rotation on): ~17 % side/seed noise, multi-seed sides even for
  most agents (e.g. bfc_oc_lo_hs 2.550 / 2.555 over 35 seeds).
- M1 bfly = ONE seed (104806783): c54 blue 2.464 vs red 2.108; the whole gap is mx10 (our own c14 mutants):
  blue 2.02 vs red 1.09 (54 opps = 0.30 of the 0.356 gap); mut 3.00 / 2.62, bf 2.83 / 2.75, adv / rf equal.
  V23 on the same seed 2.02 / 2.01. Losses all health_zero, median 30 s red / 39 s blue (pass 1-2).
  -> suspect a one-seed artifact of mirror games vs our own lineage, not a red-side weakness.
- MEASUREMENT (no tree change): c57_nostab (== c54 in butterfly; my_agents/_sweep/finals/c57_nostab.yaml = copy of
  SUBMIT_finals.yaml) x full vbroad7 x lab/_chk/bf_meas.txt (4 fresh seeds, random 20261121: 15.4-16.7 kft,
  424-442 KCAS, S 6.6-11.6 kft) x both sides = 1,328 games -> lab/results/bf_meas.jsonl (chain250).
  Read-out: side split per seed / pool, loss phase (pass 1 / 2 / later), conditions.

### 11-18 REAL TRAINING-CENTRE BATTERY of c57 (user screenshot + replays D:\새 폴더\acmi19, 39 of 40; missing =
tactician perch_defense s2198939071, a W)
- 102 pts 34-0-6, HP +67.1. Build = c57 (def_break_lag aim -2000 in the red_rl perch_defense games).
- BATTERY CHANGED: phangman replaced by **red_rl** (new seeds: headon 2802846966 / 4118521139, neutral 540779695 /
  2019449503, perch_defense 1213749940 / 296029404, perch_offense 3032637278 / 3494223685). We go 4-0-4 vs red_rl:
  headon L L (it out-aims every head-on pass: shooter ATA 0.9-1.7 deg vs ours 5.9-7.6; 43-63 HP per pass), neutral
  L (86.6 HP at 16-18 s, ATA 1.1, we never hit) + W (red_rl hard_deck 52 s, 100:100), perch_defense L (100 HP in the
  opening pass 8.0-10.7 s, ATA 3-5) + W (red_rl hard_deck 45 s, we took 24.7 at 11.6 s), perch_offense W W.
- Other 31 cells: lab c57 (lab/results/b340d_c57.json, 40-0-0 120, HP +86.43; == c54 lab battery except phangman
  neutral +1.1 HP) matches real on 29 / 31 cells, HP within 5 on all 29. The 2 misses are tactician (stand-in v8 gap):
  perch_defense s127047882 real L (ext_escape 0-39 s, hit 50.9 at 56 s, final trade at 74-76 s) and perch_offense
  s3033519802 real L (attacker role = c54 exactly: we hit 77.1 at 14-16 s, then deck recovery 15-33 s, hit 80.3 at
  34 s, final trade at 92 s lost by 6.6 HP).
- Same two weaknesses as the Wild_Turkey scrims: head-on gun aim (real opponents hold < 2 deg) and the perch-defence
  opening pass (8-11 s).
- 18:02 BUTTERFLY MEASUREMENT (chain250 exit 0, 0 errors / stale; c57 x vbroad7 x 4 fresh seeds x both sides, 1,328):
  blue 535-4-125 2.423 pts/g HP +43.2 | red 485-1-178 2.193 HP +42.6; red - blue -0.230 opp-CI [-0.349,-0.122]
  (paired on opponent x seed); every seed red < blue (2.40/2.19, 2.54/2.39, 2.15/2.01, 2.61/2.19).
  BUT by pool: mx10 blue 1.90 / red 1.17 (210 of 304 losses); adv 2.72 / 2.66, bf 2.83 / 2.83, rf 2.65 / 2.62,
  mut 2.33 / 2.55 (red better). -> the red gap is real but ONLY vs our own c14 mutants: near-mirror first-pass
  duels (mx10 games end at 23-27 s median, one pass decides: blue 136 W / 78 L, red 84 W / 132 L), where the
  turn-in side decides. Vs the 112 non-lineage opponents sides are even. Losses overall: 179 of 304 at 20-35 s
  (first pass), 296 health_zero, 3 hard_deck.
  -> No red-side fix recommended (would fit our own lineage; real field blue win rate 49.4 %). The general butterfly
  loss = first head-on gun pass, the same lever as red_rl / Wild_Turkey head-on aim.

### 11-18 HEAD-ON GUN AIM (user "Head-on gun aim")
- ROOT CAUSE in real replays (lab scratch ipscan.py over the 39 battery + 4 WT replays): every head-on pass enters
  the doctrine initial-pull band (slant 4,000-4,500 ft, aspect > 120, gmode initial_pull 7 g). When our nose is
  already on at pull start (ATA 0.2-1.7 deg) the pull throws it to 3.5-6.7 deg at the 3,000 ft gun entry in 6 of 7
  passes (red_rl s2802846966: 0.2 -> 5.9 vs its 1.6; adaptive 1.1 -> 5.8 vs 1.0; tracker 1.1 -> 5.1 vs 1.7; prime
  0.5 -> 6.7); with ATA 3.0-3.8 at pull start the pull helps (-> 0.2-1.1). = R4 cycle 52 root cause; R4's fix
  ho_skip (sk35, latched stable pure track if ATA <= 3.5 at 4,800-4,520 ft, cut below 3,950 ft) is in c57 ONLY in
  the four b2b branches.
- Second effect (lab probe hoprobe, adaptive_v4 headon s3630558635): with the skip our window-entry ATA is 1.0-1.4
  (base 5.4-5.9), but in the window regulate commands 1.0 g below ~2.5 deg error (g_min floor) and the nose drifts
  1.4 -> 11 deg by 600 ft; dealt equal (52.2 vs 51.6). The stand-in holds 0.9-2.9 deg (gun_track pure, aim +750,
  g_burst 0). Not addressed here (R4: aim offsets in the approach / post-pull rejected).
- CANDIDATES (lab/r2_tools/mk_hs.py; tree check: hs minus every ho_skip node == c57): hs35 / hs2 = c57 + the R4
  ho_skip node (ATA <= 3.5 / 2.0) before gun_track in the butterfly, neutral, perch-defence and default subtrees;
  b2b untouched. Lab battery: hs35 = hs2 = 117 (one flip adaptive headon s3630558635 W -> L, later pass), else equal.
- DEV (chain251, hs35 only = the R4 pick): pd_opps (42) x 4 seeds x both sides, --fast: butterfly on bf_meas seeds
  (c57 rows reused), neutral_duel lab/_chk/hs_nd.txt, perch_offense lab/_chk/hs_pd.txt (random 20261122 / 23, no
  collisions) -> bf_meas.jsonl / hs_dev.jsonl. 1,680 games.
- DEV RULE (pre-registered): go to a fresh full-field gate if pooled dpts >= 0, flips + >= flips -, and no scenario
  with dpts opp-CI upper < 0. A scenario with a clearly negative read drops its insertion before the gate.
- 11-18 18:28 USER SCRIM vs WhoAmI, back_to_back 4 cells (D:\20261118_182801_*; c57 = c54 in b2b): 3-1.
  c3 s24742827 W 33 s HP 4.1 (pass 1 trade 89 taken / 93 dealt, both ATA ~1 deg; pull from 6.6 -> 0.2);
  c1 s3687611581 W 38 s HP 10.0 (pass 1 58 / 63, our 4.4-5.1 vs foe 7.7-8.0; pass 2 32 / 37);
  c2 s1852206098 W 25 s (WhoAmI hard_deck, 100:100; we went down to 3,349 ft, deck_stab at 25.3 s);
  c0 s462813244 L 34 s foe HP 9.4 (pass 1 taken 70 at foe ATA 0.6-2.3 vs ours 3.6-4.8 after the pull from 6.6;
  pass 2 30 / 31). ho_skip never latched (ATA at pull start 6.6-7.6 > 3.5 -> pull correct). Pass-1 trades decide;
  margins 4-10 HP.
- 11-18 20:38 DEV RESULT (chain251, exit 0): hs35 == c57 in EVERY game - butterfly 336 / 336, neutral_duel 336 / 336,
  perch_offense 336 / 336 identical (dpts +0.000, dHP 0.0, flips 0 / 0; c57 bfly 2.357, neutral 2.420, perch 2.378
  pts/g). The skip never latches on the league scenarios vs the lab pool: nose-on (ATA <= 3.5) head-on passes at
  4.8 kft occur only in the battery headon scenario (lab battery: 1 changed game, a W -> L) and vs precise real
  opponents (red_rl / Wild_Turkey replays). The dev rule passes only trivially; a gate would measure nothing.
  -> RECOMMENDATION (user decides): do not adopt hs35 on lab evidence; c57 stays. Its league effect is testable only by real scrims. Head-on aim
  lever as ported = zero footprint in the lab league field.

### 11-18 PASS GEOMETRY DIAGNOSIS (user "Diagnose pass geometry", read-only)
- Tools: lab/r2_tools/pgeo.py (lab games with ACMI; per gun-window entry = range crosses 3,000 ft closing: band
  4,800-4,520 ft our / foe ATA, max HCA, min closure, nodes, ho_skip gate (HCA > 150, closure > 600 fps, ATA <= 3.5),
  doctrine initial-pull start + ATA, entry ATA us / foe, window min ATA, < 2 deg dwell, dealt / taken), pgreal.py
  (same on real replays), pgsum.py (tables). Data: c57 x pd_opps (42) x both sides, butterfly 750162285 /
  2616275761, neutral_duel 2168637674 / 2690584857, perch_offense 2813126450 / 686818433 (dev seeds) = 504 games,
  1,346 passes -> lab/results/pg_c57.jsonl; real = 39 battery (acmi19) + 8 scrims (acmi scim) -> pg_real.jsonl.
- WHY hs35 == c57: (1) the overshoot path (nose on at 4.8 kft + approach_lead5 + doctrine 7 g pull) lives only in
  the default subtree, which has no ho_pure -> only the battery headon start; real: all 11 gate-open passes are
  headon, 0 in neutral / perch / b2b. (2) Where nose-on head-on passes do occur in the league (lab: 16 butterfly,
  1 perch defence), ho_pure (butterfly, HCA > 150, 6,500-3,000 ft) / headon_stable_low already fly the IDENTICAL
  action (pure, stable, g_burst 1, aim 0) -> same commands, same game. The doctrine pull fires on 1 of 245
  butterfly head-on passes.
- LEAGUE GEOMETRY (lab first passes; real in brackets):
  butterfly: 96 % of first passes head-on, ~2/3 of butterfly damage in head-on passes; ho_pure -> gun_track; our
    entry ATA ~4 deg whatever the band ATA (band 3.5-6 -> 4.5, 6-10 -> 3.7, 10-20 -> 4.1 = plateau), window min
    2.7, < 2 deg in 28 % of head-on passes; lab foes enter at 6.3 -> we win 69-77 % of first trades.
  perch defence: 40 % of first passes head-on after the reversal, approach_lead5 + pull (85 %) from ~11.6 deg lands
    ~9 deg (under-corrects), window < 2 deg in 5 %; trades even vs lab (9.1 / 9.1) [battery pdef 13.6 / 12.2].
  neutral: first passes are not gun trades (ATA > 20 deg at 4.8 kft, 0 damage); 95 % of damage in later turning
    passes -> head-on aim is not the neutral lever.
  perch attack: no head-on passes at all (tail chase) [real 0].
  b2b [real WhoAmI 4]: pull 6.6-9 -> 3.6 at entry; foe min 0.8 deg and 1.1 s under 2 deg vs our 0 s.
- Probe (hoprobe c57 vs bf_01 butterfly s750162285 blue): ho_pure stable_track 15 -> 4.7 deg by 3 kft, then
  gun_track track_lock holds 4.7-5.7 at 3.7-4.9 g, AoA 7-9, HCA 155-165 (crossing pass): residual = track lag on a
  crossing target, not the pull and not the AoA offset.
- CONCLUSION: the league head-on aim gap is NOT the initial-pull overshoot (battery headon only). It is (a) the ~4 deg
  plateau of the stable track / track_lock in butterfly (and b2b) head-on windows, which keeps us in the 0.75 tier
  while precise real aimers sit < 1 deg (1.0 tier, +33 % damage rate), and (b) the perch-defence reversal head-on
  arriving at ~9 deg after an under-correcting pull. Lab foes aim worse (6 deg) than real ones -> a dev screen needs
  a precise-aimer pool (R4 lab/archetypes/hx1.txt). No tree change made.

### 11-18 4 DEG PLATEAU PROBE (user "Probe the 4 deg plateau", probe only, no tree adopted)
- Tools: lab/r2_tools/aimsplit.py (body-frame split of the aim error: el = target above / below the nose, az = right /
  left; checked = ACMI ATA within 0.05 deg), approbe.py (first head-on window of several agents vs one opponent /
  seed side by side), mk_ap.py (probe variants -> my_agents/_sweep/finals/ap/), apcmp.py (paired first head-on pass,
  net = dealt - taken, bootstrap CI over opponents); pgeo.py now also logs window mean ATA us / foe.
- MECHANISM (traces c57 vs bf_01 s750162285, bf_13 s2616275761 butterfly):
  (a) crossing passes (HCA 150-165): ho_pure (stable) leaves a LATERAL error az +4.4 deg, wings ~level (roll +5,
      RollOff +74): stable mode does not bank onto the target plane -> pursuit lag plateau.
  (b) in the window gun_track (regulate / track_lock) rolls the whole RollOff in ~0.75 s (overshoots to -27), the
      error turns VERTICAL (target above the nose, el +4.6 -> +11): nose on target = flight path AoA (5-9 deg) below
      it, the LOS rotates upward as range closes and Nz lags Gtarget by ~1 s (Gt 9 vs Nz 4-6). Straight head-ons
      (HCA ~179) reach 1.2 deg at entry and then drift to 4 deg the same way; the lab archetype bf_13 flies the
      same design (ho_stable + identical gun_track) and drifts the same (1.1 -> 9.8).
- PANEL (lab/results/ap_*.jsonl): pd_opps (42) x butterfly 750162285 / 2616275761 x both sides, 45 s, first head-on
  pass, 164 paired games; c57 entry 4.29, window min 3.26 / mean 6.21, < 2 deg 0.29 s, net +17.3 HP:
  ap_st (stable kept 3,000-500 ft) net -8.7 [-10.6,-6.8] | ap_hpld2 / hpld5 / hpld10 (ho_pure lead 0.2 / 0.5 /
  1.0 s) -0.3 [-0.7,+0.2] / -1.1 [-2.2,+0.1] / -1.3 [-3.1,+0.9] | ap_ga1 / ga2 (window aim_above 100 / 200 ft)
  -0.3 [-1.3,+0.5] / -1.5 [-2.7,-0.3]. Window min / mean ATA unchanged or worse in all.
  Two-game probes only (worse in both, not paneled): ap_al4 / al35 (regulate pure 4,000 / 3,500-3,000 ft to
  roll-align before the window: aligned, but regulate under-pulls -> entry 5.2 / 3.3 vs 4.6 / 1.2), ap_ld2 / ld5 /
  gtld2 (lead in the window: <= 0.1 deg change), ap_hpreg (ho_pure regulate: entry 13-16 deg), doctrine g_min 1.5
  (no aim change).
- VERDICT: the plateau is set by the L2 guidance laws (stable = no bank onto a crossing target; regulate /
  track_lock = proportional under-pull + Nz lag) with the action keys already at their limits (g_full_ata_deg 20 =
  minimum, g_burst 1, track window 3,000 / 30 = maximum). No tree-level knob tested moves it; the head-on aim lever is
  closed for butterfly. Precise-aimer check (hx1) skipped: no candidate to check. c57 stays.

### 11-18 PERCH-DEFENCE REVERSAL PULL (user "Perch-def reversal pull")
- Passes (pg_c57, perch_offense red): 55 head-on passes in 84 games (35 games), mostly the FIRST gun pass at
  55-85 s (after the extension, not right after the reversal); 30 flown by approach_lead5 (regulate, lead 0.5,
  g_full_ata_deg 20) + doctrine pull: band 11.6 -> entry 8.6 deg; 25 by headon_stable_low (stable, foe > 800 ft
  below): 14.3 -> 9.7. pdef_mode has no ho_pure.
- Mechanism (trace c57 vs bf_25 s2813126450 red, aimsplit): climbing head-on (foe 2,600 ft above), error all
  vertical, wings aligned; regulate Gtarget = 9 g x ATA / 20 deg -> holding the ~4 g the pass needs leaves ~9 deg
  (= the plateau); the 7 g initial pull lasts 0.4 s (4,480 -> 4,000 ft) and buys 10.8 -> 8.6.
- Probes (lab/r2_tools/mk_pr.py -> my_agents/_sweep/finals/pr/, approbe.py --red): pr_hp / hp120 / hp8k (stable
  ho_pure in pdef_mode) MUCH worse on 3 passes (entry 14-30 vs 4.6-9.1 deg, RollOff +-86: stable does not bank);
  pr_aa3 / aa6 (approach_lead5 aim_above_ft 300 / 600 = bias against the regulate lag) entry -1 deg on 4 of 4.
- PANEL (pgeo --side red --dur 120, pd_opps x 2813126450 / 686818433, 35 paired first head-on passes):
  c57 entry 8.53 / window mean 13.07, net +10.6 | pr_aa3 7.72 / 11.82, net +13.9, dnet +3.3 [+1.7,+4.9] |
  pr_aa6 8.10 / 12.30, +0.3 [-5.7,+3.9]. All damage in the first 120 s per game unchanged (dealt 47.0 / 46.9,
  taken 41.8 / 42.5).
- DEV (chain252, detached PID 5908, 23:08): pr_aa3 vs c57, perch_offense red, pd_opps x lab/_chk/pr_dev.txt
  (6 fresh seeds, random 20261124, no collisions), --fast -> lab/results/pr_dev.jsonl, marker pr_dev.done.
  DEV RULE (pre-registered): to a fresh gate only if dpts >= 0 with opp-CI upper > 0, flips + >= flips -, deckL
  not > +2, dHP >= 0; else drop. Change is pdef_mode only -> identity outside perch defence by construction
  (re-check at gate).
- 11-18 23:47 DEV RESULT (chain252, exit 0, 504 games): c57 172-0-71-9X 2.048 pts/g HP +30.4 deckL 1 | pr_aa3
  173-1-69-9X 2.063, HP +30.8, deckL 1 | dpts +0.016 opp-CI [-0.071,+0.107], dHP +0.4, flips +12 / -11, 72 games
  identical. Dev rule PASSES on every clause, but the effect is ~0 (first-pass +3 HP does not reach the result).
  Gate not launched (awaiting user).
- 11-19 GATE RULE (user "Run gate overnight"; pre-registered before any gate game, = gate 2 rule): pr_aa3 vs c57 on
  full vbroad7 (166) x lab/_chk/pr_gate.txt (8 fresh seeds, random 20261125, no collision with any lab/_chk or
  lab/results seed), defender (perch_offense red), --fast, 1,328 paired games. PASS = dpts opp-CI lower > 0 AND
  dHP > 0 AND hard-deck L <= base + 2 AND identity outside perch defence (prid_*.jsonl on nl_opps: neutral, butterfly
  both, perch attacker, b2b; every game identical). chain253 -> lab/results/pr_gate.jsonl, marker pr_gate.done.
  Score: PYTHONPATH="lab;lab/r2_tools" python lab/r2_tools/pdscore.py lab/results/pr_gate.jsonl --base c57_nostab
  (and each prid_*.jsonl).
- 11-19 10:45 GATE RESULT (chain253 exit 0, 0 errors / stale; 1,328 paired defender games, full vbroad7 x pr_gate):
  c57 905-7-354-62X 2.050 pts/g HP +33.9 deckL 3 | pr_aa3 903-13-353-59X 2.050 HP +34.3 deckL 3.
  dpts +0.000 opp-CI [-0.053,+0.052] cell-CI [-0.047,+0.048] FAIL; dHP +0.3 PASS; deckL 3 <= 3 + 2 PASS; identity
  outside perch defence (prid: neutral 24, butterfly 24, perch attacker 12, b2b 48 all identical) PASS.
  Flips +58 / -60, 427 games identical. -> VERDICT: FAIL (clause 1). The +3 HP first-pass gain does not reach the
  result (same as dev). RECOMMENDATION (user decides): drop pr_aa3; c57_nostab stays.

### 11-19 ADAPTIVE AIM RECIPE PROBE (user "test the adaptive opponent's aim settings on c57 now")
- Source: lab/reds/red_adaptive_like_v4.yaml (tick-level refit of the real training-centre adaptive) holds 0.9-2.9 deg
  in head-on gun windows with in_gun_envelope 3,500 ft / 12 deg + is_head_on 155 -> pure, g_burst 0, aim_above 750
  (doctrine defaults otherwise). Commanded G ~ angle to the AIM POINT (docs/REFERENCE.md), so +750 ft inflates the
  error against the vertical LOS lag behind c57's ~4 deg plateau; 11-18 probes only tried +100 / +200.
- Variants (lab/r2_tools/mk_ad.py -> my_agents/_sweep/finals/ad/, validator PASS; one node before gun_track in
  bfly_mode only): ad_x (exact), ad_gb1 (g_burst 1), ad_a5 / ad_a10 (aim 500 / 1,000), ad_3k (envelope 3,000 ft).
- Traces (approbe): bf_01 s750162285 crossing pass (HCA < 155 soon): ad_x / gb1 window mean 14.5 / 13.9 vs c57 12.4,
  ad_gun regulate only 1.8-2.6 g at RollOff +47..+61 (no bank) -> worse. bf_13 s2616275761 straight head-on: c57
  mean 2.5 / < 2 deg 0.60 s / dealt 63.8 | ad_x 3.1 / 0.30 / 59.9 | ad_a10 2.3 / 0.80 / 66.1.
- PANEL = the 11-18 butterfly aim panel (pd_opps 42 x 750162285 / 2616275761 x both sides, 45 s, apcmp first
  head-on pass vs lab/results/ap_c57_nostab.jsonl). READ-OUT RULE (set before the panel): a variant goes to a league
  dev screen only if dnet opp-CI lower > 0 AND window < 2 deg dwell >= c57's; otherwise the recipe is closed.
- 11-19 11:23 PANEL RESULT (840 games, 0 errors; 163 paired first head-on passes; c57 entry 4.29, window mean 6.21,
  < 2 deg 0.29 s, net +17.3): ad_x dnet -5.5 [-6.9,-3.9] (< 2 deg 0.09 s) | ad_gb1 -6.7 [-8.4,-4.9] | ad_a5 -2.5
  [-3.8,-1.2] (0.16 s) | ad_a10 -8.9 [-10.6,-7.1] (0.05 s) | ad_3k -7.4 [-9.0,-5.9]. Window mean ATA worse in all
  (7.3-8.5 vs 6.2). Split by HCA (150-165 / 165-172 / 172-181): worse in every band, incl. straight passes (ad_a5
  best: -3.9 / +0.1 / -3.9). -> VERDICT: rule fails for every variant; the adaptive recipe does NOT transfer to c57
  (its 0.9-2.9 deg came from its own pass geometry). Aim-offset family closed (+100 / 200 / 500 / 750 / 1,000 ft).
  c57 unchanged. Remaining head-on aim path: reverse-engineer real precise aimers from replays (R3 / R4 live, scrims).

### 11-19 22:00 REAL-REPLAY AUDIT, ALL FOUR SCENARIOS + c57 SCRIMS (user "Analyze all four scenarios ... implement and validate")
- Tools: lab/r2_tools/realscan.py (1,099 real replays -> lab/results/real/all.jsonl), realagg.py (outcome tables),
  realp2.py (post-merge vertical choice vs next pass), realrec.py (damage after deck recoveries), bfprobe.py (lab
  version of realp2), trace1.py (one lab game -> ACMI). Representative of c57: R3 butterfly (V23 = c57 bfly subtree),
  R4 b2b (c54 b2b = c57), 11-18/19 scrims (c57). R1 neutral = V14 (dead lineage), R2 perch = V20 (pdef changed since).
- Stage-1 vs full field: neutral 182-0-54 (V14), perch 200-35 (att 117-0, def 83-35), butterfly 199-37-4X, b2b
  214-2-24. Losses concentrate on top teams (The_Chase, maechuri_6, Wild_Turkey, WhoAmI, GH_StR, CITYHUNTER).
- c57 scrims 11-18/19: 29 W / 13 L. Losses: Secret_JUJU neutral 0-4 (2nd scrim, same seeds as a 4-0 -> they adapted),
  maechuri_6 perch 0-4 (att + def), Friendly_NAVER bfly 1 L, WT perch att 1 L.
- ROOT CAUSES (each seen in replays with our node labels):
  R1 BUTTERFLY POST-MERGE ZOOM: after an even first pass c57 keeps pulling in its own vertical (press_always /
     one_circle_slow, pure aim 0); nose up at the merge -> zoom 15 -> 20 kft, 375 -> 210 kt; foes that split-S keep
     375 kt and win pass 2 on nose position (entry ATA ours 17-35 vs theirs 1-12). Real R3 (233 games, realp2):
     UP vs DOWN P2 20-26 (top teams 6-15, field 14-10); DOWN / LEVEL vs DOWN 58-7; UP vs UP / LEVEL 59-2.
     Lab (bfprobe, pd_opps x 3 seeds x 2 sides): UP vs DOWN 21-12 - lab foes do not punish it; DOWN vs UP 0-14 comes
     from mx10 (our own c14 mutants, 10 of 14) - a self-play artefact; real DOWN vs UP 10-2.
  R2 DECK-GUARD EXPLOIT: top foes fly below our guard floors (deck_guard 2,500 ft / 2.5 s lookahead, fast guard
     3,500 ft at > 520 kt): Secret_JUJU at 2,300 ft / 300 kt, maechuri_6 perch defender at 2,000 ft / 750 kt.
     Our recovery aims 4,000 ft above the foe -> with the foe behind it loops over the top at 200-250 kt and they
     shoot up at 15-20 deg (20 deg tier after 60 s). c57 scrims: 322 of 400 HP taken in neutral and all 4 neutral
     + 4 perch losses follow a recovery (realrec); full league only ~5 % of damage.
  R3 FIRST-PASS AIM: precise foes 0.1-1.2 deg vs our 2-7 -> lose the opening trade by 10-20 HP (bfly / b2b).
     Closed lever (11-18 / 19 probes); not retried.
- PRIORITY: R1 first (clean mechanism, top-team head-to-heads, bfly = 4 of 16 games per pairing, change local to
  bfly_mode), then R2 (all scenarios, crash risk -> needs deck-loss accounting), R3 closed.

### 11-19 BUTTERFLY POST-MERGE SLICE (R1), dev screen
- Variants (lab/r2_tools/mk_pm.py -> my_agents/_sweep/finals/pm/, validator PASS): one node in bfly_mode before
  overshoot_control: merged 6,000 ft AND NOT closing 100 fps AND nose_far 90 AND NOT low_altitude 4,000 / 6 s
  [AND foe_diving 50 fps] -> pure, g_burst 1, aim_above_ft A (aim below the foe = nose-low post-merge turn).
  pm_d3 (A -3,000, foe_diving), pm_d5 (-5,000, foe_diving), pm_a3 (-3,000, no foe_diving gate), pm_d3c (pm_d3 in a
  3 s commit). Trace pm_d3 vs bf_05 s104806783 blue: pitch +34 -> -33 in 3 s, 316-339 kt vs c57 273-298.
- DEV (chain254, detached PID 19584): butterfly --both --fast, lab/_chk/pd_opps.txt (42) x lab/_chk/pm_dev.txt (4
  fresh seeds, random 20261120, no collision with lab/_chk or lab/results) -> lab/results/pm_dev.jsonl.
  DEV RULE (pre-registered before any dev game): lead = best dpts variant with dpts >= 0, flips + >= flips -, dHP
  >= 0, deckL <= base + 2; pool groups reported (mx10 separately: self-play artefact above). None -> R1 closed.
  GATE (fresh lab/_chk/pm_gate.txt, 8 seeds, full vbroad7 both sides): PASS = dpts opp-CI lower > 0 AND dHP > 0 AND
  deckL <= base + 2 AND identity outside butterfly (neutral, perch both roles, b2b on nl_opps).

### 11-19 NEUTRAL DECK-GUARD EXPLOIT (R2), probe -> dev -> gate
- New GENERIC archetypes (not replay-fitted): lab/archetypes/a6_deckhug_2300.yaml / _3000.yaml = stay low and fast
  (lead, aim_alt 2,300 / 3,000 ft) while the foe is > 1,200 ft above, gun_track in the envelope, own guard 2,000 ft /
  4 s. Trace c57 vs a6_deckhug_3000 s3690127973: the exact real cycle (press dive -> recover_hard_deck -> +53..+63
  pitch zoom at 210-220 kt -> shot from below at ATA 16-18); c57 lost 3 of 4 single games to the two archetypes.
- Variants (lab/r2_tools/mk_dk.py -> my_agents/_sweep/finals/dk/, neutral_mode only, validator PASS): dk_a15 (recover_*
  aim_above 4,000 -> 1,500), dk_alt (recover_* aim_alt_ft 4,500 instead), dk_lp (shallow press at a low foe), dk_lpalt.
- PROBE (lab/results/dk_probe.jsonl, neutral --both --fast, lab/_chk/dk_probe_opps.txt = a4_press_a_deck2500 / 3500,
  a5_dive_b / c, a6_deckhug_2300 / 3000 x lab/_chk/dk_dev.txt 4 fresh seeds, random 20261121): deck-biased by design.
  Interim (48 / 48 paired): c57 26-0-22 1.625 pts/g | dk_a15 36-0-4-8X 2.250, deckL 2 | dk_alt 36-0-0-12X 2.250,
  deckL 0, 12 no-contact games (0 pts).
- DEV RULE (pre-registered before the dev): neutral --both --fast, lab/_chk/pd_opps.txt (42) x dk_dev (4) = broad
  pool, no deck family. Lead = best dpts variant with dpts >= -0.03, flips + >= flips - - 3, deckL <= base + 2,
  X (no contact) <= base + 3; ranked by the probe gain. GATE: vbroad7 (166) x lab/_chk/dk_gate.txt (8 seeds,
  drawn after dk_dev; sides alternate by seed = league format; one lead): PASS = (a) dpts opp-CI lower > -0.03 (NON-INFERIORITY: the exploit is absent from
  vbroad7) AND dHP >= 0 AND deckL <= base + 2 AND X <= base + 5; (b) deck family (dk_probe_opps x dk_gate) dpts
  cell-CI lower > 0; (c) identity outside neutral (butterfly, perch both roles, b2b on nl_opps).

### 11-19 23:55 PERCH-ATTACK DIVE-RUNNER (R4), probe -> dev -> gate (registered before any probe score)
- Real evidence: c57 scrims vs maechuri_6 11-19, perch ATTACK 0-2 (s3138421709, s4103905860, near-identical
  traces). Start 5-6 kft behind at +110 kt. The defender extends (AB) in a -16..-20 deg dive; its sink passes 200 fps
  at ~5 s, which turns OFF the root rd_chase (rundown = max thrust) through NOT(foe_diving 200 AND merged 6,000) -
  written for a split-S break (mk_r4.py k7: "a runner only sinks 50-110 fps"). press_always (pure, doctrine power
  schedule) holds ~480 kt at the same pitch while the foe goes 340 -> 780 kt; range 3.9 -> 12.5 kft; rd_chase only
  returns beyond 6 kft (too late), fast_deck_guard keeps us at 3,500 ft over its 2,000 ft level-off; at ~55-60 s it
  loops up (+69..+78 pitch) and wins the head-on pass from above (we climb +60..+73 at 400-430 kt): -64 / -60 HP.
  Root cause = the dive exclusion cannot tell a dive-run from a split-S. Perch attack was 117-0-1X in stage 1, so
  the fix must not cost the strength (most defenders break, few run).
- New GENERIC archetypes lab/archetypes/a7_diverun_a / b / c.yaml (not replay-fitted): under attack extend (AB)
  with aim_alt 2,000 / 4,000 / 6,000 ft; beyond 11 / 10 / 9 kft a lead reversal aiming 4,000 ft above; gun_track in
  the envelope. Trace c57 vs a7_diverun_a s359706684: same opening (press_always at -17 deg 450 kt vs foe 520 -> 800,
  range 4.6 -> 11 kft, recover_fast_dive at 4 kft, reversal at 60 s); c57 won that one later (weaker archetype exit).
- Variants (lab/r2_tools/mk_rd.py -> my_agents/_sweep/finals/rd/, ROOT rd_chase only = perch offense; validator PASS):
  rd_c100 (exclusion needs closing >= 100 fps too: a split-S closes, a run opens), rd_b45 (needs foe_banked 45),
  rd_nod (no exclusion, control).
- PROBE lab/results/rd_probe.jsonl: perch_offense --side blue --fast, a7_diverun_a / b / c x lab/_chk/rd_probe_seeds.txt
  (8 fresh, random 202611194, no collision with lab/_chk, lab/seeds, lab/*.txt, lab/results). Information only.
- DEV RULE (registered now): perch_offense --side blue --fast, lab/_chk/pd_opps.txt (42) x lab/_chk/rd_dev_seeds.txt (4)
  = broad pool of defenders. Lead = best probe-gain variant with dpts >= -0.03, flips + >= flips - - 2, dHP >= -2,
  deckL <= base + 1. GATE (one lead): vbroad7 x lab/_chk/rd_gate_seeds.txt (8 fresh) perch_offense blue: (a) dpts
  opp-CI lower > -0.03 AND dHP >= -1 AND deckL <= base + 1 (non-inferiority: few runners in vbroad7); (b) a7 family x
  rd_gate seeds dpts cell-CI lower > 0; (c) identity in perch_defense / neutral / butterfly / b2b (only the root
  rd_chase changes, so expected byte-identical outside perch offense).

### 11-20 00:10 R1 dev VERDICT (FAIL -> R1 closed in lab) + new scrims 11-19 22:19 / 23:32 / 23:40
- pm_dev complete (1,680 rows, 336 paired per variant): pm_d3 dpts -0.071 [-0.256, +0.113] dHP -3.0 flips +34 / -38;
  pm_d5 -0.071 dHP -3.4; pm_a3 -0.048 dHP -4.6 flips +41 / -39; pm_d3c -0.021 [-0.214, +0.173] dHP -3.4 flips
  +40 / -35. Every variant dHP < 0 -> registered dev rule FAILS for all; R1 closed (no gate run, chain255 unused).
  Pools: rf9_v -0.17 .. -0.43 and mut9_v -0.38 .. -0.47 for all variants (HP -9 .. -16 on rf9_v); mx10 positive
  (+0.04 .. +0.38) = the self-play artefact noted before. The real UP-vs-DOWN gap stays a real-only observation.
- New scrims (lab/results/real/scrim.jsonl, 32 games): Wild_Turkey b2b 1-3, Wild_Turkey butterfly 3-1, maechuri_6
  neutral 2-2 (both wins = maechuri hard deck; one loss = OUR hard deck, s3824149955 red).
  * WT (b2b + bfly): pass 1 even or slightly lost (we take 60-83, deal 58-80; their ATA 0.4-1.0 vs our 1.8-3.9),
    pass 2 lost on nose position: WT slow (198-240 kt) and tight, our entry ATA 10-17 (0 damage before 60 s) vs
    their 6-7. = R3 aim / turn gap (closed lever), no new mechanism.
  * maechuri_6 neutral s3824149955: exact R2 cycle (press dives at a 1,600-2,900 ft foe, recover_hard_deck, +36..+44
    zoom at 235-300 kt, -30 HP from below at 67 s); at 77-82 s press_always at -76 deg / 284 kt -> recover_deck_stab
    at 3,040 ft, recover_hard_deck at 1,790 ft, hard deck at 82 s. s1917832445 blue L: press_always 0-99 at a
    1,478 ft foe. R2 evidence +2 games (dk_dev running).
- PROBE RESULT (96 / 96): c57 19-0-5 2.375 pts/g HP +74.4 | rd_c100 = rd_b45 = rd_nod 24-0-0 3.000, HP +100.0 (no
  damage taken in any game), dpts +0.625 opp-CI [+0.375, +1.125], flips +5 / -0. Tie on probe gain -> TIEBREAK
  (registered before any dev row is read): dev dpts, then dev dHP, then the smaller change (rd_c100, rd_b45, rd_nod).
- DEV launched 11-20 00:37: chain258.ps1 detached -> lab/results/rd_dev.jsonl, marker rd_dev.done.

11-20 02:05 rd DEV (perch_offense --side blue, pd_opps 42 x rd_dev 4 seeds, n 168 each): c57 156-0-8-4X 2.786 HP +87.9 deckL 3.
  rd_c100 dpts -0.018 [-0.107,+0.071] dHP -0.2 flips +3/-4 deckL 2 ; rd_b45 dpts +0.000 [-0.089,+0.089] dHP +2.3 flips +3/-3
  deckL 2 ; rd_nod dpts +0.000 dHP +0.8 flips +3/-3 deckL 2. All pass the DEV rule; probe gain equal (+0.625) ->
  tiebreak dev dpts (b45 = nod > c100) then dev dHP (b45 +2.3 > nod +0.8) => LEAD rd_b45. Gate chain259 launched 02:06 (PID 11432).

11-20 02:30 dk DEV (neutral --both --fast, pd_opps 42 x dk_dev 4, n 336 each): c57 264-0-40-32X 2.357 HP +61.6 deckL 2
  timeout 64 | dk_a15 334-0-2-0X 2.982 HP +96.0 deckL 2: dpts +0.625 opp-CI [+0.393,+0.875] cell-CI [+0.446,+0.821]
  dHP +34.4 flips +70/-0 | dk_alt 330-0-4-2X 2.946 deckL 4: dpts +0.589 [+0.375,+0.821] dHP +33.2 flips +66/-0.
  Both pass; probe gain tied (2.250) -> dev dpts => LEAD dk_a15. Mechanism: 32 of 70 flips = c57 no_contact X at
  100/100 HP (recover loop vs low flyers: dive, guard, +4,000 ft zoom, never in guns), all -> kills; rest L(timeout /
  health) -> W. Flips by pool: mx10 +46, mut9_v +12, rf9_v +8 (rf_33 all 8), adv9_v +4; bf9_v 0. Same pattern as real
  Secret_JUJU 0-4 / maechuri neutral losses. Gate chain257 launched 02:31 (-Workers 6), rd gate running in parallel.

11-20 07:12 MACHINE REBOOT killed chain257 / chain259 mid-run; relaunched 07:16 (league.py resumes by hash).
11-20 07:20 GATE PARTS SCORED:
- rd_b45 (b) a7 family x rd_gate: c57 18-0-6 2.250 | rd_b45 24-0-0 3.000 HP +100: dpts +0.750 cell-CI [+0.250,+1.250]
  flips +6/-0 => PASS. (a) vbroad7 x rd_gate (n 1328): dpts +0.005 opp-CI [-0.005,+0.016] dHP +0.5 deckL 5 vs 4
  (<= base + 1) flips +4/-2 identical 1204 => PASS. (c) identity pending.
- dk_a15 (b) deck family x dk_gate (n 96): c57 54-0-40-2X 1.688 | dk_a15 70-0-10-16X 2.188 deckL 6: dpts +0.500
  cell-CI [+0.125,+0.938] dHP +51.7 flips +20/-4 => PASS by the clause. BUT all 6 deckL = seed 2616275762, t 49.9 s,
  both sides, deck2500 / deckhug_2300 / deckhug_3000: descending mirror scissors, deck_guard fires at 3,442 ft
  -46 deg 368 kt with the foe level and behind (ATA 113); recover_hard_deck aiming 1,500 ft above the foe gives a
  sideways lift vector (-46 -> -19 deg in 5 s) -> deck. c57 (4,000 ft) bottoms at 1,690 ft. Also deckhug_2300:
  c57 12 L -> dk_a15 12 no-contact X (still 0 pts). (a) vbroad7 pending (1065 / 2656 at reboot).
- REFINEMENT dk_s15 (mk_dk.py): ONLY recover_deck_stab (foe >= 1,000 ft below = the exploit branch) 4,000 -> 1,500;
  deck_guard / fast_deck_guard keep 4,000. One-line diff vs c57. Developed on gate evidence -> needs its own FRESH
  gate seeds. Dev screen (chain260): dk_probe + dk_dev pools on dk_dev seeds, c57 rows reused. Rule: same DEV RULE
  as dk; adopt over dk_a15 only if dev dpts >= dk_a15 - 0.05 AND deckL <= dk_a15.
- 07:40 dk_s15 probe interim: deck2500 still 8 L (= c57) -> the exploit fix is in recover_hard_deck (deck_guard) too,
  the same node that crashed. dk_s15 STOPPED (my chain260 run killed at 10 probe rows).
- Real crash check, maechuri neutral s3824149955 (our L, hard_deck 82 s): recover_deck_stab fires at 3,243 ft -64 deg
  275 kt, foe 1,400 ft below and BEHIND (ATA 93): pitch -64 -> -86 (roll toward a rear aim point) then too slow a
  pull. c57 (4,000) crashed there; a lower aim would pull even less. Common factor of both crashes = foe off the nose.
- NEW dk_n15 (mk_dk.py nose_split): every neutral recover_*: aim 1,500 ft above the foe while NOT nose_far 60 (foe
  ahead = the exploit geometry: we dive at it), else c57's 4,000 (foe off the nose: steep pull). Threshold = condition
  default 60, not tuned. Screen chain260 -Cand dk_n15 (probe + dev, dk_dev seeds) launched 07:50.
- REGISTERED NOW (before any dk_n15 score):
  DK CHOICE: dk_n15 must pass the dk DEV RULE and fix the probe exploit (probe dpts > 0). Prefer dk_n15 over dk_a15
  when dev dpts >= dk_a15 - 0.05 AND probe dpts >= dk_a15 - 0.125 (it removes the crash geometry); else dk_a15.
  COMBINED c58_deckrun = c57 + rd_b45 root edit + chosen dk edit (disjoint subtrees). GATE on lab/_chk/c58_gate.txt
  (8 seeds, random 202611201, no collision with 1,753 used seeds) vs c57: (a) neutral vbroad7 opp-CI lower > -0.03,
  dHP >= 0, deckL <= base + 2, X <= base + 5; (b) neutral deck family cell-CI lower > 0 AND deckL <= base + 2;
  (c) perch_offense --side blue on nl_opps x fm1_perch: c58 IDENTICAL to rd_b45 (its perch gate already passed);
      [amended 07:55 before any run: cheaper and sharper than re-running vbroad7 perch]
  (d) identity vs c57 on nl_opps in butterfly / b2b / perch --side red.
11-20 08:01 rd_b45 GATE (c) identity on nl_opps: perch defence 12/12, neutral 96/96, butterfly 24/24, b2b 48/48 games
  IDENTICAL to c57 => rd_b45 PASSES ALL GATE CLAUSES (a) (b) (c). Adopt into the combined candidate.
- 08:05 dk_n15 probe interim (32 / 48): deck2500 6 L / 2 W (dk_a15 8 W, c57 8 L), deckhug_2300 2 W. Cause: commit
  re-ticks its child, so the inner nose_far selector switches back to 4,000 when the nose passes the low foe mid-pull.
  dk_n15 FAILS the probe purpose; screen stopped.
- NEW dk_c15 (mk_dk.py nose_commit): twin commit before each neutral recover_* commit (same gates + NOT nose_far 60,
  aim 1,500, action *_lo, commit *_ahead, 3 s). A commit whose child fails HOLDS its command to the end of duration_s,
  so the low aim is latched from entry. Foe off the nose at entry -> c57's 4,000 commit. Same DK CHOICE rule as
  registered for dk_n15 (dk_c15 takes its place). Screen chain260 -Cand dk_c15 launched 08:07 (6 workers).
- 08:30 dk_c15 traces: crash seed 2616275762 vs deckhug_2300 = c57's outcome (no deck, L 96.5 s) OK; but vs deck2500
  s4031254522 = c57's L 252.5 s (dk_a15 W 138.6 s). Guard entries in the exploit have ATA 37-123 deg (dk_a15 trace:
  78 / 123 / 46 / 37 / 73 / 76; c57: 70-111) -> nose position does NOT separate exploit from crash. dk_c15 screen stopped.
  Separator found = TIME TO DECK at guard entry (z - 1,000) / sink: crashes 5.5 s (dk_a15 gate: 3,442 ft, 447 fps) and
  5.4 s (real maechuri: 3,243 ft, 417 fps); exploit entries 6.3-12.6 s (both traces).
- NEW dk_t15: dk_c15 twin commits gated by NOT low_altitude(floor 1,000 = deck, lookahead 6 s), i.e. the latched
  1,500 ft recovery only when >= 6 s from the deck at the current sink; else c57's 4,000. 6 s = round time-to-impact
  margin (not fitted to a score). Same DK CHOICE rule (dk_t15 takes dk_n15's place). Screen chain260 -Cand dk_t15 08:33.
- 08:45 dk_t15 traces: crash seed 2616275762 vs deckhug_2300 = no deck, L on timeout 44.7 : 100 (c57 L 0 : 100 at 96.5 s, dk_a15 hard deck 49.9 s); vs deck2500 s4031254522 = W 225.8 s (dk_a15 W 138.6, c57 L 252.5). Mechanism works both ways.
- 08:50 dk_t15 PROBE (48): 38-0-2-8X 2.375 HP +68.3 deckL 0: dpts +0.750 cell-CI [+0.250,+1.250] dHP +58.8 flips +12/-0
  (dk_a15 +0.625 deckL 2 flips +12/-2; c57 26-0-22). Probe purpose met (deck2500 fixed). Dev pool running.
- 09:00 SCRIM AGENT for Secret_JUJU (user request): my_agents/_sweep/finals/c58_deckrun.yaml = c57 + rd_b45 + dk_t15
  (mk_c58.py dk_t15; tools/validate_agent.py PASS; diff = rd_b45 U dk_t15, disjoint; base == c57). NOT the gated
  submission: dk_t15 dev 85 / 336, c58 gate not run. Scrim = real test of the neutral deck fix vs the team that
  exploited c57 0-4 (11-19 20:45).
11-20 09:39 dk_t15 DEV (pd_opps x dk_dev, n 336): 330-0-4-2X 2.946 HP +95.0 deckL 2 (= base): dpts +0.589 opp-CI
  [+0.375,+0.804] cell-CI [+0.429,+0.786] dHP +33.4 flips +66/-0 (pools: mx10 +1.232, mut9_v +1.125, adv9_v +0.250,
  rf9_v +0.167, bf9_v 0). PASSES the dk DEV RULE. DK CHOICE: dev 0.589 >= 0.625 - 0.05 AND probe 0.750 >= 0.625 - 0.125
  => dk_t15 (removes the crash geometry). dk_a15 fallback gate stopped at 1,5xx / 2,656 (moot).
  c58_deckrun (c57 + rd_b45 + dk_t15, already built 09:00 for the Secret_JUJU scrim) GATE chain261 launched 09:41,
  10 workers, registered clauses (a)-(d) on lab/_chk/c58_gate.txt.

### 11-20 12:40 REAL c58 SCRIM vs Secret_JUJU (11-20 09:26, neutral 4 seeds) = 0-0-3-1X, no damage dealt
- c58 flew (replay nodes recover_hard_deck_lo). Same 4 seeds as c57's 4-0 (11-19 11:58) and 0-4 (11-19 21:26). Losses
  later (hit at 207 / 227 / 232 s vs c57 90-115 s) but still 0 pts. Also 11-20 06:56 perch scrim (c57): att 2-0, def 1-1.
- MECHANISM (all 4 games, 50 s windows): both reach 2,500-3,000 ft by 50-100 s, then a LEVEL turn fight at ~280 kt.
  The foe holds 2,100-2,500 ft = UNDER our neutral guard floor (low_altitude 2,500 ft / 2.5 s). press_always dives at
  it, deck_guard(_ahead) climbs (+20..+29 pitch), repeat: 35-59 % of every window in recover_*. Our ATA 75 -> 100-122,
  theirs 75 -> 36-46; shot at the 30 deg tier after 180 s. ROOT CAUSE R2b = guard floor above the low fighting band
  (sanctuary 1,000-2,500 ft); dk_t15 only removed the big zoom, not the porpoise.
- Lab reproduces: c58_gatedeck vs a6_deckhug_2300 2-0-4-10X (c57 8-0-8); NEW generic archetypes
  lab/archetypes/a8_lowturn_1800 / _2300.yaml (press, then LEVEL lead turn at the band over an own guard band-500 ft /
  5 s; NOT replay-fitted): c58 vs lt2300 dk_dev s4031254522 / s2262575165 = 2 no-contact X (our ATA 83-106 vs 44-64 =
  the real picture); vs lt1800 s2262575165 c58 HARD DECK 254 s (recover_* aim point tied to the foe's horizontal
  position: foe abeam -> the recovery turns instead of pulling, nose -54 -> -67 at 2,650 ft). Second flaw noted, no
  DSL wings-level pull exists; not addressed here (c57 broad deckL 2 / 336).
- gate (b) c58_gatedeck PASS: dpts +0.562 cell-CI [+0.062, +1.062] deckL 0 vs 2 (flips +28 / -10).
- Variants (mk_dk.py, on top of dk_t15 = c58 neutral, validator PASS): lf15 (guard 1,500 / 5 s), lf18 (1,800 / 4.5 s),
  lvl30 (foe >= 300 below AND us < 3,500 -> pure, aim_alt 3,000, before press_always).
- REGISTERED NOW (before any lf game): PROBE neutral --both --fast lab/_chk/lf_probe_opps.txt (dk family + a8 x2) x
  dk_dev, base dk_t15 (c57 shown): a variant goes to DEV only if (i) dpts > 0 on the low-band trio (deckhug_2300,
  lowturn_1800, lowturn_2300), (ii) whole-probe dpts >= 0, (iii) whole-probe deckL <= dk_t15's. DEV = pd_opps x dk_dev
  vs dk_t15 with the dk DEV RULE (dpts >= -0.03, flips + >= flips - - 3, deckL <= base + 2, X <= base + 3); lead =
  best probe-trio gain among dev passers; ties -> dev dpts, then smaller change (lf15 / lf18 = 4 numbers, lvl30 1 node).
  GATE (lead into c59 = c58 + lead edit): fresh 8 seeds, same clauses as the c58 gate vs c58, plus (b') a8 pair
  cell-CI lower > 0.
- 13:05 pu30 (mk_dk.py emergency_pull: dk_t15's < 6 s recover_* commits aim_alt_ft 30,000 = near wings-level pull) single
  games: vs lt1800 s2262575165 no deck crash but L health 251 s (dk_t15 hard deck 254 s); vs deckhug_2300 s2616275762
  L timeout 38.3 (dk_t15 44.7). Crash avoided, outcome unchanged -> not screened yet (info only).
- 13:05 SCRIM AGENT for Wild_Turkey (user request): c58_deckrun.yaml unchanged (sha256 7d1430f3...). c58 = c57 outside
  perch attack / neutral (gate identity (d) pending); WT scrims so far were b2b / butterfly.
- 14:02 lf PROBE (lf_probe_opps 8 x dk_dev, both, n 64 each, base dk_t15 44-0-8-12X 2.062 deckL 2): lf15 56-0-2-6X 2.625
  dpts +0.562 cell-CI [+0.188,+0.938] flips +12/-0 deckL 2; lf18 56-0-2-6X +0.562 [+0.094,+1.031] flips +14/-2 deckL 2;
  lvl30 48-0-2-14X +0.188 [-0.281,+0.656] flips +10/-6 deckL 2. TRIO (deckhug_2300, lowturn_1800/2300, n 24): dk_t15
  1.000 | lf15 2.250 (+1.250) deckL 0 | lf18 2.000 (+1.000) | lvl30 1.250 (+0.250). deckhug_2300: dk_t15 2-0-2-4X ->
  lf15 / lf18 8-0-0. All three pass (i)-(iii) -> DEV chain263 (lf15, lf18, lvl30) launched 14:05, 6 workers.
  lf15's 2 deck L = deckhug_3000 (one cell, both sides?) -> trace pending.
- 14:07 chain263 first launch FAILED (PowerShell -File passed "lf15,lf18,lvl30" as ONE string; 336 errors, no rows
  written); fixed (split on commas), relaunched 14:09: 1,008 games (lf15 / lf18 / lvl30 x pd_opps x dk_dev, 6 workers).
- lf15 deck L trace (deckhug_3000 s4031254522, mirror sides = 1 game): merge at 3,509 ft, press_always follows the
  foe into a steepening dive (+1 -> -12 -> -28 -> -44 -> -54 deg, ~16 deg/s), guard fires at 2,810 ft (dk_t15's own
  trajectory: 3,320 ft); recover_hard_deck with the foe abeam (ATA 97) pitch -54 -> -13 in 4 s -> deck at 67 s.
  dk_t15 in the same game bottoms at 1,177 ft (thin margin there too). Tested single-game fixes: lf15p (+ emergency
  aim_alt 30,000) W 238.6 s bottom 1,077 ft; lf15q (+ g_burst 1.0) identical pitch rates (bottom 1,080) -> the pull is
  limited by the airframe / guidance, not by bank or g_burst. No self-pitch condition in the DSL; an OR'ed time guard
  low_altitude(1,000, 7 s) would fire ~0.2 s earlier (dive steepening) -> not pursued. lf15 deckL = dk_t15 deckL on
  the probe; broad crash rate is read from DEV. lf15p / lf15q / pu30 = info only, not screened.

### 11-20 14:40 c58 GATE VERDICT = FAIL (clause (a) deckL) -> c58 NOT adoptable; c57_nostab stays
- (a) vbroad7 x c58_gate (n 1328): c57 1121-13-143-51X 2.542 HP +63.0 deckL 7 | c58 1259-1-58-10X 2.845 HP +85.4
  deckL 38: dpts +0.303 opp-CI [+0.217,+0.394] dHP +22.4 X 10 <= 56 flips +173/-35 BUT deckL 38 > base + 2 = 9 => FAIL.
  Pools: mx10 +0.750 (+140/-28), mut9_v +0.445, rf9_v +0.052, adv9_v +0.031, bf9_v 0. (b) PASS (+0.562 [+0.062]).
  (c) perch att = rd_b45 12/12 identical. (d) pdef 12/12, bfly 24/24, b2b 48/48 identical to c57.
- Deck L: 28 = seed 3707437927 blue vs mx10 (+ rf_09) at 47.6-48.4 s, c57 W in all; rest mut9_v 2515640547 /
  3796019832 / 1358639648, bf_17. Trace mx_22: guard fires ~3,330 ft in a STEEPENING dive (-33 -> -50) ~6.0 s from
  the deck -> dk_t15's LATCHED 1,500 ft twin holds 3 s -> strong pull at ~2,000 ft -> deck 47.6 s (c57 bottom 1,318).
- FIX dk_t15s (mk_dk.py nose_split with the dk_t15 time gate, gentle branch renamed *_lo): one commit per recover_*,
  child selector [NOT low_altitude(1,000, 6 s) -> aim 1,500 ; else original 4,000], re-ticked every tick (the latch
  was only needed for dk_n15's nose gate; time-to-deck is monotone in a dive). lf15s = dk_t15s + guard 1,500 / 5 s.
  Single games (mx_22 crash / deck2500 / deckhug_3000 / deckhug_2300 s2616275762 / lt1800 s2262575165):
  dk_t15s W W W X L ; lf15s L(deck 142 s: gun_track dive at a climbing foe, foe passes behind) W W W L(deck).
  *sp (+ pu30 emergency aim_alt 30,000): lose 5 / 10 (slow vertical pull with the foe close = shot) => pu30 REJECTED.
- lf dev on the latched base (chain263) stopped at 176 / 1,008 rows (moot: base is the failed latch).
- REGISTERED NOW (before any dk_t15s / lf15s screen row): chain264 = (1) CRASH PANEL lab/_chk/dk_crash_cells.txt (40 c58
  gate cells with a c58 or c57 deck L) -> lab/results/dk_crash.jsonl, cands c57 / c58 / dk_t15s / lf15s; (2) PROBE
  lf_probe_opps x dk_dev; (3) DEV pd_opps x dk_dev. A candidate QUALIFIES iff: panel deckL <= c57's panel deckL;
  probe dpts vs c57 > 0; dev vs c57 opp-CI lower > 0, deckL <= c57 + 2, X <= c57 + 3, flips + >= flips -.
  LEAD = higher probe trio pts/g (deckhug_2300, lowturn_1800/2300); tie -> dev dpts, then dk_t15s (smaller change).
  c59 = c57 + rd_b45 + LEAD. GATE on lab/_chk/c59_gate.txt (8 fresh seeds, random 202611202) vs c57, same clauses as
  the c58 gate: (a) vbroad7 opp-CI lower > -0.03, dHP >= 0, deckL <= base + 2, X <= base + 5; (b) lf_probe_opps
  (deck family + a8 pair) cell-CI lower > 0 AND deckL <= base + 2; (c) perch att identical to rd_b45; (d) pdef /
  bfly / b2b identical to c57. The c58 gate seeds are now development data for dk.

### 11-20 16:20 chain264 RESULT: dk_t15s and lf15s both QUALIFY; LEAD = lf15s -> c59_lowguard
- CRASH PANEL (40 cells, base c57 32-0-7-1X 2.400 deckL 7): c58 2-0-38 deckL 38 (reproduces the gate failure);
  dk_t15s 35-0-5 2.625 deckL 5 dpts +0.225 flips +3/-0; lf15s 28-0-12 2.100 deckL 7 dpts -0.300 flips +3/-7.
  lf15s's 7 extra L = seed 3707437927 blue vs mx_22/24/40/42/46/47/53 (2 deck, 5 shot), dk_t15s W in all 7.
- PROBE lf_probe_opps x dk_dev (n 64): c57 1.781; dk_t15 2.062; lf15 2.625; dk_t15s 2.250 (+0.469); lf15s 2.531
  (+0.750, cell-CI [+0.094,+1.312]). TRIO: c57 1.750; dk_t15s 1.250; lf15s 1.750.
- DEV pd_opps x dk_dev (n 336; c57 264-0-40-32X 2.357 deckL 2): dk_t15s 2.982 dpts +0.625 [+0.393,+0.875] deckL 2
  X 0 flips +70/-0; lf15s 2.982 +0.625 [+0.393,+0.875] deckL 2 X 0 flips +70/-0 (pools mx10 +1.232, mut9_v +1.125,
  rf9_v +0.333, adv9_v +0.250, bf9_v 0).
- Rule: both qualify (panel deckL 5 / 7 <= 7; probe > 0; dev CI > 0, deckL 2 <= 4, X 0, flips 70 >= 0).
  LEAD by trio pts/g: lf15s 1.750 > dk_t15s 1.250 -> c59_lowguard = c57 + rd_b45 + lf15s (mk_c58.py lf15s
  c59_lowguard). Delta vs c58 = exactly the lf15s - dk_t15 delta (line diff identical); validator PASS.
- REGISTERED NOW (before any c59_gate row): FALLBACK c59_deckfix = c57 + rd_b45 + dk_t15s, gated in the same chain
  (chain265). Adopt c59_lowguard iff it passes all clauses (a)-(d); else adopt c59_deckfix iff it passes all; else
  c57_nostab stays. Both pass -> c59_lowguard (the registered LEAD). Watch item: lf15s mx-mirror losses on the
  3707437927 geometry (shows up in (a) mx10 pool if general).

### 11-20 17:00 REAL scrims 13:17 Wild_Turkey perch (c58) 3-0-1 + 13:44 Secret_JUJU neutral (c58) 0-0-4
- WT perch: att W 18.0 s / 25.4 s (gun_track, rd_gun); def L 82 s (WT 450-520 kt dive, 88 dmg at 9-12 s = the closed
  strong-attacker case) and def W 30.4 s (WT hard deck). Nothing new.
- JUJU neutral: same 4 seeds as 09:26, sides swapped, all L (hit at 231-274 s; two games we hit first at 39 s, 26-31 dmg).
  Same R2b porpoise: fight at 2,500-2,800 ft, foe 300-400 ft below, 36-62 % of each window in recover_hard_deck_lo.
  NEW measure (scratchpad turnrate.py, 60-230 s, all 8 c58 games): yaw rates equal (me 18.4-20.0, foe 18.6-20.0 deg/s);
  our ATA drifts -0.02..-1.31 deg/s while in press_always and +0.04..+2.82 deg/s while in recover_* -> recovery time is
  exactly where the angles are lost. JUJU record: c57 4-0 (11-19 11:58), then c57 0-4 (21:26), c58 0-3-1X, c58 0-4.
- Lab proxy check (dk_probe, trio): lf15s vs deckhug_2300 4/4 W with ATA 54-64 vs 82-93 (c57 1-0-3, dk_t15s 0-0-2-2X);
  vs lowturn_2300 1 W 3 X (ATA advantage, no kill); vs lowturn_1800 2 W 2 L. lf15s (= c59_lowguard) is the best lab
  answer to the R2b band; kill conversion in the level low turn is the open gap.

### 11-20 17:30 low Lufbery study (open gap: kill conversion vs level low turners)
- lf15s vs lowturn_2300 s1206558874 (X): 200 s two-circle at 2,700-3,000 ft range, both ~280 kt, BOTH in gmode
  energy_backoff + pwr AB_accel the whole time (KCAS < fighting_kts_lo 325, which cannot go lower), ATA 63-74 vs 75-90.
  Same picture in the real JUJU fights (foe level at 2,020 ft, range 2,800-3,100). vs lowturn_1800 s2262575165 (L deck
  172.6 s): still porpoising 1,650-2,650 ft (guard 1,500/5 s fires at 1,800-1,950 ft) and press_always pulls +20..+32
  pitch when the foe is behind (ATA 115-125); hit at 158-162 s during a +60..+71 pitch pull, zoom to 3,850 ft at
  219 kt, nose falls to -80, recovery from 2,959 ft too late.
- Probe (info, not a gate; chain266, 2 workers beside the c59 gate): lf15s + `lufbery` node before press_always,
  gate two_circle & range < 4,000 & our ATA > 45 & below 3,500 ft: lfb_lo (aim -500), lfb_hi (+500), lfb_g0
  (g_burst 0), lfb_lag (lag), lfb_lead (lead 1.5 s). Trio x dk_dev, sides alternate (12 games each).
  Any candidate from this goes through dev + a fresh gate before use.

### 11-20 18:20 Lufbery trio probe result (info, n 12 each, sides alternate, base lf15s 7-0-2-3X 1.750)
- lfb_lo 9-0-1-2X 2.250 (+0.500, flips +2/-0, deckL 0); lfb_lead 8-0-0-4X 2.000 (+0.250, 0 L: lowturn_1800 4/4 W,
  lowturn_2300 4 X); lfb_hi 7-0-0-5X 1.750; lfb_lag 5-0-0-7X 1.250; lfb_g0 3-0-9 0.750 (g_burst 0 = shot). c57 1.750.
  Built lfb_lolead (lead 1.5 s + aim -500) before any of its games.
- c59 gate chain265 DIED at 17:33 with the previous session (537 / 3,984 broad rows, deck probe 384 complete); relaunched
  18:20 with 6 workers (league resume by hash; registration unchanged).
- REGISTERED NOW (before any lfb dev row; chain267, 2 workers): DEV pd_opps x dk_dev and PROBE lf_probe_opps (all 8) x
  dk_dev, sides alternate by seed, cands lfb_lo / lfb_lead / lfb_lolead vs lf15s. QUALIFY iff dev dpts >= -0.03,
  flips + >= flips - - 3, deckL <= base + 2, X <= base + 3, AND probe dpts > 0. LEAD = highest probe dpts; tie -> dev
  dpts, then lfb_lo, lfb_lead, lfb_lolead. c60 = adopted c59 + LEAD's `lufbery` node; gate on fresh seeds (drawn before
  any c60 game) with the c59 clauses vs the adopted c59.

## 11-20 20:10 c59 clause (b) + Lufbery probe

- c59 gate (b) lf_probe_opps --both, n 128 vs c57 1.805: c59_lowguard 2.344, dpts +0.539, cell-CI [+0.094, +0.984],
  deckL 2 (base 0, limit 2), flips +38/-15 -> (b) PASS. c59_deckfix 1.852, +0.047, cell-CI [-0.375, +0.469] -> (b) FAIL,
  cannot be adopted. chain265 stopped; chain268 = same gate, lowguard only (resumes rows). Decision now: lowguard
  passes (a)(c)(d) -> adopt, else c57 stays.
- Lufbery probe (lf_probe_opps x dk_dev, n 32, base lf15s 2.531): lfb_lo +0.094 (flips +2/-1), lfb_lead +0.000,
  lfb_lolead -0.094 (deckL 6). lfb_lead / lfb_lolead fail "probe dpts > 0" (probe complete) -> dropped.
- lfb_lo dev half (n 168): -0.018, one flip lost = hard deck vs mx_45 s4031254522 blue 65 s: lufbery fired at -28 deg
  pitch with the foe 400 ft below and diving, aim 500 ft under it -> -56 deg at 3,000 ft, guard too late.
  lfb_lod = lfb_lo + inverter(foe_diving) (Lufbery = level fight); wins that cell 100-0 (77 s). Designed from a dev
  cell -> its dev result is biased by that one cell; the c60 gate on fresh seeds is the clean test.
- chain269 = probe + dev for lf15s / lfb_lo / lfb_lod (marker lab/results/dk269.done). Registered rule unchanged
  (18:20) with candidates lfb_lo, lfb_lod; tie order lfb_lo, lfb_lod.

## 11-20 21:00 Lufbery verdict + c60 gate (registered before any c60 game)

- lfb_lod probe (n 32) +0.000 (flips +1/-1, deckL 2): fails "probe dpts > 0" -> dropped (low fights flip both ways).
- lfb_lo final vs lf15s: dev (pd_opps x dk_dev, n 168, complete) -0.018 [-0.054, +0.000], flips +0/-1, deckL 2 (base 1),
  X 0 (base 0); probe +0.094 (flips +2/-1). All clauses pass -> LEAD = lfb_lo (only qualifier).
- c60_lufbery = mk_c58.py lfb_lo c60_lufbery = c59_lowguard + the lufbery node (diff = that node only), validated.
- Fresh seeds lab/_chk/c60_gate.txt (random 202611203, no collision with 2,441 used seeds / 539,870 result rows).
- chain271: (b) lf_probe_opps --both (2 workers) first; (a) vbroad7 + identity wait for c59_gate.done (8 workers).
  Identity base rows (c57 / rd_b45 vs nl_opps) prefilled from c58id_* (same seed / opponent files, hash-checked).
- RULE: c60 adopted iff c59_lowguard is adopted AND c60 passes vs c59_lowguard on c60_gate.txt:
  (a) vbroad7 opp-CI lower > -0.03, dHP >= 0, deckL <= base + 2, X <= base + 5; (b) lf_probe_opps cell-CI lower > 0
  and deckL <= base + 2; (c) perch attack identical to rd_b45; (d) perch defence / butterfly / b2b identical to c57.
  Else the adopted c59 (or c57) stays. If (b) fails, (a) is not run.

## 11-20 22:55 c60 gate (b) FAIL -> c60_lufbery rejected

- c60 (b) lf_probe_opps --both on fresh c60_gate.txt, n 128 vs c59_lowguard 2.672 (114-0-2-12X): c60_lufbery 2.344
  (100-0-18-10X), dpts -0.328, cell-CI [-0.562, -0.141], flips +0/-14, deckL 2 (base 0) -> FAIL; (a) not run (chain271
  stopped). All 14 flips on the trio the node targeted: lowturn_1800 4 seeds W->L, lowturn_2300 2 seeds W->X / W->L,
  deckhug_2300 1 seed W->X. The dk_dev trio gain (+2/-0) was seed-specific: the low rate fight is chaotic and the
  aim -500 lever has no robust sign. Lufbery line closed.
- Method note: neutral side pairs are near-duplicates (rotation off): identical blue/red results in 181/192
  (c59_gatedeck) and 128/128 (c60_gatedeck). Recomputed with (opponent, seed) clusters: c59_lowguard (b) +0.539
  [+0.070, +0.984] (still PASS), c60 [-0.562, -0.141] (still FAIL). From now on neutral gates use more seeds, not --both.

## 11-20 23:15 c59 GATE VERDICT = PASS -> c59_lowguard is the lab pick (rule 16:20 applied)

- (a) vbroad7 x c59_gate (n 1,328, sides alternate): c57 2.578 (1140-4-127-57X, deckL 1) -> c59_lowguard 2.950
  (1306-0-22-0X, deckL 1): dpts +0.372 opp-CI [+0.279, +0.467] cell-CI [+0.319, +0.425], dHP +25.2, flips +166/-0.
  Pools: mx10 +0.984 (143 flips, own c14 mutants), mut9_v +0.164, rf9_v +0.083, adv9_v +0.062, bf9_v +0.042 -
  every pool positive, no flip lost anywhere; blue +0.352 / red +0.392. X 57 -> 0.
- (b) PASS (+0.539, cell-CI lower +0.094; (opponent, seed)-cluster lower +0.070), deckL 2 <= 0 + 2.
- (c) perch attack identical to rd_b45 12/12; (d) perch defence 12/12, butterfly 24/24, b2b 48/48 identical to c57.
- Lab battery (battery_v340d, no red_rl stand-in): 120/120 40-0-0, HP +86.4, 39 kills (= c57's lab 40-0-0; not
  the real ceiling).
- File: my_agents/_sweep/finals/c59_lowguard.yaml (agent_name c59_lowguard, sha256 abb4ea162b7946f7..., validator
  PASS). SUBMIT_finals.yaml NOT changed (league pick = user's call, as with "Adopt c57").
- Real check wanted: Secret_JUJU neutral scrim (their 4 seeds; c57 0-4 / c58 0-3-1X / c58 0-4), then the
  training-centre battery (c57 real 102, 34-0-6).
- 11-20 23:25 user "Adopt c59" -> LEAGUE CANDIDATE = c59_lowguard: my_agents/SUBMIT_finals.yaml (agent_name c59_lowguard,
  parsed tree identical to my_agents/_sweep/finals/c59_lowguard.yaml, validator PASS, sha256 d21f8c31474c0591...).
  Upload file = my_agents/_sweep/finals/c59_lowguard.yaml (bare code name). Previous pick c57_nostab kept at
  my_agents/_sweep/finals/c57_nostab.yaml.

## 11-20 23:55 STALEMATE STUDY (user "start now"): late no-contact breaker on c59_lowguard

- Builders pinned: mk_ad / mk_ap / mk_dk / mk_hs / mk_pm / mk_pr / mk_rd read SRC = my_agents/_sweep/finals/c57_nostab.yaml
  (was SUBMIT_finals.yaml, = c59 since 11-20; a rebuild would have stacked edits). Rebuilt lf15s / lfb_lo byte-identical,
  mk_c58 lf15s body identical to c59_lowguard.
- Mechanism (trace c59 vs lowturn_2300 s1206558874 red, X): from ~85 s a Lufbery - HCA 151-176, range 2,740-3,050 ft,
  our ATA 65-73 / theirs 72-83, both 280-290 kt in energy_backoff, our guard fires every 30-50 s, theirs every 30 s.
  Equal turn rates -> no lateral pursuit can gain the ~40 deg needed for the 30 deg tier. c57 won that cell only via
  guard climbs = accidental vertical passes (kills at 84 / 104 s). X = 0 pts = L, so a breaker gated LATE only risks HP.
  c59 wins after 180 s are common (broad 268 / 1,306) -> gate on a Lufbery signature + time, not time alone.
- Proxies (generic, hand-built, NOT fitted): lab/_chk/st_opps.txt = a8_lowturn_1800 / 2300, NEW a9_lvl_3000, a9_lvl_5000,
  a9_lvlpure_2300, a9_lvllag_2300 (A8 family, band / pursuit varied), a9_follow_2300 (lead press that FOLLOWS our altitude
  = adversarial case for a climb breaker), a6_deckhug_2300 (regression). Dev seeds lab/_chk/st_dev.txt (8 fresh).
- Candidates (lab/r2_tools/mk_brk.py, node before press_always in neutral_mode, gate = elapsed >= T, two_circle,
  range < 4,000, our ATA > 45, NOT foe_threat 120): brk_a yo-yo T 240 climb (aim +2,500 pure) until 1,000 ft above the foe;
  brk_b +3,500 until 1,500 above; brk_c T 180; brk_d lag climb; brk_e extend (max thrust) to 6,000 ft then press.
- RULES (registered before any game): PROBE st_opps x st_dev (n 64, sides alternate) vs c59: QUALIFY iff dpts > 0, flips - <= 1,
  deckL <= base + 1. LEAD = highest probe dpts (tie: more W, then a, c, d, b, e). DEV pd_opps x dk_dev (n 168): dpts >= -0.03,
  flips - <= 2, deckL <= base + 1, X <= base. GATE (seeds drawn before any gate game): (a) vbroad7 x 8 fresh: opp-CI lower
  > -0.03, dHP >= 0, deckL <= base + 2, X <= base + 2; (b) st_opps x 16 fresh (sides alternate, NOT --both):
  (opponent, seed)-cluster CI lower > 0, deckL <= base + 2; (c) perch attack identical to rd_b45; (d) pdef / bfly / b2b
  identical to c57. Pass -> c61 = LEAD (league pick decision = user).

## 11-21 00:20 REAL training-centre battery of c59_lowguard (user upload D:\새 폴더\acmi20, 40 replays 11-20 23:58)

- Agent check: rd_chase / rd_gun + recover_hard_deck_lo nodes (c58 / c59 only); the low-aim recovery is RE-TICKED
  (recover_hard_deck_lo -> recover_hard_deck at 45.3 s exactly when z + 6 vz < 1,000; back at 49.8 s) = c59, not c58's latch.
- c59 real: 34-0-6 = 102 pts (headon 8-2, neutral 9-1, perch defence 8-2, perch offence 9-1). Losses = the same 6 cells as
  c57: red_rl headon x2, neutral s540779695, perch defence s1213749940; red_tactician pd s127047882, po s3033519802.
- Paired with real c57 (lab/results/real_c57_battery.json, 39 common cells): ALL 39 games identical (same tag, same end
  time); 40th cell (tactician pd s2198939071, missing for c57) W. The battery reds never fly the low band, so c59's
  neutral guard and rd_b45 never trigger: no gain, no regression. (My scanner keeps a crashed foe's HP at 100; the c57
  file used 0 - convention only.) Parsed rows: lab/results/real/batt20.jsonl (own study only).
- The real test of c59 stays the Secret_JUJU neutral scrim.

### 11-21 01:00 Stalemate probe RESULT (none qualifies) + JUJU / battery root-cause map
- st_probe (st_opps x st_dev, n 64 each; base c59_lowguard 43-0-8-13X 2.016 deckL 4): brk_a -0.188 (flips +0/-4),
  brk_b -0.141 (+1/-4), brk_c -0.281 (+4/-10), brk_d -0.141 (+0/-3), brk_e +0.000 (+4/-4, deckL 8). Registered rule
  (dpts > 0, flips - <= 1, deckL <= base + 1): NONE qualifies -> late stalemate-breaker line CLOSED (yo-yo X -> L, extend
  = coin-flip turn-back pass + deck L). c59 per opp: deckhug_2300 8-0-0, lt1800 2-6-0, lt2300 3-0-5X, follow 6-2-0,
  lvl_3000 8-0-0, lvl_5000 8-0-0, lvllag 3-0-5X, lvlpure 5-0-3X.
- JUJU (scratchpad juju_tf.py, all 11 real L/X of c57 21:26 + c58): from 60 s both ~280 kt, Nz ~5; our horizontal turn
  rate 0.5-1.0 deg/s lower (c58 25-43 % of time in recover_hard_deck_lo, c57 11-21 % in recover_hard_deck); JUJU ATA
  75 -> 45 -> 27 vs ours 74 -> 104; first hit on us = its ATA crossing the open tier (c57 90-115 s at 20 deg, c58
  184-278 s at 30 deg). We draw first blood at ~39 s on s3683890511 / s3824149955 in both scrims (26-31 dmg).
  => W vs a level turner = first blood + hold the circle (HP leader wins at timeout); c59's guard is the hold.
- Battery c59 real (= c57) 6 L by cause:
  RC2 slow nose-high re-merge: red_rl headon 2802846966 / 4118521139 - pass 1 WON (dealt 46 vs 43, 68 vs 63); post-merge
    one_circle_slow / press_always to 60-65 pitch, +3,900 ft, 450 -> 229-240 kt (red_rl 258-280); nose on first (ATA
    2-3 at 4.2-5.2 kft) then approach_lead5 nose drop (pitch -6 -> -11 in 1 s at 232 kt) -> entry 13-18 vs 2-5, dead.
  RC1 recovery points us away: tactician po 3033519802 - foe at 1,518 ft under our guard, recover_hard_deck climbs +12
    -> +26 pitch with the foe behind -> -80 HP at 33.6 s from below (foe ends 9.8 HP); tactician pd 127047882 - 620 kt
    reverse_in dive, recover_fast_dive pull-out at 3,200 ft -> entry 19 vs foe diving at us 3.5, -51 HP at 56 s (foe
    ends 15.8). c59's guard is neutral-only; perch / bfly / b2b keep the old guards.
  no lever: red_rl neutral 540779695 starts 22 deg behind (ATA 118.6 vs 96.9 at t 0, equal turn rate after);
    red_rl pdef 1213749940 opening kill 8.0-10.7 s.
- Proposed next lines (await user pick): RC1 everywhere (port the low guard / recovery geometry to perch, bfly, b2b +
  lt1800 case) and RC2 (energy-preserving post-merge pull + slow re-merge nose hold; real check = battery upload,
  deterministic). Real JUJU scrim of c59 (same 4 seeds) still the decisive JUJU test.

## 11-21 01:30 RC1 RECOVERY FIX (user "Recovery fix first") - variants, probe rules registered before any probe game
- Map (scratchpad outline.py): only neutral_mode has c59's guard (lf15s). Root tree (perch attack, battery head-on,
  any start no mode claims), pdef_mode (deck_guard + fast guard, no deck_stab), bfly_mode, b2b_c0..c3 keep c57's:
  low_altitude(2,500 ft, 2.5 s) = fires continuously anywhere below 2,500 ft, recover_* aims 4,000 ft over the foe.
- lt1800 crash trace (c59 vs a8_lowturn_1800 s3414913792 red, st_dev = development cell): foe behind (ATA 103-136) and
  ~300 ft below -> press_always loops +23..+36 pitch, 285 -> 231 kt, over the top -> pure dive at the low foe (-44 deg),
  deck_stab at 2,889 ft, -51 HP at 73-75 s (20 deg tier), second loop, recover_hard_deck from -34 deg at 2,311 ft with
  the foe abeam: yaw +160 -> +243 while pitch only -45 -> -10 (the aim point over an abeam foe turns, not pulls) -> deck.
- Variants (lab/r2_tools/mk_rc.py on c59_lowguard -> my_agents/_sweep/finals/rc/, validator PASS; ported guards
  parse-identical to c59's neutral guards): rc_root (port to root tree), rc_all (root + pdef + bfly + b2b x4), n_lvl20
  (neutral: foe >= 300 ft below AND us < 2,500 ft -> pure, aim_alt 2,000 before press_always = lvl30 moved down with the
  1,500 ft floor), n_lvl35 (same, band 3,500), n13 (neutral deck_stab / deck_guard (1,500, 5 s) -> (1,300, 6 s)).
  Single games on the two traced st_dev lt1800 crash cells (3414913792 red, 2839403294 blue; c59 L / L hard deck):
  n_lvl20 X / X, n_lvl35 X / X (HP 100 / 100). Those 2 cells are design data: reported with and without.
- Objective for RC1 = remove losses (deck, shot after recovery); L -> X keeps pts but gains HP (finals tie = summed
  HP) and denies the foe 3 pts.
- PROBE A (neutral; chain273): lab/_chk/rc_nopps.txt (st_opps 8 + a4_press_a_deck2500 / 3500, a5_dive_b / c,
  a6_deckhug_3000) x st_dev (8, sides alternate, NOT --both), --fast, base c59 (st_opps rows prefilled from
  st_probe.jsonl, same file hash). QUALIFY iff dpts >= 0 AND dHP > 0 AND flips - <= 2 AND deckL <= base. LEAD = highest
  dpts, tie -> highest dHP, then smaller change (n13, n_lvl20, n_lvl35).
- PROBE B (port; chain273), fresh seeds random 202611211 (no collision with 801 seeds in lab/_chk, lab/*.txt):
  B1 perch_offense --side blue, lab/_chk/rc_popps.txt (nl_opps 12 + a7_diverun_a/b/c + a6_deckhug_2300 + a8_lowturn_1800
  / 2300) x lab/_chk/rc_pseeds.txt (4); B2 --side red nl_opps x rc_pseeds; B3 butterfly --both nl_opps x
  lab/_chk/rc_bseeds.txt (2); B4 back_to_back nl_opps x lab/_chk/rc_2seeds.txt (one per energy cell); B5 lab battery
  (battery.py) vs lab/results/batt_c59_lowguard.json. rc_root QUALIFIES iff B1 dpts >= 0 AND dHP >= 0 AND flips - <= 1
  AND deckL <= base + 1 AND B5 no W -> L. rc_all QUALIFIES iff rc_root's clauses (on its own B1 / B5) AND B2+B3+B4
  pooled dpts >= 0, dHP >= 0, flips - <= 1, deckL <= base + 1. PORT LEAD = rc_all if it qualifies, else rc_root.
- GATE (only for c61 = c59 + PORT LEAD + NEUTRAL LEAD): seeds drawn from random 202611212 after the probe and before
  any gate game; clauses registered with the probe verdict, before any gate game.

### 11-21 03:00 RC1 PROBE VERDICT (chain273, rules 01:30 applied): NONE qualifies as registered
- B1 perch attack (rc_popps x rc_pseeds, n 72): rc_root = rc_all 67-0-5 vs c59 67-0-5, dpts +0.000, dHP -1.7, flips
  +3/-3 (lost a7_diverun_a x2 + a7_diverun_b, all shot; won bf_01, bf_29 (c59 deck L 22 s), mx_15), deckL 0 vs 1
  -> rc_root FAIL (dHP, flips); rc_all FAIL (same B1).
- B2 pdef: rc_all 35-0-13 vs c59 25-0-22-1X: +0.625 opp-CI [+0.188, +1.125] dHP +32.1 flips +10/-0 (mut_03 x3, mx_* x7;
  c59 lost most of them with the foe on 100 HP). B3 bfly: identical tags (46/48 rows identical). B4 b2b: 42-1-5 vs
  38-3-7, +0.208 [+0.042, +0.396] dHP +11.1 flips +4/-0. Pooled B2-B4 +0.278 dHP +14.4 flips +14/-0 deckL 1 vs 2 (pass).
- B5 lab battery: rc_root 120 -> 120 (only change: tactician po 3033519802 W 39.0 -> W 16.5 s, a real-L cell the lab
  does not reproduce); rc_all 120 -> 117: tactician pd 2198939071 W 119.5 -> L 100.8 = the only W -> L (pdef subtree).
- PROBE A (rc_nopps x st_dev, n 104; c59 83-0-8-13X 2.394 deckL 4): n13 91-0-6-7X +0.231 opp-CI [-0.058, +0.548]
  cell-CI [+0.029, +0.433] dHP +9.1 deckL 2 but flips +11/-3 -> FAIL (flips - 3 > 2). The 3: lt1800 1498172176 and
  lt2300 2229583554 W -> X (the foe's own deck crash gone), follow_2300 2229583554 W -> L (shot). The 11: X -> W vs
  lt2300 x5, lvllag x3, lvlpure x3. n_lvl20 +0.000 flips +3/-3 FAIL; n_lvl35 -0.029 FAIL. Design cells (lt1800
  3414913792 red / 2839403294 blue) are L -> X or L for every variant: same verdicts without them.
- Mechanisms (trc3 on deterministic replays of the cells):
  rc_root vs diverun_a 890514289: c59's fast-dive guard aims 4,000 ft over the diving foe, keeps us ~1,000 ft higher
  and faster; the port's 1,500 ft aim holds us at ~3,300 ft in recover_fast_dive 36-69 s at 520-550 kt while the foe
  runs at 760 kt, reverses up and wins the head-on pass at 81 s (-91.7 vs -68.8).
  rc_all vs tactician pd 2198939071: the 1,500 ft / 5 s deck_guard releases at 1,720 ft, we stay in the low fight and
  hit the foe to 10.5 HP (c59 left it on 33), then press_always chases the zooming foe from below (1,900 -> 3,400 ft,
  +43..+62 pitch, 281 -> 218 kt); the foe dives on us: -57.5 HP in 1.8 s (RC2-type slow nose-high chase).

## 11-21 03:00 RC1 ROUND 2 = c61_rc GATE (post-hoc decomposition; registered before any gate game)
- POST-HOC: the split was chosen after seeing the probe. Mode latches are commits of 300 s, so root guards are
  unreachable once a mode latches: port(pdef + b2b) plays as rc_all in pdef / b2b games and as c59 everywhere else.
- c61_rc = c59 + port(pdef_mode, b2b_c0..c3) + n13 (mk_rc.py c61_rc -> my_agents/_sweep/finals/rc/c61_rc.yaml,
  validator PASS; subtree check: [0-3] and [6] = rc_all, [5] = n13, bfly [4] and root [7-23] = c59). Root port
  dropped (dive-runner trade); bfly unchanged (no signal).
- Seeds random 202611212, drawn now (no collision with the 732 listed seeds or any lab/results row): lab/_chk/g61_pd
  (2), g61_neu (2), g61_b2b (4, one per cell), g61_low (8), g61_id (2). Pool lab/_chk/g61_opps.txt = vbroad7 minus the
  12 probe nl_opps (154; held out in opponents AND seeds); b2b pool g61_half.txt (every 2nd line, 77).
- Clauses vs c59 (--fast), chain274 (marker lab/results/c61_gate.done, log c61.log):
  (a) pdef: perch_offense --side red, g61_opps x g61_pd (n 308): opp-CI lower > 0 AND dHP >= 0 AND deckL <= base + 2.
  (b) b2b: g61_half x g61_b2b (n 308): dpts >= 0 AND opp-CI lower > -0.03 AND dHP >= 0 AND deckL <= base + 2.
  (c) neutral low band: rc_nopps x g61_low (sides alternate, n 104): cell-CI lower > 0 AND dHP > 0 AND deckL <= base.
  (d) neutral broad: g61_opps x g61_neu (sides alternate, n 308): opp-CI lower > -0.03 AND dHP >= 0 AND
      deckL <= base + 2 AND X <= base + 5.
  (e) identity: perch attack (--side blue) and butterfly (--both), nl_opps x g61_id: every c61 row = c59's.
  (f) lab battery: REPORTED, not a veto (known: the pdef subtree = rc_all's, which lost tactician pd 2198939071 in the
      lab); each W -> L goes to the user as a training-centre risk next to the league gain.
- Verdict per component: pdef port iff (a) AND (e); b2b port iff (b) AND (e); n13 iff (c) AND (d). Adoptable build =
  c59 + passing components (same per-scenario trees, no new games). Adoption = user's call.

### 11-21 04:35 c61 GATE interim (chain274): (a) PASS, (c) FAIL -> n13 OUT
- (a) pdef, g61_opps x g61_pd (n 308): c59 222-1-73-12X 2.166 HP +40.9 deckL 2 -> c61 263-1-44-0X 2.565 HP +65.5
  deckL 2; dpts +0.399 opp-CI [+0.273, +0.526] cell-CI [+0.282, +0.526] dHP +24.6 flips +43/-2 (lost adv_01 and
  adv_23 s1797207627, both c59 wins on 24-28 HP) -> PASS. Pdef port verdict waits for (e).
- (c) neutral low band, rc_nopps x g61_low (n 104): c59 90-1-5-8X 2.606 deckL 0 -> c61 90-1-4-9X 2.606 deckL 0;
  dpts +0.000 cell-CI [-0.231, +0.231] dHP +0.4 flips +8/-8 -> FAIL. n13 is OUT; (d) cannot change that.
  The probe gain did not replicate: lt1800 5-2-1 -> 2-2-4 (two foe deck crashes became our deaths, s353181650 red and
  s1908973377 blue), lt2300 6-0-2 -> 7-0-1, lvllag 5-0-3 -> 7-0-1, lvlpure 6-0-2 -> 7-0-1, follow 6-2 -> 7-1,
  deckhug_2300 and lvl_3000 one W -> X each.
- Latch check (structural): every mode commit can latch only at elapsed < 1 s; neutral needs 45 < ATA <= 130, pdef
  ATA > 145, b2b ATA > 137, so neutral never shares a game with pdef / b2b. c59 + ports (no n13) therefore plays as c61
  wherever pdef / b2b latch and as c59 everywhere else.
- (d) will be skipped (chain killed when it starts): its only use was the n13 verdict, already settled by (c); this
  also keeps g61_neu fresh for a later neutral gate. In its place: a determinism smoke check that the adoptable build
  equals c59 on neutral (rc_nopps x g61_low, expect 104/104 identical).
- (b) b2b, g61_half x g61_b2b (n 308): c59 243-15-50-0X 2.416 HP +50.1 deckL 3 -> c61 267-3-38-0X 2.610 HP +59.6
  deckL 2; dpts +0.195 opp-CI [+0.097, +0.305] cell-CI [+0.101, +0.292] dHP +9.6 flips +28/-4 -> PASS. 12 of the 15
  c59 draws were mutual kills at 35 s in cell s1847572806 (seed % 4 = 2); c61 wins them at 29 s on 21-38 HP. New
  losses: adv_20 s1729145775 and mx_06 s3804019381 (both hard deck), mx_23 s1847572806, mut_09 W -> D.
- Adoptable build (if (e) holds) = c62_rc = c61_rc without n13 (mk_rc.py c62_rc; subtrees [0-3], [6] = c61's, the
  rest = c59's). chain275: c62 lab battery + determinism smoke (neutral = c59 on g61_low; b2b / pdef = c61 on the flip
  opponents), started by the waiter once (e)(f) land; (d) is killed at its start.

### 11-21 05:50 c61 GATE VERDICT (chain274 + chain275, clauses 03:00 applied): pdef port PASS, b2b port PASS, n13 FAIL
- (e) identity: perch attack 24/24 and butterfly 48/48 rows identical to c59 -> PASS.
- Components: pdef port = (a) AND (e) PASS; b2b port = (b) AND (e) PASS; n13 = (c) FAIL ((d) skipped, moot).
- ADOPTABLE BUILD = c62_rc (my_agents/_sweep/finals/rc/c62_rc.yaml = c59 + low guard in pdef_mode and b2b_c0..c3).
  Smoke (chain275, deterministic): c62 = c59 on neutral 104/104, c62 = c61 on b2b 24/24 and pdef 10/10.
  League value (lab, held out): pdef +0.399 x 2 games + b2b +0.195 x 4 games = about +1.6 pts per 16-game pairing.
- (f) lab battery: c59 120 -> c61 117 and c62 117. Only the 10 perch-defence cells can change (headon / neutral /
  perch attack latch unchanged subtrees; the battery has no b2b). W -> L: tactician pd s2198939071 (lab 119.5 W ->
  100.8 L). Tick-exact cells stay W: prime pd x2 and adaptive pd x2 identical, tracker pd 1598910452 W 166.4 -> 105.7 s
  and 2698673615 W 75.4 -> 187.1 s (same HP).
- Real-battery reading: the lab tactician stand-in leaves the real c59 replays at 14.5 s (s2198939071; real W 80.0 s
  vs lab W 119.5 s) and 17.2 s (s127047882; real L 76.1 s vs lab W 66.5 s), while c62 first departs from c59 at 70.1 s
  and 49.7 s. The lab cannot predict these two cells. red_rl pd: s1213749940 real L at 10.7 s (opening kill, before any
  guard can act), s296029404 real W (red_rl deck crash 44.8 s, could change). Real c62 = 102 + {-6..+3} over three
  uncertain cells; a real training-centre upload of c62 settles it. Adoption = the user's call.
- 11-21 user "Adopt c62" -> LEAGUE CANDIDATE = c62_rc: my_agents/SUBMIT_finals.yaml (agent_name c62_rc, parsed tree
  identical to my_agents/_sweep/finals/rc/c62_rc.yaml, tools/validate_agent.py PASS, sha256 94168b6643251d20...).
  Upload file = my_agents/_sweep/finals/rc/c62_rc.yaml (bare code name, sha256 47d0338e795d5556...). Previous pick
  c59_lowguard kept at my_agents/_sweep/finals/c59_lowguard.yaml. Real checks still open: training-centre upload of
  c62 (tactician pd x2, red_rl pd 296029404) and the Secret_JUJU neutral scrim (neutral = c59, unchanged).

### 11-21 06:50 REAL BATTERY of c62_rc (D:\새 폴더\acmi21, uploaded 06:35): 105 pts 35-0-5 (c59 real 102 34-0-6)
- 35 of 40 cells identical to real c59 (acmi20). Changed, all perch defence (`_lo` guard nodes in 6 replays):
  tactician pd s127047882 L 76.1 -> W 82.4 (the RC1 real loss fixed); tactician pd s2198939071 W 80.0 -> W 80.0
  (the lab-predicted W -> L did NOT happen: the stand-in leaves the real game at 14.5 s); tracker pd s1598910452
  W 166.4 -> W 105.7 and s2698673615 W 75.4 -> W 187.1 (= the lab predictions to 0.1 s); red_rl pd s296029404
  W 44.8 -> W 118.7.
- Remaining 5 L: red_rl headon s2802846966 / s4118521139 (RC2), red_rl neutral s540779695 and pd s1213749940 (no
  lever), tactician po s3033519802 (RC1 root guard, root port dropped 03:00).

## 11-21 06:55 RC2 SLOW NOSE-HIGH RE-MERGE FIX (user "start RC2 fix") - variants + probe rules registered before any RC2 game
- Mechanism (real red_rl headon s2802846966 / s4118521139, trc3; c59 = c62 = root tree there): pass 1 WON (46:43,
  68:63); post-merge one_circle_slow (pure, aim 700 ft ABOVE the foe, g_burst 1) / rd_chase / press_always to +62..+65
  pitch, 440 -> 229-238 kt (red_rl 266-280, 450-600 ft lower / higher); at the re-merge our nose is on FIRST (ATA 2-3
  vs 10-18 at 4.2-5.2 kft), then approach_lead5 (lead 0.5 s) drags it to 13-18 deg vs the foe's 2-3 within 1-2 s ->
  -53 / -34 HP, 0 dealt. Gun damage is scored on ATA to the foe's CURRENT position; the lead aim pulls the nose off it.
- Map (outline.py): bfly_mode and b2b_c0..c3 already carry R3's fixes (one_circle_slow aim 0; ho_pure HCA >= 150).
  Root (perch attack, battery headon / perch attack, unlatched starts), neutral_mode and pdef_mode still fly
  one_circle_slow aim +700 and approach_lead5 on every head-on approach. History: R3 butterfly r3_oc0 +0.128 (part of
  the R3 leader), bf_am_ap0 +0.076 (small); energy floor / no_climb rejected there ("following zooms is right").
- Variants (lab/r2_tools/mk_rc2.py on c62_rc -> my_agents/_sweep/finals/rc2/, validator PASS, [0-4] = c62's):
  rc2_oc0 (one_circle_slow aim 700 -> 0 in root / neutral / pdef), rc2_am (after the first merge < 1,500 ft, commit
  latch 300 s: the head-on approach flies pure (lead 0, same gates and g) instead of approach_lead5 in the same three
  subtrees; event gate, no speed threshold), rc2_oc0am (both).
- Seeds random 202611213 (no collision with 1,528 used seeds): lab/_chk/rc2_m_seeds (2), rc2_ho_seeds (2),
  rc2_neu_seeds (2), rc2_pp_seeds (2); gate seeds drawn after D. Pools: rc2_m_opps = a1-a4 archetypes (14);
  rc2_dev_opps = every 4th line of vbroad10 (42); rc2_gate_opps = every 2nd line of vbroad8 (166, never used in any
  lab run) = HELD OUT for the gate.
- M (mechanism, exploratory, scan on, not used for selection): headon --both, rc2_m_opps x rc2_m_seeds (56 / agent):
  head-on passes after the first damaging pass - count, entry ATA us / foe, dealt / taken, our kcas.
- D (dev, --fast, vs c62_rc): headon --both rc2_dev_opps x rc2_ho_seeds (n 168); neutral (sides alternate) x
  rc2_neu_seeds (n 84); pdef (perch_offense --side red) and perch attack (--side blue) x rc2_pp_seeds (n 84 each);
  lab battery (40).
- DEV RULE per variant: (1) league-weighted L = (4 neutral + 2 pdef + 2 perch attack dpts) / 8 >= 0; (2) headon dpts
  >= 0; (3) every scenario dpts >= -0.15 (gross-regression guard); (4) pooled dHP >= 0; (5) pooled deckL <= base + 2;
  (6) lab battery: no W -> L on a tick-exact cell (tactician pd cells reported, excluded: stand-in drift).
  LEAD = qualifying variant with the highest S = L + 0.25 x headon dpts (league first; headon = training-centre proxy,
  10 of 40 cells); |dS| < 0.02 tie -> smaller change (oc0 < am < oc0am). None qualifies -> RC2 lab line closed.
- Gate rules get registered after D and before any gate game (rc2_gate_opps x fresh seeds; headon, neutral, pdef,
  perch attack + identity butterfly / b2b). Real check = training-centre upload (red_rl headon x2 = the RC2 cells).
- chain276 (log lab/results/rc2.log, marker lab/results/rc2_dev.done).
- 11-21 07:05 M (exploratory; headon --both, rc2_m_opps x rc2_m_seeds, n 56 each, scan): c62 39-2-15 HP +28.0, re-merge
  HO passes 75: entry ATA 12.0 / 21.5, dealt 1,817 / taken 1,418 | rc2_oc0 40-2-14 +29.1, 9.2 / 21.1, 2,175 / 1,386,
  flips +1/-0, most wins much faster (119 -> 34 s, 122 -> 69, 170 -> 92) | rc2_am 40-2-14 +28.8, 12.5 / 22.0, 1,828 /
  1,409, +1/-0, wins slower (118 -> 141, 122 -> 145) | rc2_oc0am 41-2-13 +30.0, 9.2 / 18.9, 1,953 / 1,374, +2/-0.
  Direction right for all; oc0 carries the re-merge entry gain. Not used for selection (registered).

### 11-21 08:50 RC2 DEV PROBE D (chain276, rule 06:55 applied): all three QUALIFY; LEAD = rc2_oc0 (tie rule)
- headon (rc2_dev_opps x rc2_ho_seeds, n 168): c62 119-5-44 2.155 HP +23.9 | oc0 +0.161 opp-CI [+0.018, +0.321] dHP
  +2.6 flips +13/-4 | am +0.048 [-0.077, +0.173] +7/-5 | oc0am +0.208 [+0.054, +0.375] +17/-6. Most flips end at
  28-35 s = the SECOND pass. Trace mx_09 s1998011823 blue (c62 L 30.7 -> oc0 W 31.1, scratchpad cell.py): identical
  to 19 s (first merge 17.5-18.5 s, both left on ~30 HP); then c62's one_circle_slow (+700 ft) pulls +4 -> +41 pitch,
  445 -> 266 kt, while oc0 slices nose-low (-14 pitch) at 314-358 kt as the foe zooms (+46) and comes back down;
  re-merge at 30 s: c62 ATA 2 / 2 (mutual) -> L 0.0 / 4.9; oc0 ATA 3 vs 9-14 -> W 23.6 / 0.0 = the RC2 mechanism.
- neutral (n 84): c62 83-1-0, every variant +0.024 (rf_13 s425773273 D -> W). pdef (n 84): c62 64-0-20; oc0 = oc0am
  +0.071 [-0.071, +0.250] flips +3/-1 (lost mut_13 s2170303072 W 209.5 -> L 100.9); am identical tags. Perch attack
  (n 84): c62 81-0-3 deckL 2; oc0 = oc0am +0.036 flips +1/-0 (bf_09); am +0.000.
- L / headon / S: oc0 +0.039 / +0.161 / +0.079; am +0.012 / +0.048 / +0.024; oc0am +0.039 / +0.208 / +0.091. Pooled
  dHP +2.26 / +0.27 / +2.07; deckL 2 vs 2 each. Lab battery c62 117 -> oc0 120, am 117, oc0am 120; no W -> L; the +3
  = tactician pd 2198939071 L -> W (a non-predictive drift cell). Win times mixed (adaptive headon 284030679 36.8 ->
  86.8 s, phangman headon 2543126421 180.2 -> 117.3 s).
- LEAD: oc0am S +0.091 vs oc0 +0.079, |dS| 0.012 < 0.02 -> the smaller change, rc2_oc0 (one parameter:
  one_circle_slow aim_above_ft 700 -> 0 in root / neutral_mode / pdef_mode).

## 11-21 08:55 RC2 GATE = rc2_oc0 vs c62_rc (registered after D, before any gate game)
- Seeds random 202611214 in draw order (no collision with 1,536 used seeds): lab/_chk/rc2g_ho_seeds (4),
  rc2g_neu_seeds (2), rc2g_pp_seeds (2), rc2g_bf_seeds (2), rc2g_b2b_seeds (4, first of each seed % 4 cell). Pool
  lab/_chk/rc2_gate_opps.txt (166, every 2nd line of vbroad8, never used in a lab run): held out in opponents AND seeds.
- Clauses (--fast, paired, fresh rows only):
  (a) headon --both, rc2_gate_opps x rc2g_ho (n 1,328): dpts opp-CI lower > 0 AND dHP >= 0 AND deckL <= base + 2.
  (b) league: neutral (sides alternate) x rc2g_neu; pdef (perch_offense --side red) and perch attack (--side blue) x
      rc2g_pp (n 332 each): L = (4 neu + 2 pdef + 2 patt dpts) / 8 >= 0 AND L opp-CI lower > -0.05 (one opponent
      resample shared by the three scenarios) AND every scenario dpts >= -0.05 AND league-weighted dHP >= 0 AND per
      scenario deckL <= base + 2 AND X <= base + 5.
  (c) identity: butterfly --both x rc2g_bf and back_to_back x rc2g_b2b on nl_opps: every rc2_oc0 row = c62's.
  (d) lab battery: reported from D (117 -> 120, no W -> L), not re-run.
- Verdict: PASS iff (a) AND (b) AND (c) -> adoptable c63 = rc2_oc0 renamed (same tree). Adoption = user's call; real
  check = training-centre upload (red_rl headon x2 = the RC2 cells). FAIL -> c62 stays, RC2 lab line reported.
- chain277 (log lab/results/rc2g.log, marker lab/results/rc2_gate.done); scorer = scratchpad rc2gate.py (reproduces
  pdscore's D numbers exactly).

### 11-21 10:57 RC2 GATE interim (chain277): (a) headon PASS
- rc2_gate_opps x rc2g_ho (n 1,328): c62 980-24-324 -> oc0 998-23-307; dpts +0.040 opp-CI [+0.005, +0.075] dHP +1.1
  flips +47/-29 deckL 0 vs 0 -> PASS (shrunk from dev +0.161 = selection). By family: adv +0.109 (+8/-1), bf +0.073
  (+17/-10), rf +0.059 (+16/-10), mx +0.000 (+2/-2), mut -0.047 (+4/-6). Paired wins slightly slower (adv 64.6 ->
  69.1 s, bf 87.1 -> 94.2 s, others equal).
- Dev-loss traces (scratchpad cell.py): bf_01 s1998011823 red = trade-off (c62 zooms to 12.8 kft, then a 405 kt dive
  back onto the slow climbing foe wins the re-merge, ATA 6 vs 16-24; oc0 follows the diving foe down, co-energy
  re-merge at 7 kft, ATA 7 vs 4 -> L); rf_29 s2777728109 red = noise (press_always / rd_chase drive the same +64..+72
  zoom in both trees; the last pass is a mutual trade).

### 11-21 11:10 RC2 real-cell check (acmi21 c62 vs red_rl headon, trc3; red_rl has no lab stand-in)
- Zoom after merge 1 = one_circle_slow (pure, aim +700 ft, ~3 s) -> rd_chase (rundown, aim +1,000 ft, ~1 s) ->
  press_always (pure, aim 0, g_burst 1, 5-6 s). red_rl zooms too (+45..+60 pitch) but keeps more speed: s4118521139
  co-altitude at 29 s with 317 vs 390 kt; s2802846966 500-700 ft above it at 229 vs 280 kt at 30 s.
- Re-merge: our nose is on first in both (ATA 2 vs 10 at 4.2 kft; 3 vs 18 at 5.2 kft), then approach_lead5 (lead
  0.5 s) drags it to 13-18 deg vs the foe's 2-3 -> 0 dealt, -53 / -34 HP.
- rc2_oc0 therefore changes only the first ~3 s of those zooms; the max-g pure chase of a climbing foe and the lead
  drag stay. Real effect on the two cells = open (upload is the test). The lead drag is rc2_am's target (dev +0.048
  headon, +0.012 L; on top of oc0 +0.047 headon, L +0.000).

### 11-21 13:45 RC2 GATE verdict (chain277, done 13:40): FAIL -> c62_rc stays
- (a) headon PASS (10:57 block). (c) PASS: butterfly 48/48, b2b 48/48 rows identical.
- (b) FAIL. neutral 330-0-2 -> 331-0-1, +0.009 [+0.000, +0.027], deckL 1 -> 0. perch attack 331-0-1 both, flips
  +0/-0. pdef 302-0-29-1X -> 264-0-68-0X, -0.343 [-0.461, -0.235], dHP -24.6, flips +6/-44, hard_deck L 3 -> 42.
  L -0.081 [-0.113, -0.050], league dHP -5.92; pdef dpts and pdef deckL guard fail.
- Cause (rows + scratchpad cell.py trace): 40 of oc0's 42 deck losses are one seed, 153446182 (every mx opponent,
  35.8-59.9 s). The pdef fight spirals down from 11.8 kft. Trace mx11/mx_09: identical to 22 s; from 24 s the pdef_mode
  one_circle_slow copy (+700 ft aim, yaml line 2800) keeps c62 0.5-1 kft higher through two press_always dives.
  oc0 enters recover_hard_deck at 2.7 kft, pitch -72, 329 kt and goes through the deck at ~57 s; c62 enters it at
  3.4 kft and bottoms at ~1.7 kft (W). In pdef the +700 ft aim is a deck buffer, and the deck guard triggers late in
  steep dives (c62's own margin is thin: 3 deck L in the gate).
- Lab battery: oc0's 117 -> 120 is one pdef_mode cell (tactician pd 2198939071 L -> W, a real-battery W already);
  headon / po / neutral cells W in both trees.
- Amended option (post-hoc, not gated as such): rc2_oc0 with only the pdef_mode line reverted (root + neutral_mode
  aim 0, pdef_mode aim 700). Mode latches hold 300 s from < 1 s, so its rows = rows already measured: headon +0.040
  [+0.005, +0.075], neutral +0.009, perch attack 0, pdef / butterfly / b2b = c62 -> every registered clause holds
  by construction; lab battery 117 (= c62). Needs build + identity check; real test = upload (red_rl headon x2).
  User's call.

## 11-21 14:20 RC3 DECK-GUARD FIX (user "start the deck-guard fix") - variants + rules registered before any RC3 game
- Diagnosis (scratchpad dkcells.py: deterministic replays of c62's 9 lab deck losses + rc2_oc0's 42 RC2-gate pdef
  deck losses, all 51 reproduce): 49 / 51 enter the guard INVERTED (|roll| 110-172 deg) in a press_always pull-down
  (nose dropping ~24 deg/s at 6 g) at 2.95-3.6 kft, pitch -40..-66, sink 290-430 fps (or 4.5-5.6 kft at 480 kt);
  roll-out + pull-out costs 1.9-2.6 kft (2.6-3.5 kft at 480 kt) -> deck. 2 / 51: dive > 520 kt with the foe abeam,
  recover_fast_dive pulls sideways (pitch -65..-71 for 4.5 s). low_altitude(1,500 ft, 5 s) is linear in the CURRENT
  sink, so a steepening dive trips it at ~6.4 s to the deck. c62 survives the same mx_09 geometry only because its
  +700 ft one_circle_slow starts the dive 500 ft higher (bottom 1,650 ft). Already ruled out (11-20): emergency
  aim_alt 30,000 (got shot), g_burst 1.0 (same pitch rate), earlier single trigger (costs the low fight).
- Variants (lab/r2_tools/mk_rc3.py -> my_agents/_sweep/finals/rc3/, validator PASS): OR term on the low-guard
  trigger = [time to deck < T s (low_altitude 1,000 ft, T s) AND below 4,500 ft now], fires earlier only in a fast
  sink near the deck; level / shallow flight and recovery actions unchanged. Only pdef_mode deck_guard and b2b_c0..c3
  deck_stab + deck_guard (9 triggers); root, neutral_mode, bfly_mode untouched (identity by construction).
  rc3_dg9 (T 9 s), rc3_dg11 (T 11 s) on c62_rc; rc3_oc0dg9 = rc2_oc0 + T 9 s (info: RC2 pdef aim 0 deck-safe?).
- P1 CRASH PANEL (design cells, deterministic): c62's 5 pdef / b2b deck-loss cells x c62 / dg9 / dg11; rc2_oc0's 42
  pdef deck-loss cells x oc0dg9. Reported as deck L and W-D-L.
- P2 STRESS (chain278, --fast): perch_offense --side red rc_popps (19) x rc_pseeds (4) and back_to_back rc_popps x
  rc_2seeds (4, one per energy cell): c62, dg9, dg11 (n 76 per scenario per tree).
- P3 DEV (chain278, --fast; spent c61-gate sets; c61_rc rows = c62 in pdef / b2b by construction + 11-21 smoke):
  pdef g61_opps (154) x g61_pd (2) n 308, b2b g61_half (77) x g61_b2b (4) n 308: dg9, dg11 vs c61_rc rows.
- QUALIFY (c62-based): P1 deck L < c62's AND P2 pooled dpts >= 0 AND P2 deckL <= c62's AND P3 pdef and b2b each
  dpts >= -0.03 AND deckL <= base AND flips - <= flips + + 2. LEAD = qualifier with the higher P3 league-weighted dpts
  (pdef 2 : b2b 4); tie -> dg9 (smaller change). None qualifies -> c62 stays, report.
- GATE (LEAD only; clauses registered with the dev verdict, before any gate game): fresh seeds (newseeds.py), held-out
  pool rc2_gate_opps; pdef + b2b + identity elsewhere.
- 14:20 P1 CRASH PANEL RESULT (scratchpad dkcells.py, p1.txt): c62's 5 pdef / b2b deck-loss cells: c62 0-0-5 (5 deck)
  | dg9 3-0-2 (1 deck) | dg11 3-0-2 (1 deck). The deck L left = pdef bf_03 s153446182 (fast dive > 520 kt, foe abeam:
  sideways recover_fast_dive, not a trigger problem); mx_06 b2b s3804019381 now L shot (was deck). dg9 bottoms 1,256-
  2,447 ft, dg11 1,664-2,723 ft. rc2_oc0's 42 pdef deck cells x oc0dg9: 40 W (health_zero), 2 deck (bf_03 fast-dive
  sideways; bf_29 s2856608728 = 483 kt inverted from 5.6 kft, above the 4,500 ft cap), bottoms 1,074-1,406 ft (thin).
- 14:21 chain278 launched (P2 stress, P3 dev, then info rc3i_pdef = oc0dg9 on P3 pdef); marker lab/results/rc3_dev.done
  after P3; log lab/results/rc3.log; scorer scratchpad rc3score.py (registered QUALIFY / LEAD).

### 11-21 15:51 RC3 DEV verdict (chain278, rule 14:20 applied to the completed parts): NONE qualifies -> c62_rc stays
- P2 stress complete, P3 pdef complete (P3 b2b + oc0dg9 info still running; they cannot change the verdict).
- rc3_dg9: P2 pdef c62 58-0-14 -> 53-0-19, -0.208 [-0.458,+0.000], flips +0/-5 (mut_03 / mx_01 / mx_15: late W at
  138-210 s -> L by gunfire at 60-95 s), deckL 0 -> 0; P2 b2b +0.042, deckL 1 -> 0; P2 pooled -0.083 (clause >= 0 FAIL).
  P3 pdef -0.019 [-0.058,+0.019], flips +1/-3, deckL 2 -> 3 (clause FAIL).
- rc3_dg11: P2 pooled -0.062 (FAIL); P3 pdef -0.039 [-0.078,-0.010] (FAIL), flips +0/-4.
- Reading: the earlier trigger cuts the crash cells (P1 5 -> 1) but gives up the late low pdef fight (same trade as
  11-18 la4 / floors +500). Without a pitch / roll condition the guard cannot tell an inverted steepening dive from the
  low fight. RC3 line CLOSED for pdef as built; b2b-only early trigger = possible post-hoc split (P3 b2b info pending).
- Weakness map (scratchpad weak.py, c62-identical rows on held-out sets, lab pools): league pts lost per 16-game
  pairing 4.96 = butterfly 2.77 (1,328 g, 2.308 pts/g, 240 / 303 L shot at 15-60 s = first pass; 210 L vs mx10-12
  mirror mutants, other pools 2.682; red 178 L vs blue 125) + b2b 1.56 (308 g, 2.610; 29 / 38 L at 15-60 s; 28 vs mx;
  blue 29 L vs red 9) + pdef 0.54 (332 g, 2.729; 23 / 29 L shot at 73-98 s = late low fight, 3 deck) + neutral 0.07 +
  perch attack 0.02. Real: battery 105 / 120 (red_rl x4, tactician po x1); JUJU-type level low turner not re-tested.
- 16:17 P3 dev done (16:15): DEV: none qualifies -> c62 stays (final). P3 b2b info: dg9 267-3-38 -> 268-3-37, +0.010
  [-0.019,+0.039], flips +2/-1, deckL 2 -> 0; dg11 -0.010 [-0.049,+0.029], flips +2/-3, deckL 2 -> 1. b2b part of
  dg9 clean in P2 + P3 (+0.042 / +0.010, deck 3 -> 0, flips +4/-2) = post-hoc b2b-only split; small (<= ~+0.17 pts per
  16-game pairing); needs its own gate; not started (user's call).
- 16:43 INFO (chain278 done 16:43): rc3_oc0dg9 pdef vs c61 rows (g61 pdef set) 263-1-44 -> 260-1-47, -0.029
  [-0.088,+0.029], dHP +0.1, flips +3/-6, deckL 2 -> 1. The early trigger stops oc0's deck collapse here but the combo is
  still no better than c62 in pdef -> for RC2 keep pdef_mode untouched (= amended option, user's call).

## 11-21 19:49 BUTTERFLY HP STUDY (user "Butterfly HP study"; read-only; scratchpad r3hp.py / hptrace.py on realscan rows)
- R3 HP-at-timeout style = EXTEND TO TIMEOUT after winning pass 1. GH_StR: 9 / 9 live games timeout W. Final
  s1010311993 trace: P1 at ~13 s (HP 42 vs 26), then tail-on (ATA 176-179) at full AB 477 -> 760 kt while LOVEATTACK
  chases at 465 kt (capped schedule, no rundown); range 9 -> 168 kft; no second pass. R3 timeouts 20 / 261 (live 9 / 21).
- Removed by rule: extend capped 60 s / game from R4 (rulebook 10.4 cites R3); every other pursuit aims at the foe,
  rundown uncapped -> the leader must turn back. Cap-era real games: timeouts 5 / 357 (R4 2 / 249, scrims 3 / 108).
  (r4-rules memory already said so on 11-02 - study confirms with data.)
- Butterfly now = gun duel: P1 ~10-13 s near-even mutual trade between good teams, kill at P2 (25-40 s). c57 (= c62
  bfly) vs WT scrims 3-1: P1 taken 52-63 / dealt 51-59 (lost P1 by 1-11 HP every game); WT nose < 5 deg at 8.9 s vs
  ours 17 (WT bleeds to ~346 kt in the turn-in, we hold 380-430 descending on bf_turnin aim -1,500, then pull +12 deg
  into the pass); in the window our ATA 6-8 vs WT 3-4. The L = P2 entry 17 vs 7 deg. R3 V23 vs top-7: 8-0-20, P1 won
  5 / 28; vs rest 191-0-17-4X.
- Residual HP levers sized (lab c62-identical bf_meas): late extend (>= 240 s) - 39 / 1,328 games reach 240 s, 7 L
  -> <= +0.016 pts / g, not worth a gate. HP margin in wins = 62 HP kept (P1 trade = aim, closed 11-18/19).
  Losses are close (foe keeps 20.6 HP avg).
- VERDICT: no butterfly HP lever under current rules; nothing built. Butterfly levers left = P1 aim / turn-in vs
  high-turn-in trackers (tuned through R3 cycles 1-7 + bfevo, aim probes closed 11-18/19) and P2 re-merge (mk_pm FAIL 11-20).

## 11-21 23:40 RC3 b2b-ONLY GATE (user "Gate the back-to-back-only 9 s deck trigger") - registered before any gate game
- POST-HOC split of rc3_dg9 (dev 16:17: b2b part clean in P2 + P3, +0.042 / +0.010, deck 3 -> 0, flips +4/-2).
  rc3_b2b9 = c62_rc + RC3 early deck trigger (T 9 s) on b2b_c0..c3 deck_stab + deck_guard only (8 triggers; pdef_mode
  untouched). lab/r2_tools/mk_rc3.py rc3_b2b9 -> my_agents/_sweep/finals/rc3/rc3_b2b9.yaml, validator PASS.
  Structural identity (scratchpad idb2b9.py): 24 top-level children, only b2b_c0..c3 differ from c62_rc and they equal
  rc3_dg9's. b2b latch needs NOT foe_threat + nose_far 137 at elapsed < 1 s; the lab battery has no b2b.
- Pool lab/_chk/rc2_gate_opps.txt (166; 0 overlap by path with g61_half / g61_opps / rc_popps / nl_opps / pd_opps /
  st_opps; never played back_to_back). Seeds lab/_chk/b2b9_gate_seeds.txt (8, random 202611215, no collision with 1,550
  used seeds; 2 per energy cell, ordered so every cell plays one blue and one red seed).
- Clauses (--fast, paired, fresh rows only; c62_rc and rc3_b2b9 both played in chain279):
  (a) back_to_back, rc2_gate_opps x b2b9_gate_seeds (n 1,328 per tree): dpts >= 0 AND opp-CI lower > -0.03 AND
      dHP >= 0 AND deckL <= base AND flips - <= flips + + 2.
  (b) identity smoke: rc3_b2b9 rows = c62's existing rc2g rows (tag, condition, HP, time, points) on perch defence
      (--side red) and perch attack (--side blue) lab/_chk/b2b9_id_opps.txt (first 12 of rc2_gate_opps) x rc2g_pp
      (24 each), neutral b2b9_id_opps x rc2g_neu (24), butterfly --both nl_opps x rc2g_bf (48): every row identical.
- Verdict: PASS iff (a) AND (b) -> adoptable build = rc3_b2b9 under a new bare code name; league value = dpts x 4
  b2b games per 16-game pairing; no training-centre effect (battery has no b2b). Adoption = user's call. FAIL -> c62
  stays. Reported, not vetoes: by side, by energy cell, by family, deck L cells, paired win time.
- chain279 (lab/r2_tools/chain279.ps1; log lab/results/b2b9g.log, marker lab/results/b2b9_gate.done); scorer scratchpad
  b2b9score.py (imports rc3score rows / summary).
- 11-22 02:04 chain279 done (exit 0; keep-awake released 02:04). VERDICT: PASS ((a) AND (b)).
  (b) identity: pdef 24/24, perch attack 24/24, neutral 24/24, butterfly 48/48 rows identical to c62's rc2g rows.
  (a) b2b n 1,328: c62 1179-20-129 -> rc3_b2b9 1183-19-126, dpts +0.008 opp-CI [-0.005,+0.024], dHP +0.2,
      flips +7/-3, deckL 4 -> 1. League value +0.03 pts per 16-game pairing (small).
  Reported: blue -0.002 (+3/-3, deck 1 -> 1), red +0.018 [+0.005,+0.036] (+4/-0, deck 3 -> 0); cells 0 / 1 / 2 / 3
  +0.000 / +0.018 / +0.024 / -0.009; families adv -0.016, bf +0.010, mut 0, mx +0.025, rf 0; paired W-W win time
  70.5 -> 73.4 s (n 1,176; league tiebreak = HP then kills, not time). Losses (all blue): adv10_v/adv_23 s3177777430
  W 93.6 -> L hard_deck 46.3; mut11_v/mut_13 s3177777430 W 181 -> L 66.6; mx11/mx_13 s1022101259 W 87.9 -> L 107.8.
- New deck L traced (scratchpad dkcells.py / dkentry.py, b2b9dk/): both trees identical to 39.9 s (gun_track roll-
  through, pitch -18 -> -65, roll -131 -> +175, Nz 5). rc3_b2b9's early trigger fires at 39.9 s, 4,316 ft, roll +175
  (inverted) -> recover_deck_stab_lo then recover_deck_stab (mode stable) push Nz -0.2..-2.9 inverted for ~2 s, sink
  to 512 fps -> recover_hard_deck at 2,834 ft rolls upright too late -> 1,000 ft at 46.3 s. c62 fires 1 s later at
  3,883 ft, roll +86 (gun_track had rolled out) -> stable recovery rolls level, Nz 6+, bottoms at 2,379 ft.
  = known stable-mode trade (R4 cycle 13/14: stable chosen because the regulated recovery pulls toward a foe below into
  the deck; stable entered inverted = negative-g push). DSL has no roll condition -> no clean guard. Not a veto.
- Adoption = user's call. If adopted: league file my_agents/_sweep/finals/rc3/rc3_b2b9.yaml (agent_name rc3_b2b9,
  sha256 406fbb58...); no training-centre effect (battery has no b2b). Nothing adopted, nothing committed.
- 11-22 user "Adopt rc3_b2b9" -> LEAGUE CANDIDATE = rc3_b2b9: my_agents/SUBMIT_finals.yaml (agent_name rc3_b2b9, parsed
  tree identical to my_agents/_sweep/finals/rc3/rc3_b2b9.yaml, tools/validate_agent.py PASS, sha256 d58d3302157da79a...).
  Upload file = my_agents/_sweep/finals/rc3/rc3_b2b9.yaml (bare code name, sha256 406fbb5861467a18..., validator PASS).
  Previous pick c62_rc kept at my_agents/_sweep/finals/rc/c62_rc.yaml (parsed == the old SUBMIT_finals.yaml, checked
  before the overwrite). Differs from c62 only in b2b_c0..c3 (identity smoke 120/120). Scrims: rc3_b2b9 for every
  scenario (= c62 outside back_to_back). Nothing committed.
- 11-22 lab battery rc3_b2b9 (lab/r2_tools/battery.py -> lab/results/batt_rc3_b2b9.json, prov stamped): 117 39-0-1,
  all 40 rows identical to batt_c62_rc.json (tag, condition, HP, time, ATA, WEZ) -> no training-centre change in the
  lab; real c62 battery 105 35-0-5 stands for rc3_b2b9.

## 11-22 REAL SCRIMS 13:23 (acmi_scrim_agent 20261122_*, 32 games = 8 scrims; user "Accept all 7" + one later GH_StR neutral)
- Agent: user uploaded rc3_b2b9 (replays carry no agent name; outside b2b it is identical to c62). Rows:
  lab/results/real/scrim_all.jsonl (realscan, all 84 scrim files; own study only, rulebook 11.3). Total 25-0-7 (75 / 96).
  GH_StR neutral x3 12-0 (identical games: same seeds, same agent; kills 191-263 s or timeout HP 100 vs 60-79),
  GH_StR b2b 4-0 (pass-1 kills 26-34 s), GH_StR perch 4-0 (def W 222.7 s with 8.1 HP left; def W foe hard deck 30 s),
  GH_StR butterfly 1-3, LOVEATTACK neutral 1-3, namu_wiki neutral 3-1.
- LOVEATTACK neutral = real low turner (foe min alt 1,228-1,666 ft; = JUJU / lab lt1800 hole):
  s1917832445 red L hard deck 47.9 s, 0 dmg: HO pass at 41 s (3,000 ft), press_always rolls through (roll +84 -> +133,
  pitch +11 -> -40) with the foe now behind; recover_hard_deck at 44.0 s, 2,729 ft, pitch -50, roll +121, sink 328 fps,
  foe ATA 115 (abeam-behind, 2,505 ft): Nz 6.8-7.6 but the aim point 4,000 ft over the foe turns us toward it (roll
  121 -> 41 in 3.7 s, pitch -58 -> -23) -> 1,000 ft at 47.9 s. = RC1 "aim point over an abeam foe turns, not pulls"
  (11-21 lt1800 crash trace). s3983940447 blue L 198.6 s (0 dealt; hit 177-198 s in recover_hard_deck_lo / press) and
  s3683890511 red L 282.3 s (first blood 19.7 at 43 s, then hit 250-282 s): low circle 1,200-2,000 ft, recover_* 28-48 %
  of 60-230 s; yaw rates equal in press (19.4 / 19.5), our ATA drifts +0.9..+1.5 deg/s while recovering (= JUJU 11-20).
  s3824149955 blue W: foe hard deck 62.6 s after our 15.3 dmg at 43.5 s.
- GH_StR butterfly (R3 1-3 too; now with the 60 s extend cap): P1 ~11 s even (take 55-70, deal 54-62; ATA ours 5-8 vs
  theirs 0.1-2.3). Then GH_StR extends 60 s (to 700 kt, 94 kft range) while we rd_chase. L x3: they extend LOW
  (~4,000 ft), turn back ~75 s; we press_always / ho_pure dive from 14 kft at -42 deg, 650 kt -> P2 at ~93 s, 7,000 ft:
  recover_fast_dive fires mid-pass (sink 886 fps), we take 15-25 vs deal 5-24; zoom to 10.5 kft at 286 kt -> P3 at
  ~108 s ATA 21-22 vs theirs 4.7-5.1 -> dead. W x1 (s777037865): foe stayed high (15.9 kft), our P2 level 482 kt,
  ATA 2.9 vs 14.5, dealt 38.
- namu_wiki s3683890511 red L 107.7 s: repeated HO passes every ~19 s, we ~2,000 ft above diving at them; after the
  20 deg tier opens (60 s) their ATA 15-16 vs ours 20-22 at each pass -> hit 35 / 44 / 21, 0 dealt. Other 3 W.
- Levers (not built, user's call): (1) neutral recovery geometry with the foe off the nose (the deck L; the lab lt1800
  crash cells reproduce it); (2) butterfly P2 approach vs a foe that extends low (steep 650 kt dive -> fast-dive guard
  mid-pass; needs a new extend-low butterfly archetype); (3) neutral low-turner circle (open hole; stalemate breakers,
  Lufbery node, guard-floor changes all closed).

## 11-22 BUTTERFLY PASS 2 (user "Butterfly pass 2") - rules registered before any A11 or variant game
- Target (real GH_StR scrims 11-22, 3 L): even pass 1, foe extends 60 s and reverses ~9,000 ft below us; our rd_chase
  (rundown = max thrust) has us at 690 kt, press_always / ho_pure dive at the low foe (-42 deg, 650 kt), bfly_mode's
  fast-dive guard (low_altitude 3,500 ft / 5 s AND above 520 kt) fires mid-pass and aims 4,000 ft over the foe ->
  nose off the foe in the gun envelope (-15..-25 HP) -> slow zoom -> pass 3 lost.
- Opponents (GENERIC, hand-built, not fitted): lab/archetypes/a10_extlo_a/b/c + a10_exthi (info only: their own turn-in
  was too loose, rc3_b2b9 64-0 HP +91.3, kills at 78-111 s; lab/results/bf2_repro.jsonl) -> A11 = same extension /
  reversal with a mirrored opening (turn-in aim -1,500 until 20 s / 6,000 ft, stable pure head-on inside 6,500 ft):
  a11_extlo_a (extend aim -1,500, reversal aim -5,000), _b (-3,000 / -3,000), _c (0 / -5,000), a11_exthi (0 / 0,
  control). List lab/_chk/bf2_probe_opps2.txt.
- Variants (lab/r2_tools/mk_bf2.py on rc3_b2b9 -> my_agents/_sweep/finals/bf2/, validator PASS; only bfly_mode
  differs, checked: top-level child [4] only): bf2_fdlo (recover_fast_dive aims 1,500 ft over the foe while the deck
  is >= 6 s away = c59's neutral split, fast guard only), bf2_rdcap (rd_chase only below the guard's 520 kt bound),
  bf2_capfd (both).
- PROBE (diagnostic + screen): butterfly --both, A11 x lab/_chk/bf2_probe_seeds.txt (8), scans on, n 64 per tree,
  rc3_b2b9 + 3 variants.
  REPRO (base only): reproduced iff rc3_b2b9 has >= 4 non-W games vs A11 whose pass 2 is at >= 520 kt or with damage
  taken in recover_fast_dive. Not reproduced -> stop and report (lab blind to the mechanism), no variant qualifies.
  QUALIFY: probe dpts > 0 AND flips - <= 1 AND deckL <= base.
- DEV (side effects): butterfly lab/_chk/rc2_dev_opps.txt (42) x lab/_chk/bf2_dev_seeds.txt (4 fresh), sides
  alternate, --fast, n 168 per tree. QUALIFY also needs dev dpts >= -0.03 AND flips - <= flips + + 1 AND
  deckL <= base + 1.
  LEAD = qualifier with the highest probe dpts; tie -> higher dev dpts -> simpler (rdcap, fdlo, capfd).
- GATE (lab/_chk/bf2_gate_seeds.txt, 8 fresh, drawn now; rc3_b2b9 and LEAD both played):
  (a) butterfly lab/_chk/rc2_gate_opps.txt (166, 0 overlap with rc2_dev_opps) x bf2_gate_seeds, sides alternate,
      --fast, n 1,328 per tree: dpts >= 0 AND opp-CI lower > -0.03 AND dHP >= 0 AND deckL <= base AND
      flips - <= flips + + 2.
  (b) A11 x bf2_gate_seeds --both (n 64): dpts > 0 AND flips - <= 1 (the targeted gain replicates on fresh seeds).
  (c) identity: LEAD rows identical to rc3_b2b9's (tag, condition, HP, time, points) on perch defence / perch attack /
      neutral (b2b9i_pdef / _patt / _neu, 24 each) and back_to_back b2b9_id_opps x b2b9_gate_seeds (96, vs
      b2b9g_b2b rows).
  Verdict PASS iff (a) AND (b) AND (c). Adoption = user's call. League value = dpts x 4 butterfly games per 16-game
  pairing (+ finals butterfly bout). Reported, not vetoes: by side, family, paired win time, probe P2 metrics.

## 11-22 15:30 BF2 VERDICT: no variant qualifies, LEAD none -> no gate (registered stop). rc3_b2b9 unchanged.
- chain280 done (probe lab/results/bf2p.jsonl 256 rows, dev bf2d.jsonl 672 rows, 0 errors). Scorer scratchpad
  bf2score.py, diagnostics bf2diag.py / bf2p1.py.
- REPRO (registered bar): rc3_b2b9 vs A11 51-0-13; all 13 non-W have P2 >= 520 kt or fast-dive damage -> REPRODUCED.
  Caveat: the bar was loose (base P2 mean 545 kt). The exact GH_StR mechanism (damage taken in recover_fast_dive
  mid-P2) appears in 2 games only: a11_extlo_c seed 1013476405 blue + red, P2 646 kt, 43.8 HP taken in
  recover_fast_dive. Other base losses: a11_exthi 4 L (P1 lost by 4-11 HP, P2 even, dead ~90 s); extlo_b/c 6 L (P2 at
  3,600-4,500 ft both miss, ATA 34-84 vs 26-77, no damage, then slow P3 at 243-346 kt lost); extlo_a 1 own hard_deck.
  By family base: exthi 12-4, extlo_a 15-1, extlo_b 11-5, extlo_c 13-3.
- bf2_rdcap: probe 51-13 -> 51-13 dpts +0.000, flips +7/-7, deckL 1 -> 0 (FAIL: dpts > 0, flips - <= 1). Fixes both
  fast-dive games (P2 564-573 kt, W) but 5 of the 7 UP flips are wins at 77-81 s by the ARCHETYPE's own hard_deck in
  its low reversal = artifact, not credible gain. DOWN 6 vs a11_exthi (level reversal): P2 at 462-488 kt vs 438-448
  (base 527-541 vs 386-391) = even P2 exchange (35/35) after a lost P1 -> L at 97 s; base wins those on the P2 speed
  edge (takes 29-34, deals 39-42). exthi 12-4 -> 6-10. Dev 120-0-48 -> 119-0-49 dpts -0.018 (bf_33 3771126509 red).
- bf2_fdlo: probe 51-13 -> 50-14 dpts -0.047 flips +0/-1 (FAIL). Fast-dive damage gone (0 games) but both fast-dive
  games still L (damage moves to other nodes). Dev identical 168/168 (the fast guard never fires with deck >= 6 s).
- bf2_capfd: probe 52-12 dpts +0.047 flips +8/-7 (FAIL flips). Same 6 exthi losses. Dev = rdcap.
- NEW FINDING (diagnostic, not a candidate): butterfly P1 head-on aim. Probe base P1: taken 63.4 / dealt 64.6 (mean
  even) but P1 lost in 40/64 games; ATA min ours 3.8 vs foe 1.1 with the SAME node params (A11 copies bf_turnin /
  ho_pure / gun_track). Real GH_StR butterfly scrims 11-22 show the same: P1 ATA min ours 5.2-8.1 vs theirs 0.1-2.3;
  P1 lost by 8 / 4 / -3 / 15 HP (W, L, L, L). Real P2: W at 482 kt (dealt 38, took 13); 3 L at 633-653 kt (P2 lost
  10 / 10 / 1, then P3). Lab trace (scratchpad bf2t/, base vs a11_exthi 4045426752 blue, tick-exact W 2-0): ATA equal
  at 10.0 s (2.5 / 2.9, both stable pure), ours drifts to 4.4-7.0 from 10.5 s while the foe holds 1.2-3.1; HP equal
  to 11.5 s, -6 HP by 12.0 s. Only differences left in the window: our doctrine (energy_backoff_floor 0.8 vs default
  0.5, slant_ft 4000/4500) and one one_circle_slow tick at 9.0 s. Not tested; doctrine is global (all scenarios).
- Next levers (none started, user's call): (1) P1 aim study (diagnose the ATA gap, then a bfly-only or registered
  global fix); (2) BF2 round 2: rd_chase cap only when the foe is well below (keeps the exthi speed edge, targets the
  fast-dive dive), fresh seeds, new registration.

## 11-22 15:40 P1 AIM STUDY (user "P1 aim study") - diagnosis, lab only, no candidate yet
- Tools (scratchpad): p1run.py (plays butterfly cells for 16 s with ACMI and measures the first gun window: damage
  both ways, ATA at 3,000 ft entry / min / mean, share of window ticks with ATA < 2 deg = the 50 HP/s step, Nz, our
  nodes, power-state seconds before 9.5 s, range peak, KCAS at 6 s) - tick-exact vs full games (8/8 P1 damage =
  bf2p rows). acmil2.py = raw ACMI trace with L1 node / L2 mode, gmode, pwr / AOA / Gtarget / velocity-vector ATA.
- TOOL FIX: scratchpad realtrace.py printed range x 3.28 (ACMI Distance is already ft, lab and server files alike);
  range figures quoted from realtrace before 11-22 15:40 are 3.28x too big. Repo tools (league_scan) are correct.
- Mechanism (lab trace, rc3_b2b9 vs a11_exthi 4045426752 blue, P1 lost 64.5 / 58.4): node for node the turn-in is
  identical (bf_turnin = A11 turn_in, aim -1,500; one_circle_slow = A11 press_always; ho_pure = A11 ho_stable;
  gun_track identical). Only the doctrine differs. Our slant_ft_hi 4,500 sets the AB_entry threshold at 2 x 4,500 =
  9,000 ft (default 12,000): the butterfly turn-in opens to ~10,400 ft, so we run pwr AB_entry from 2.5 to ~7 s
  while the foe decelerates -> 20-40 kt faster in the turn (422 vs 402 kt at 3.5 s, 408 vs 372 at 5.5 s) -> wider
  turn; velocity vector 1.6-2.3 deg further off the LOS from 8.75 s; at 9.0 s the foe also gets the default
  initial pull (7 g at 5,840 ft slant; ours only inside 4,500-4,000). In stable_track both noses are on (ATA 3.0 vs
  3.6 at 10.0 s), then as AOA unloads our nose falls back toward our worse flight path: ATA 4-7 deg vs 1-3 through
  the window (regulate 2 g vs the foe's track_lock) -> -6 HP.
- Factor test (24 fresh study seeds, lab/_chk none - scratchpad p1/study_seeds.txt, x both sides vs a11_exthi,
  n 48 each): rc3_b2b9 P1 taken 62.1 dealt 67.7 = +5.6 HP, won 29 lost 15, window ATA < 2 deg 46 % vs 16 %.
  Without our doctrine (d_nodoc) or with default slant only (d_slant): exact mirror (72.1 / 72.1, 10-10) =
  A11 vs A11. energy_backoff_floor has no P1 effect (d_ebf = base exactly). A11 + our doctrine = base exactly.
  => P1 vs a default-doctrine mirror is decided by the doctrine slant alone, and ours WINS it on average
  (+5.6 HP / game; probe seeds +1.2). Per seed it is a coin: 7 of 24 seeds lose (-2 .. -16 HP), 2 tie, 15 win
  (+4 .. +20). The BF2 probe seeds happened to hold several losing ones -> the "P1 deficit" in the BF2 verdict was
  seed selection, not a general aim gap (ATA min was the wrong metric; the <2 deg share decides).

## 11-22 15:45 P1A TURN-IN FIX (user "P1 aim study") - rules registered before any candidate or A12 game
- Target: butterfly pass 1 (first gun window). Lab: the doctrine slant (ours 4,000 / 4,500 ft) decides P1; the
  default doctrine is +7.1 HP better in P1 vs the broad dev pool (35 / 42 opponents gain), and real butterfly scrims
  lost P1 10 / 12 (mean -3.9 HP). Doctrine is global (b2b / head-on tuned), so the candidates touch only the
  butterfly turn-in.
- Attribution (scratchpad p1/diag2.jsonl, attr.py; power / gmode seconds from the raw L2 messages): vs the broad
  pool we run AB_entry 4.47 s per turn-in (every game), the foes 1.15 s, d_nodoc 0.12 s; KCAS at 6 s 389 / 369 /
  363. d_nodoc P1 gain +5.1 HP where it gets no initial pull (n 92) and +9.6 where it does (n 76). vs the A11 mirror
  the sign follows the default twin's initial pull: -8.5 HP for default where it gets none (n 38, foe also on AB
  because the turn-in opens past 12 kft: we win P1 by 10-20), +7.4 where it does (n 18, turn-in peak 9-12 kft: only
  we run AB, we reach 6,000 ft earlier and pull ~5 g regulate while the foe pulls its 7 g initial pull -> its flight
  path ~2 deg better at the window). The 4 fixed real scrim seeds are all in that regime (vs the mirror -14.2 /
  -17.8 / -4.1 / -3.2 HP) = the real P1 losses (10 / 12).
- Candidates (lab/r2_tools/mk_p1a.py on rc3_b2b9; only bfly_mode changes, checked: top-level child [4] only, doctrine
  unchanged): p1a_ti0 (bf_turnin aim 0 instead of -1,500 ft under the foe = no dive speed on top of the AB),
  p1a_ti15 (bf_turnin aim +1,500 ft = climbing turn-in, trades the AB speed for height), p1a_hp120 (new node ho_p1
  before ho_pure: first 20 s only, is_head_on 120 (ho_pure 150), 6,500-3,000 ft, closing >= 600 fps -> pure stable
  aim 0 = stable_track pointing pull in the window where default foes get the initial pull). Other scenarios
  identical by construction (mode latches hold 300 s from < 1 s).
- Opponents: mirror family M = lab/_chk/p1a_mirror_opps.txt (a11_exthi + a12_tilvl / a12_tiup / a12_tiup3; generic,
  hand-built, default doctrine; A12 = turn-in plane family, NOT fitted to any replay); broad B =
  lab/_chk/rc2_dev_opps.txt (42).
- Seeds (fresh, scratchpad newseeds.py salts 11223 / 11224 / 11225): P1 screen lab/_chk/p1a_p1dev_seeds.txt (16),
  full dev lab/_chk/p1a_dev_seeds.txt (8), gate lab/_chk/p1a_gate_seeds.txt (8).
- S1 P1 SCREEN (scratchpad p1run.py, 16 s games): M x 16 P1 seeds --both (n 128 per tree) and B x the first 4 P1
  seeds --both (n 336). Metric = mean P1 (dealt - taken) gain vs rc3_b2b9, paired.
  REPRO (A12 validity, base only): rc3_b2b9 mean P1 diff vs A12 (n 96) < 0; else A12 is reported only and the M
  clause uses a11_exthi alone.
  S1 pass: gain >= +2.0 HP on B AND >= -2.0 HP on M.
- S2 FULL DEV (lab/league.py butterfly, S1 passers only): B x the first 4 dev seeds, sides alternate, --fast
  (n 168 per tree): dpts >= -0.03 AND flips - <= flips + + 1 AND deckL <= base + 1; M x 8 dev seeds --both with
  scans (n 64): dpts >= 0.
- QUALIFY = S1 AND S2. LEAD = qualifier with the highest B dev dpts; tie -> M dev dpts -> S1 gain on B -> hp120, ti0, ti15.
- GATE (LEAD vs rc3_b2b9, gate seeds): (a) butterfly lab/_chk/rc2_gate_opps.txt (166) x 8 gate seeds, sides
  alternate, --fast (n 1,328): dpts >= 0 AND opp-CI lower > -0.03 AND dHP >= 0 AND deckL <= base AND
  flips - <= flips + + 2. (b) M x 8 gate seeds --both (n 64): dpts >= 0. (c) identity vs rc3_b2b9 rows on perch
  defence / perch attack / neutral (b2b9i_pdef / _patt / _neu, 24 each) and back_to_back (b2b9_id_opps x
  b2b9_gate_seeds, 96, vs b2b9g_b2b rows). Verdict PASS iff (a) AND (b) AND (c). Adoption = user's call.
  League value = dpts x 4 butterfly games per 16-game pairing (+ finals butterfly bout).
- Global route (doctrine slant_ft_hi 6000 = d_nodoc's +7.1 HP P1): NOT a candidate here; all scenarios change and
  the 4,000-4,500 band was tuned in R4 for b2b / head-on. Reported as an option needing its own multi-scenario gate.

## 11-22 STOPPED by user order ("stop and save") - P1A state, resume steps
- Stopped during S1 (P1 screen) after 102 / 1,856 cells (rows not resumable: the runner writes in cell order).
  No candidate result read, nothing adopted, nothing committed. No lab process left running.
- Saved out of the scratchpad into lab/results/p1a_study/: p1run.py, acmil2.py (raw ACMI trace: node / L2 mode,
  gmode, pwr / AOA / Gtarget / velocity-vector ATA), attr.py, s1score.py, s2score.py, rc3score.py, newseeds.py,
  study data (fac.jsonl, broad.jsonl, diag2.jsonl, study_seeds.txt, diagnostic trees trees/d_*.yaml),
  s1_cells.txt, s1_partial.jsonl.
- Built and registered (rules = 11-22 15:45 block): candidates my_agents/_sweep/finals/p1a/p1a_hp120 / p1a_ti0 /
  p1a_ti15 (lab/r2_tools/mk_p1a.py), opponents lab/archetypes/a12_tilvl / a12_tiup / a12_tiup3 (+ a11_exthi =
  lab/_chk/p1a_mirror_opps.txt), seeds lab/_chk/p1a_p1dev_seeds (16) / p1a_dev_seeds (8, p1a_dev4 = first 4) /
  p1a_gate_seeds (8). Chains written, not run: lab/r2_tools/chain281.ps1 (S2 dev, -Trees base + S1 passers),
  chain282.ps1 (gate, -Lead PATH).
- Resume (from D:/ai-combat-sdk2, PYTHONPATH="lab;lab/r2_tools"):
  1. S1: .venv/Scripts/python.exe lab/results/p1a_study/p1run.py run lab/results/p1a_study/s1_cells.txt
     lab/results/p1a_study/s1.jsonl 8 16 (~25 min), then python lab/results/p1a_study/s1score.py
     lab/results/p1a_study/s1.jsonl (REPRO + S1 pass per the 15:45 rules).
  2. S2: powershell -File lab/r2_tools/chain281.ps1 -Trees <rc3_b2b9 + S1 passers> (~45 min), then
     PYTHONPATH="lab;lab/r2_tools;lab/results/p1a_study" python lab/results/p1a_study/s2score.py <S1 passers>.
  3. GATE only if a LEAD: powershell -File lab/r2_tools/chain282.ps1 -Lead <LEAD yaml> (~2.5 h; (c) identity vs
     rc3_b2b9 rows in b2b9i_pdef / _patt / _neu and b2b9g_b2b).
- Open user decision: GH_StR butterfly scrim invite (11-22 14:35, file not submitted): send rc3_b2b9.yaml now, or
  wait for a P1A candidate as the real test (scrim seeds 225096538 / 255236846 / 3483118924 / 777037865 are all in
  the AB-only regime where rc3_b2b9 loses P1 to a default-doctrine mirror).
- 11-22 16:00 user "Send rc3_b2b9 now": handed my_agents/_sweep/finals/rc3/rc3_b2b9.yaml (agent_name rc3_b2b9,
  sha256 406fbb58...38ef, tree = SUBMIT_finals) for the GH_StR butterfly scrim; user uploads. Its replay = a real P1
  data point for the P1A study (own study only).

## 11-22 16:30 P1A S1 VERDICT (rules registered 11-22 15:45): no candidate passes S1 -> no S2, no gate; rc3_b2b9 unchanged
- Run: lab/results/p1a_study/s1.jsonl = the 102 rows of the stopped run (checked: aligned with the first 102 cells)
  + 1,754 new rows (s1_rest.jsonl) = 1,856 cells, 16 s butterfly. Power mode was Balanced (wall time only).
- REPRO: rc3_b2b9 mean P1 diff vs A12 (n 96) +28.9 HP, not < 0 -> A12 not valid; M clause = a11_exthi only (n 32).
- S1 (paired P1 gain vs rc3_b2b9; pass = B >= +2.0 AND M >= -2.0):
  p1a_hp120 B +0.01 (n 336), M +0.00 (n 32): fail. ho_p1 shows in all 456 windows, P1 changes in 17 / 464 cells
  (likely the doctrine gmode in that band overrides the node mode; not traced).
  p1a_ti0 B -5.81, M -23.57: fail (P1 won / lost B 262 / 23 -> 178 / 140, M 22 / 9 -> 0 / 32).
  p1a_ti15 B -30.77, M -52.10: fail (B -> 113 / 200, M -> 0 / 32).
- Window entry, B pool: base ~400 ft below the foe, 404 kt, ATA 2.3 deg, ATA < 2 deg share 45% (foe 21%); ti0
  ~200 ft above, 36% / 22%; ti15 ~800 ft above, 6% / 1%. vs the A11 mirror ti0 4% / 28%. So the bf_turnin dive aim
  -1,500 ft under the foe is a P1 strength, not the fault. Fresh P1 seeds vs the mirror: base P1 diff +3.8 (won 22 /
  lost 9). The AB-regime P1 loss (turn-in peak 9-12 kft, the real scrim seeds) is not fixed by the turn-in aim.
- Levers left (none started; user order needed): doctrine slant (global, needs its own multi-scenario gate); deeper
  dive turn-in aim -3,000 ft (untested, from the monotone aim trend; deck risk).

## 11-22 16:45 P1A-b DEEPER DIVE TURN-IN (user "Screen aim -3,000") - rules registered before any p1a_tim30 game
- Candidate p1a_tim30 = rc3_b2b9 with bfly_mode bf_turnin aim_above_ft -3,000 (was -1,500), nothing else
  (lab/r2_tools/mk_p1a.py; check: top-level child [4] only, doctrine unchanged). Source: the S1 aim trend
  (+1,500 / 0 / -1,500 ft = -30.8 / -5.8 / 0 HP on B); untested below -1,500. Risks: more turn-in speed (the AB
  regime of the real scrim seeds) and a lower P2 / P3 (deck).
- Opponents: B = lab/_chk/rc2_dev_opps.txt (42); M = a11_exthi only (A12 REPRO failed in S1, base +28.9; A12 rows
  are reported only, in every stage).
- S1b, fresh seeds lab/_chk/p1a_p1dev2_seeds.txt (16, newseeds salt 11226), base rerun on them: M = a11_exthi x 16
  seeds --both (n 32), B x the first 4 seeds --both (n 336), 16 s games (p1run.py). Pass = paired P1 gain
  >= +2.0 HP on B AND >= -2.0 HP on M (as S1).
  Info only, no criterion: a11_exthi x the 4 real scrim seeds (225096538 / 255236846 / 3483118924 / 777037865)
  --both (n 8), P1 diff base vs candidate.
- S2, only if S1b passes (chain281 -Trees rc3_b2b9 p1a_tim30, unchanged): B x p1a_dev4 seeds, sides alternate,
  --fast (n 168): dpts >= -0.03 AND flips - <= flips + + 1 AND deckL <= base + 1; M = a11_exthi rows of p1am
  (x 8 dev seeds --both, n 16): dpts >= 0.
- GATE, only if S2 passes (chain282 -Lead p1a_tim30, unchanged): (a) as registered 15:45 (rc2_gate_opps x 8 gate
  seeds, n 1,328: dpts >= 0 AND opp-CI lower > -0.03 AND dHP >= 0 AND deckL <= base AND flips - <= flips + + 2);
  (b) a11_exthi rows of p1ag_m (n 16): dpts >= 0; (c) identity vs rc3_b2b9 rows (b2b9i_pdef / _patt / _neu,
  b2b9g_b2b). PASS iff (a) AND (b) AND (c). Adoption = user's call.

## 11-22 16:50 P1A-b S1b VERDICT (rules 16:45): p1a_tim30 FAILS S1b -> no S2, no gate; rc3_b2b9 unchanged
- lab/results/p1a_study/s1b.jsonl (736 cells, fresh seeds p1a_p1dev2) + s1b_info.jsonl (16 cells).
- p1a_tim30 (turn-in aim -3,000 ft): B gain -37.87 HP (n 336; P1 won / lost 235 / 45 -> 0 / 248), M (a11_exthi)
  -38.90 (n 32; 20 / 11 -> 2 / 30). Window entry ATA 18.7 deg (base 2.5), Nz 6.8: the dive is too deep, the nose
  does not come back up before the window. ATA < 2 deg share 0% (base 39%).
- Turn-in aim curve (B gain vs -1,500): +1,500 -30.8 / 0 -5.8 / -1,500 0 / -3,000 -37.9 -> -1,500 sits at the peak
  of the tested points; a finer search (-1,000 / -2,000) could gain little and would tune on the lab pool. Not run.
- Info (real scrim seeds 225096538 / 255236846 / 3483118924 / 777037865 vs a11_exthi, n 8): base P1 lost 8 / 8
  (diff -9.9; ATA in 5.1 vs foe 3.1 deg, foe < 2 deg share 51%); tim30 4 / 4, diff 0.0 (both sides miss: ATA < 2 deg
  share 0% / 0%). The AB-regime P1 loss stays; the turn-in aim is not its lever. Lever left: doctrine slant (global,
  own multi-scenario gate), not started.

## 11-22 17:40 SL SLANT ROUTE (user "Plan slant route") - plan + rules registered before any sl game; runs on the user's go
- Why: the doctrine slant_ft_hi sets the AB_entry range threshold (2 x slant_ft_hi, docs/ACMI_MESSAGES.md; ours
  4,500 -> 9 kft, default 6,000 -> 12 kft) and the top of the 7 g initial-pull band (aspect > 120). The butterfly
  turn-in opens to 9-12 kft on ~1 / 3 of seeds -> only we run AB, lose P1 (lab mirror ~ -7 HP there, +8 elsewhere).
  League seeds are fresh each round; the 4 fixed scrim seeds all sit in that regime (= the real P1 losses 10 / 12).
  Turn-in aim is exhausted (P1A: +1,500 / 0 / -3,000 all worse than -1,500). No per-node power or slant field
  (docs/agent.schema.json); entry_kcas floor 450 is above our turn-in speed -> slant_ft_hi is the only AB lever.
- Prior evidence (R4_PLAN, b2b era, before the AB coupling was known): sh48 (hi 4,800) b2b W 59 -> 51 of 72,
  rejected; band 4,000-6,000 worse on the cycle-52 probe game (ATA 14 deg); s5560 (no latch shift) stopped after 9
  pairs (aim 2.6 -> 3.9 deg); no pull (lo = hi) good when aligned, bad on 5-7 deg approach errors; the verified
  ho_skip_latch (cycle 52 sk35, skip the pull when ATA <= 3.5 at 4,800-4,520 ft) lives only in b2b_c0..c3.
  => expect b2b / head-on risk; the gain is limited to the butterfly 9-12 kft regime.
- Candidates (lab/r2_tools/mk_sl.py on rc3_b2b9; validator PASS; diff checked: doctrine only, + the 4 b2b latch
  copies for 5560L). All three: slant_ft_hi 6,000 (AB threshold 12 kft); energy_backoff_floor 0.8 kept.
    sl_hi60   slant 4,000-6,000 (default band; latch unchanged)
    sl_5560L  slant 5,500-6,000 + ho_skip_latch window +1,500 ft (enter 6,300 / exit 5,450 / latch while >= 6,020)
              = the same 500 ft pulse and skip, 1,500 ft earlier
    sl_6060   slant 6,000-6,000 (empty band = no initial pull; latch unchanged)
- Seeds (fresh, newseeds salts 11227 / 11228): dev lab/_chk/sl_dev_seeds.txt (4), sl_devm_seeds.txt (8),
  sl_dev_b2b_seeds.txt (4, cells 0-3); gate sl_gate_seeds.txt (4), sl_gatem_seeds.txt (8), sl_gate_b2b_seeds.txt
  (4, cells 0-3). Pools: dev rc2_dev_opps (42), gate rc2_gate_opps (166), disjoint (checked); mirror a11_exthi.
- STAGE 1 DEV (paired vs rc3_b2b9, --fast, base + survivors only, in this order):
  1a back_to_back x sl_dev_b2b (n 168): KILL if dpts < -0.03 OR deckL > base + 1.
  1b butterfly x sl_dev, sides alternate (n 168) + a11_exthi x sl_devm --both (n 16): KILL if bf dpts < 0 OR
     mirror dpts < 0 OR deckL > base + 1.
  1c neutral_duel x sl_dev alternate (n 168); perch attack (perch_offense --side blue) and defence (--side red) x
     the first 2 sl_dev (n 84 each); headon --both x the first 2 (n 168): KILL if any dpts < -0.03.
  QUALIFY = survives 1a-1c AND L_dev = (4 neu + 2 patt + 2 pdef + 4 bf + 4 b2b) / 16 dpts >= +0.02.
  LEAD = highest L_dev; tie -> bf dpts -> order sl_5560L, sl_hi60, sl_6060. No qualifier -> stop, rc3_b2b9 stays.
- STAGE 2 GATE (LEAD vs rc3_b2b9, both played, rc2_gate_opps, --fast):
  (a) L_gate over neutral x the first 2 sl_gate alternate (n 332), patt / pdef x the first 2 (n 332 each),
      butterfly x 4 alternate (n 664), b2b x sl_gate_b2b (n 664): L >= 0 AND opp-CI lower > -0.03 (bootstrap over
      opponents of per-opponent L, 4,000 resamples, Random(1)) AND league-weighted dHP >= 0.
  (b) every league scenario dpts >= -0.05 AND summed deckL <= base AND summed flips - <= flips +.
  (c) headon --both x the first 2 sl_gate (n 664): dpts >= -0.03 (training-centre proxy).
  (d) lab battery (lab/r2_tools/battery.py, battery_v340d): points >= rc3_b2b9's 117 / 120.
  (e) a11_exthi x sl_gatem --both (n 16): dpts >= 0.
  PASS iff (a)-(e). Then real scrims (butterfly, b2b, neutral) before adoption; adoption = user's call.
- Compute (Balanced power ~1.4x slower): dev <= ~5 h if all 3 survive (1a ~50 min first), gate ~8 h (~6 h on Best
  performance). Chains + scorer are written only after the user's go.
- 11-22 18:50 user "keep going on creating the apex agent that can win any opponents": SL dev continues (1a running,
  chain283 PID 6072); a qualifying LEAD goes straight to the registered gate (lab/r2_tools/chain284.ps1, scorer
  lab/results/p1a_study/slgate.py, written now, before any gate game). Adoption stays the user's call.

## 11-22 19:15 SL STAGE 1a VERDICT (rules 17:40): all 3 KILLED in back_to_back -> slant route STOPPED; rc3_b2b9 unchanged
- lab/results/sld_b2b.jsonl (rc2_dev_opps x sl_dev_b2b, n 168 per tree; base rc3_b2b9 152-1-15):
  sl_5560L 139-1-28 dpts -0.232 opp-CI [-0.440,-0.048] dHP -3.3 flips +7/-20 deckL 0 -> 0
  sl_hi60  130-3-35 dpts -0.381 opp-CI [-0.595,-0.185] dHP -22.0 flips +6/-28 deckL 0 -> 1
  sl_6060  144-0-24 dpts -0.149 opp-CI [-0.304,-0.018] dHP -5.4 flips +5/-13 deckL 0 -> 1
- Every CI is below 0. Most DOWN flips are pass-1 kills at 25-40 s vs the mx_* family turned into losses: the R4
  slant (4,000-4,500 band, AB threshold 9 kft) is what wins the b2b pass 1. The butterfly AB-regime P1 loss stays;
  no lever left on the slant (doctrine global). Stages 1b / 1c and the gate not run (registered kill).

## 11-22 19:20 RX NEUTRAL OFF-NOSE DECK RECOVERY (user "keep going") - rules registered before any screen game
- Target: neutral deck losses with the foe off the nose (real LOVEATTACK s1917832445 red L hard deck 47.9 s, 0 dmg;
  lab a8_lowturn_1800 crash cells 3414913792 red / 2839403294 blue = 11-21 RC1 trace). Every neutral recovery
  (deck_guard / deck_stab) is pure pursuit aimed 1,500-4,000 ft over the foe; with the foe abeam / behind the pull goes
  into a turn toward it (real: roll 121 -> 41, pitch -58 -> -23 in 3.7 s at Nz 7).
- Design probe (design cells only, reported, not criteria; scratchpad rxrun.py / rx/*.acmi, a8_lowturn_1800):
  base rc3_b2b9 L deck 85.7 s / L deck 138.9 s / X (s1917832445 red); rx_ext30 (extend + 3,000 ft) L deck 70.8 /
  55.2 / 89.3 s - extend rolls through inverted while pulling (roll 107 -> -160, pitch -16 -> -69) -> dropped;
  rx_up W timeout 100 / 29.4, L shot 84.3 s, W foe deck 87.8 s; rx_upu X, L shot 187.3 s, W kill 126.9 s. rx_up
  trace (2839403294): roll 36 -> 4 and pitch -57 -> +24 in 4 s = a clean pull-up; the later L is press_always looping
  to pitch +84 at 200 kt after the recovery (RC2-type slow nose-high chase, not addressed here).
- Candidates (lab/r2_tools/mk_rx.py on rc3_b2b9; validator PASS; only top-level child [5] neutral_mode differs):
  rx_up   deck_guard and deck_stab: new first child [nose_far 90 -> pure, g_burst 0.8, aim_alt_ft 30,000,
          recover_up] (aim point near the zenith: elevation ~84 deg at 3 kft whatever the foe azimuth = the lift vector
          stays near vertical; 30,000 = the DSL maximum = a direction, not a tuned altitude)
  rx_upu  the same child after the _lo branch (deck >= 6 s away keeps its gentle +1,500 ft recovery; only the urgent
          branch changes)
  Other scenarios: neutral_mode latches only in neutral starts -> identical by construction (checked in the gate);
  the battery neutral starts may latch it -> lab battery clause.
- DEV (paired vs rc3_b2b9, --fast): neutral_duel x lab/_chk/rx_dev_opps.txt (rc2_dev_opps 42 + rc_nopps 13 low /
  deck archetypes = 55) x lab/_chk/rx_dev_seeds.txt (6 fresh, salt 11229), sides alternate (n 330 per tree).
  QUALIFY: dpts >= +0.01 AND dHP >= 0 AND deckL <= base AND flips - <= flips + + 1.
  LEAD = highest dpts; tie -> dHP -> rx_upu (smaller change). No qualifier -> stop, rc3_b2b9 stays.
- GATE (LEAD vs rc3_b2b9, both played, --fast, fresh seeds salt 11230):
  (a) neutral_duel x rc2_gate_opps (166, disjoint from dev) x lab/_chk/rx_gate_seeds.txt (4, alternate, n 664) +
      held-out deck family lab/archetypes/deck_test.txt (24, never used in dev) x lab/_chk/rx_gated_seeds.txt (8,
      alternate, n 192); pooled n 856: dpts >= 0 AND opp-CI lower > -0.03 AND dHP >= 0 AND deckL <= base AND
      flips - <= flips + + 2.
  (b) identity: LEAD rows = rc3_b2b9 rows on perch defence / attack (b2b9i_pdef / _patt), butterfly (b2b9i_bf) and
      back_to_back (b2b9_id_opps x b2b9_gate_seeds vs b2b9g_b2b); every row identical.
  (c) lab battery (lab/r2_tools/battery.py): points >= rc3_b2b9's 117 / 120.
  PASS iff (a)-(c). Adoption = user's call (+ a real neutral scrim vs a low turner first).
- Compute (Balanced): dev 990 games ~2.3 h; gate ~4 h.

## 11-22 21:25 RX DEV VERDICT - no qualifier, no gate, rc3_b2b9 unchanged
- chain285 done 21:23 (990 games, exit 0), scored with lab/results/p1a_study/rxscore.py (registered rule):
  rx_up   n 330: 308-1-12-9X -> 306-1-22-1X, dpts -0.018 opp-CI [-0.109,+0.091], dHP -3.3, flips +9/-11,
          deckL 0 -> 2 -> no (dpts, dHP, deckL, flips all fail)
  rx_upu  n 330: 308-1-12-9X unchanged, dpts +0.000 [-0.027,+0.027], dHP -0.4, flips +2/-2, deckL 0 -> 0 -> no
          (dpts < +0.01; the urgent branch with the foe off the nose almost never fires: 295 / 330 rows identical)
- Base rc3_b2b9 had 0 deck losses in 330 dev games (55 opps incl. 13 low / deck archetypes): the off-nose deck crash
  is rare in the lab pool; the lt1800 design cells were the exception, not the rule.
- Post-hoc (info only, NOT a criterion; scratchpad rxbreak.py): rx_up trades by family - a6_deckhug -12 pts / 12 g
  (dHP -56.6 / g: straight pull-up = the zoom the deck-hugger leads and shoots from below), a4_press_a_deck -3,
  a9_lvl -3, adv12 -3; but a9_lvlpure_2300 +12 / 6 g (dHP +44.3) and a9_lvllag +3: 8 base no-contact X vs level
  low turners -> 6 W / 2 L = the vertical breaks the level-turner stalemate (open gap since 11-20). Net 0.
  A follow-up would need a condition that separates a level turner from a deck-hugger (both sit at 2,300 ft) and
  a fresh registration + seeds; not built (user's call).

## 11-22 22:30 RX2 LEVEL-TURNER vs DECK-HUGGER (user "Yes, build it") - rules registered before any dev / gate game
- Goal: keep the rx_up vertical break of the level-low-turner stalemate (RX dev a9_lvlpure +12 / 6 g, 8 X -> 6 W 2 L)
  without its losses (a6_deckhug -12 / 12 g, zenith pulls right after merges with the foe pulling up over us).
- Design data (in-sample = rx_dev seeds, NOT criteria; scratchpad rxcells.py = ACMI traces of the 22 rx_up flip
  cells): at the pull start our / foe speed, energy difference, foe pitch and foe ATA overlap between deck-huggers and
  level turners; most losing pulls start with the foe above us or pulling up over us after a merge. rx_upb (foe not
  above) pulled only 0.3-1.5 s: the deck_guard inner selector is re-ticked every tick and the gate flickers as the
  foe crosses our altitude -> entry latch. Points on the 22 flip cells (base 33, rx_up 27): rx_upb 36, rx_upbe
  (+ energy lead) 33, rx_upm (not merged 1,500) 30, rx_upbL 45 (deck-hug cells 4 / 4 W kept, level-turner gains 5 of
  8 kept, 1 W -> L on HP a8_lowturn_1800 4259833942). Four variants probed on the same cells = selection bias -> the
  decision rests only on the fresh seeds and held-out opponents below.
- Candidate rx_upbL (lab/r2_tools/mk_rx.py, validator PASS, only top-level child [5] neutral_mode differs from
  rc3_b2b9): deck_guard and deck_stab get a new first child = commit {<parent>_up, 3.0 s (= the deck_guard
  duration), cooldown 0, child [nose_far 90, NOT foe_above min_ft 0 (foe level with or below us), pure g_burst 0.8
  aim_alt_ft 30,000 recover_up]} -> the gate is an entry test, the pull then holds 3 s. Relative gates only.
- DEV (paired vs rc3_b2b9, --fast, both trees played): neutral_duel x lab/_chk/rx_dev_opps.txt (55) x
  lab/_chk/rx2_dev_seeds.txt (6 fresh, salt 11231), sides alternate, n 330 per tree.
  QUALIFY (= RX rule): dpts >= +0.01 AND dHP >= 0 AND deckL <= base AND flips - <= flips + + 1.
  No qualifier -> stop, rc3_b2b9 stays.
- GATE (rx_upbL vs rc3_b2b9, both played, --fast):
  (a) = registered RX gate (a), its seeds still unused: neutral_duel x rc2_gate_opps (166) x
      lab/_chk/rx_gate_seeds.txt (4, alternate, n 664) + lab/archetypes/deck_test.txt (24) x
      lab/_chk/rx_gated_seeds.txt (8, alternate, n 192); pooled n 856: dpts >= 0 AND opp-CI lower > -0.03 AND
      dHP >= 0 AND deckL <= base AND flips - <= flips + + 2.
  (b) identity: rx_upbL rows = rc3_b2b9 rows on b2b9i_pdef / b2b9i_patt / b2b9i_bf and back_to_back
      b2b9_id_opps x b2b9_gate_seeds (vs the rc3_b2b9 rows of b2b9g_b2b); every row identical.
  (c) lab battery (lab/r2_tools/battery.py) >= 117 / 120 (= rc3_b2b9).
  (d) held-out low-fight family lab/archetypes/a13.txt (6 new generic archetypes, lab/r2_tools/mk_a13.py: level
      turners at 1,500 / 2,000 / 2,000 / 2,700 ft pure / lag / lead / pure, deck-huggers at 1,900 / 2,700 ft; never
      used in design or dev) x lab/_chk/rx_gated_seeds.txt (8, alternate, n 48): level-turner subset (n 32)
      dpts > 0 AND deck-hug subset (n 16) dpts >= -0.19 (at most one W lost net) AND deckL <= base.
  PASS iff (a)-(d). Adoption = user call (+ a real neutral scrim vs a low turner first).
- Compute (Balanced): dev 660 games ~1.4 h; gate ~3.5 h.
- 22:40 info (NOT a criterion; real replays own study only, scratchpad realrx.py): the rx_upbL gate (off-nose ATA > 90
  AND foe at or below us at the deck-recovery start) is TRUE in all 3 real LOVEATTACK neutral losses of 11-22 and
  only once in the win: s1917832445 (L, our hard deck 47.9 s) at 43.6-47.9 (foe 261-337 ft below, ATA 116-119 = the
  crash recovery itself); s3983940447 (L 198.6 s) at 113.7, 150.5-153.6, 170.0-176.0, 190.0-196.0 (we are shot
  180.0 / 192.7-198.6); s3683890511 (L 282.3 s) at 224.3-230.3, 239.1-245.1, 260.8-266.8 (shot 250.3-282.3);
  s3824149955 (W) once at 56.6 s (0.3 s). So the candidate acts exactly in the real low-turner fights we lose; the
  outcome there is not predictable from the lab.
- 22:40 user: GH_StR sent 4 new scrim invites (butterfly 14:35, back_to_back 16:18, perch_offense 20:55,
  neutral_duel 22:11; all file not submitted). Handed my_agents/_sweep/finals/rc3/rc3_b2b9.yaml again (agent_name
  rc3_b2b9, sha256 406fbb58...); user uploads. Scrim seeds are fixed per scenario and our file is the one GH_StR met
  at 13:23 (neutral 12-0, b2b 4-0, perch 4-0, butterfly 1-3) -> any changed result = GH_StR changed their agent.

## 11-22 23:05 GH_StR REMATCH (4 scrims played 22:43-22:44 with rc3_b2b9, same fixed seeds as 13:23; own study only)
- Rows: lab/results/real/scrim_all.jsonl (+16, 20261122_2243*/2244*), compare scratchpad ghcmp.py.
- back_to_back 4-0, butterfly 1-3, perch 4-0: all 12 games IDENTICAL to 13:23 (time, HP, P1 angles) -> GH_StR tree
  unchanged outside neutral.
- neutral 3-1 (was 4-0), all 4 games CHANGED -> GH_StR changed only their neutral: first damage now 42-72 s (was
  191-266 s), kills 87-93 s. s3824149955 W 86.8 s kill (was timeout W), s3983940447 W 88.5 s (was 216.3 s),
  s3683890511 W timeout HP 100 / 97.2 (was kill 263.1 s), s1917832445 red L 92.8 s (was timeout W 100 / 78.7).
- The L: head-on gun exchange 71.6-74.8 s (we deal 93.1 -> foe 6.9 HP, take 57.7 -> 42.3); press_always then loops
  us over the top (84 s: 5,949 ft, 211 kt, pitch -32 -> -86) while the foe climbs at us (+63..+73); one_circle_slow
  dive, recover_hard_deck at 89.0 s (4,006 ft, pitch -55, foe 100-1,000 ft above, our ATA 56 -> 32, theirs 25 -> 7)
  -> shot 91.7-92.8 s (shooter ATA 6.9). = RC2 slow nose-high re-merge mechanism (11-21), NOT the low-turner case;
  rx_upbL would not act (our ATA < 90 at the recovery start).
- 23:07 user "Yes, after RX2": study the new GH_StR neutral loss (RC2 over-the-top, s1917832445 red) once RX2 (dev, and gate if it runs) is finished.

## 11-22 23:20 USER STANDING ORDER (verbatim intent): address known weak spots and continuously uncover hidden weaknesses
  (loss analysis, adversarial opponents, varied scenarios, stress tests beyond the current pool); turn findings into
  targeted fixes, preserve proven strengths, validate on held-out opponents and seeds without overfitting or
  regressions; priority wins > HP advantage > faster kills; report measurable gains and remaining vulnerabilities.
  Adoption / uploads / commits stay the user's call. Order of work: RX2 (dev, gate if it qualifies) -> GH_StR
  neutral-loss study (RC2 over-the-top) -> adversarial + stress scan of rc3_b2b9 (new generated families, fresh seeds,
  all 4 scenarios) -> targeted fixes, registered dev / gate on held-out sets.

## 11-22 23:30 SCAN1 - adversarial + stress scan of rc3_b2b9 (DISCOVERY, not a gate; registered before any scan game)
- Purpose (standing order 23:20): find what costs rc3_b2b9 wins beyond the current pools. No tree change here.
- Fresh opponents (generator seeds 26112201-09, never used; generic hand-written families, nothing fitted to
  replays or to a team, rulebook 11). Every opponent flies ALL 4 league scenarios (one tree per team, as in the league):
    rf     mk_realfam --seed 26112201 --n 24   real-field base styles          lab/archetypes/scan1_rf
    bfadv  mk_bfadv   --seed 26112202 --n 16   butterfly exploiters            lab/archetypes/scan1_bfadv
    abt    mk_bfgap --fam abt    --seed 26112203 --n 8   AB turn-around         lab/archetypes/scan1_abt
    roll   mk_bfgap --fam roll   --seed 26112204 --n 8   early roller           lab/archetypes/scan1_roll
    vreact mk_bfgap --fam vreact --seed 26112205 --n 8   vertical reactor       lab/archetypes/scan1_vreact
    b2b    mk_b2bfam  --seed 26112206 --n 16   back_to_back openings           lab/archetypes/scan1_b2b
    tt     mk_ttfam   --seed 26112207 --n 12   turning trackers                lab/archetypes/scan1_tt
    rl     mk_rlfam   --seed 26112208 --n 12   RL-grade style                  lab/archetypes/scan1_rl
    mut    mk_bfmut --src rc3_b2b9 --seed 26112209 --n 16   leader neighbourhood (near-mirrors)  lab/archetypes/scan1_mut
  list lab/archetypes/scan1.txt (120).
- Games (fresh seeds, newseeds.py salt 11232, --fast, rc3_b2b9 only): neutral_duel x 2 seeds (sides alternate),
  butterfly x 2 (alternate), back_to_back x 4 (one seed per energy cell, alternate), perch_offense x 1 seed x both roles -> 10 games / opponent,
  ~1,200 games (~2.6 h). Seeds lab/_chk/scan1_{neu,bf,b2b,pp}_seeds.txt.
  (amended 23:28, before any scan game: b2b seeds 255579452 / 1898318137 / 932316338 / 1643147747 = energy cells 0-3; cells 1-3 from newseeds salt 11233.)
- Read: points lost per 16-game pairing equivalent (4 neu / 2 patt / 2 pdef / 4 bf / 4 b2b), by family x scenario;
  the 16 hardest opponents (pick_hard.py); ACMI traces of the worst losses grouped by mechanism (node at damage,
  geometry, time).
- Follow-up rule: a mechanism becomes a fix candidate only if it costs >= 0.25 pts per pairing on the scan or also
  appears in real losses, and is not a closed lever (FINALS_PLAN: butterfly turn-in aim, doctrine slant, head-on aim
  offsets / stable modes, late stalemate breakers, Lufbery node, RC3 pdef trigger, global slant). Each fix gets its own
  registered dev (scan1 members + fresh seeds) and a gate on a VALIDATION pool drawn from the same generators with new
  seeds (26112211-19) + the broad gate pool + identity outside the changed branch + lab battery.

## 11-22 23:45 RX2 DEV VERDICT: FAIL (rule 22:30) -> no gate, rc3_b2b9 stays
- chain286 22:30-23:44, 660 rows, 0 errors. rx_upbL vs rc3_b2b9, n 330: 311-0-11-8X -> 315-0-14-1X, dpts +0.036
  (>= +0.01 ok), opp-CI [-0.036, +0.118], dHP -5.0 (>= 0 FAIL), deckL 6 -> 4 (ok), flips +8/-4 (ok).
- Post-hoc info (not a criterion): the HP loss sits in W->W games (307, sum -1,911 HP; 41 of them vs mx opponents,
  sum -1,708): the latched zenith recovery also fires in won mx fights, ~-42 HP per changed game. W->L -533
  (a9_follow_2300, a9_lvl_3000, a9_lvlpure_2300 x2), X->L -248, X->W +400, L->W +651.
- Neutral off-nose recovery line (RX, RX2) closed for this cycle; real low-turner neutral losses stay open.
- 23:45 SCAN1 launched (chain288, PID 17188, ~1,200 games). GH_StR RC2 study started (real replays, CPU light).

## 11-23 00:00 GH_StR RC2 STUDY (user "Yes, after RX2"; real replays, own study only, read-only)
- Loss s1917832445 red (realtrace): head-on gun pass 71.7-74.9 s climbing at +39..+66 pitch, 250 kt (we deal 93.1 ->
  foe 6.9 HP, take 57.7 -> 42.3); press_always then loops us over the top (240 -> 190 kt at 6,014 ft) while the foe
  dives to 1,756 ft at 325 kt and comes back up; at 86 s we hold +2,500 ft specific energy but our nose is 87 off vs
  their 49; one_circle_slow points us straight down (-87); deck_guard fires at 4,131 ft on the sink rate (lookahead,
  not altitude) and recover_hard_deck aims 4,000 ft ABOVE a co-altitude foe whose nose is on us (our ATA 59 -> 24,
  theirs 27 -> 7) -> shot 92.0-92.8 s. One hit would have killed the foe.
- Frequency (scratchpad recscan.py over 180 recent real games = all scrims + battery 20/21 copies, scratchpad rs/):
  this "contest" geometry (foe nose on, foe level or above, our ATA < 90 at the recovery start) occurs in 1 of 44 real
  neutral games (this one). No dedicated fix (one episode = overfitting risk, value ~1 real game).
- Bigger finding: in real neutral games 773 of 1,763 HP taken (44 %) is taken in or within 4 s after a deck recovery
  (butterfly 5 %, b2b 15 %, perch attack 11 %, pdef 30 %). 12 of the 17 neutral HP-taking episodes are the low
  defensive porpoise vs level turners (JUJU 11-20, LOVEATTACK 11-22): our ATA 88-116, foe 70-650 ft below at
  1.7-3.3 kft with its nose on (ATA 24-64); press_always nose-low slice -> deck_guard pull-up (+1,500 above the foe)
  -> ATA 74 -> 107 -> repeat every ~14 s while the foe holds a level 280-298 kt turn. = the known open weak spot
  (Lufbery c60 gate FAIL 11-20, RX / RX2 dev FAIL 11-22): lab low fights flip both ways, no lab lever has passed.
- Outcome: no fix candidate from this study. Open vulnerability: real low level-turner neutral fights.

## 11-23 00:10 USER STANDING ORDER 2 (verbatim intent): use all available evidence to address known weaknesses, uncover
  hidden vulnerabilities, and strengthen proven capabilities; continuously analyze, improve, test against diverse,
  increasingly challenging opponents; preserve the best checkpoint; avoid overfitting; verify gains without regressions;
  priority reliable wins > HP advantage > faster eliminations; report measured improvements and remaining limitations.
- Best checkpoint = rc3_b2b9 (my_agents/_sweep/finals/rc3/rc3_b2b9.yaml sha256 406fbb58...; my_agents/SUBMIT_finals.yaml
  = same tree, header comment only). Never overwritten; candidates get new files; adoption / upload / commit = user's call.
- Plan: SCAN1 read -> mechanism traces (scan on) -> evolve harder opponents from the SCAN1 hardest (mk_bfmut / pick_hard
  loop) -> targeted fixes with registered dev + gate on held-out validation pools (generators reseeded 26112211-19),
  identity outside the changed branch, lab battery.

## 11-23 00:38 BFLD - butterfly pass 2 without level_descend (standing order 2; rules registered before any bf_nold game)
- Finding (SCAN1 butterfly, rc3_b2b9 203-2-35 on 240 games = 1.82 pts lost per pairing, the biggest scan cell so far;
  24 of 37 non-W end at 20-40 s): pass 1 even, then bfly_mode level_descend (pure, aim 2,000 ft UNDER a foe > 800 ft
  below at 5-9 kft) dives us at -50..-80 deg into pass 2; ho_pure pulls the nose back up through the window while the
  climbing foe is already on (trace rf_09 s2712237866 blue: P2 ATA 6 -> 11 vs 6 -> 4, dead 26.9 s). Same node =
  R4 cycle 7 b2b lever (c7_r4nl +0.22 pts / game, flips +21/-2; absent from b2b_c0..c3 since). R3 butterfly screen
  (old base, 10-19): r3_nold +0.022, flips +22/-19 = weak then. Not a closed lever (FINALS_PLAN list).
- Candidate: bf_nold = rc3_b2b9 with bfly_mode's level_descend branch deleted (lab/r2_tools/mk_bfld.py ->
  my_agents/_sweep/finals/bfld/bf_nold.yaml, validator PASS; only top-level child [4] differs, 19 -> 18 children,
  doctrine identical). One candidate, no parameter search.
- DEV (--fast, both trees, butterfly, sides alternate): lab/archetypes/scan1.txt (120) x lab/_chk/bfld_dev_seeds.txt
  (2 fresh) -> n 240 paired. QUALIFY iff dpts >= +0.02 AND dHP >= 0 AND deckL <= base + 1 AND flips- <= flips+.
  Else stop: rc3_b2b9 stays, report.
- GATE (only on QUALIFY; both trees, --fast, butterfly, sides alternate; seeds drawn now):
  (a) VALIDATION lab/archetypes/val1.txt (120 never-played opponents: SCAN1's 9 families regenerated with seeds
      26112211-19) x lab/_chk/bfld_gate_seeds.txt (4) -> n 480;
  (b) broad lab/_chk/rc2_gate_opps.txt (166) x lab/_chk/bfld_broad_seeds.txt (2) -> n 332;
  PASS (a)+(b) pooled n 812: dpts > 0 AND opp-CI lower > -0.03 AND dHP >= 0 AND deckL <= base AND
  flips- <= flips+ + 2; AND (a) alone dpts >= 0.
  (c) identity: bf_nold rows identical to rc3_b2b9 (tag, condition, HP, time) on neutral b2b9i_neu (24), perch
      b2b9i_pdef / b2b9i_patt (24 each), back_to_back b2b9_id_opps x b2b9_gate_seeds (96, vs b2b9g_b2b).
  (d) lab battery (lab/r2_tools/battery.py) >= 117 points.
  Verdict PASS iff (a)(b) AND (c) AND (d). Adoption / upload = user's call. League value = dpts x 4 butterfly
  games per pairing; also the finals butterfly bout. Reported, not vetoes: by family, by side, win time, P2 metrics.

## 11-23 00:55 EVO1 - harder opponents from the SCAN1 hardest (standing order 2 "increasingly challenging"; DISCOVERY,
   rules registered before any EVO1 game)
- Parents: the 16 hardest NON-mut SCAN1 opponents for rc3_b2b9 (pick_hard rule over all their SCAN1 games: mean
  points, then mean HP diff) -> lab/_chk/evo1_parents.txt. mut is excluded (near-mirrors of our own tree; their
  difficulty is symmetry, not a style the field flies).
- Children: lab/r2_tools/mutate.py --parents lab/_chk/evo1_parents.txt --seed 26112301 --per 4 --genes 3
  --out lab/archetypes/evo1 -> 64 doctrine mutants inside the open doctrine bands (generic, nothing fitted).
- Games (rc3_b2b9 only, --fast, fresh seeds newseeds salt 11235): neutral x 2 (sides alternate), butterfly x 2
  (alternate), back_to_back x 4 (one per energy cell), perch_offense x 1 seed x both roles -> 10 games / child, 640.
- Select: HARD1 = the 16 hardest of parents + children (pick_hard rule, parents scored on their SCAN1 games) ->
  lab/_chk/hard1.txt. Use: stress report for every later candidate (registered per candidate before its games);
  reported for BFLD, not a BFLD veto (BFLD clauses were fixed at 00:38).

## 11-23 01:13 PDLD - perch defence pass 2 without level_descend (standing order 2; rules registered before any pd_nold game)
- Finding (SCAN1 perch defence, one seed 2438687928, rc3_b2b9 98-0-22 = 1.10 pts lost per pairing, 21 of 22 losses
  vs non-mut, 15 of them at 72-75 s): ext_escape 0-40 s, reverse_in, even head-on pass 1 (~56 s), press_always pulls
  vertical (+65..+75 pitch, 394 -> 213 kt), pdef_mode level_descend (aim 2,000 ft under the foe) dives us into pass 2
  as the 20 deg tier opens (60 s) -> lost by a few HP (trace rf_06 red: foe ends 2.2 HP). Known weak spot "pdef late
  fight" (11-21: 23 / 29 L shot at 73-98 s). Not a closed lever (RC2 oc0 changed one_circle_slow aim; RC3 the deck
  trigger; level_descend in pdef never tested). Single scan seed -> the dev uses fresh seeds only.
- Candidate: pd_nold = rc3_b2b9 with pdef_mode's level_descend branch deleted (lab/r2_tools/mk_bfld.py pd_nold ->
  my_agents/_sweep/finals/bfld/pd_nold.yaml, validator PASS; only top-level child [6] differs, 16 -> 15 children).
  Independent of bf_nold (bfly_mode and pdef_mode never run in the same game): if both pass, the combined tree is
  identical to each single candidate in its scenario (to be shown by identity rows before any adoption call).
- DEV (--fast, both trees, perch_offense --side red): lab/archetypes/scan1.txt (120) x lab/_chk/pdld_dev_seeds.txt
  (2 fresh) -> n 240 paired. QUALIFY iff dpts >= +0.02 AND dHP >= 0 AND deckL <= base + 1 AND flips- <= flips+.
- GATE (only on QUALIFY; both trees, --fast, perch_offense --side red; seeds drawn now):
  (a) VALIDATION lab/archetypes/val1.txt (120) x lab/_chk/pdld_gate_seeds.txt (3) -> n 360;
  (b) broad lab/_chk/rc2_gate_opps.txt (166) x lab/_chk/pdld_broad_seeds.txt (2) -> n 332;
  PASS (a)+(b) pooled n 692: dpts > 0 AND opp-CI lower > -0.03 AND dHP >= 0 AND deckL <= base AND
  flips- <= flips+ + 2; AND (a) alone dpts >= 0.
  (c) identity: pd_nold rows identical to rc3_b2b9 on neutral b2b9i_neu (24), perch attack b2b9i_patt (24),
      butterfly b2b9i_bf (48), back_to_back b2b9_id_opps x b2b9_gate_seeds (96 vs b2b9g_b2b).
  (d) lab battery >= 117 (its perch_defense cells use pdef_mode).
  Verdict PASS iff (a)(b) AND (c) AND (d). Reported, not vetoes: HARD1 stress (once EVO1 selects it), by family,
  deck margin (min altitude), kill time. League value = dpts x 2 perch-defence games per pairing.

## 11-23 01:14 SCAN1 RESULT (chain288 23:45-01:08, 1,200 rows, 0 errors; reader lab/results/p1a_study/scan1read.py,
   full output lab/results/scan1_read.txt; hardest 16 lab/_chk/scan1_hard16.txt)
- rc3_b2b9 per scenario (pts lost per 16-game pairing): neutral 221-0-4-15X 0.950 | perch attack 102-0-18 0.900 |
  perch defence 98-0-22 1.100 | butterfly 203-2-35 1.817 | b2b (one seed per cell) 444-2-34 0.883 | total 5.65 / 48.
- The mut family (16 near-mirrors of rc3_b2b9) takes 21.6 per pairing: all neutral non-W (15 no_contact = 300 s with
  0 damage both ways = 0 pts each: mirror low circle at 1,700-2,300 ft, trace mut_12), 16 of 18 perch-attack losses
  (our own pdef_mode beats our attack), coin-flip b2b / butterfly. = neighbourhood symmetry, not a field style;
  reported, not targeted.
- Without mut (104 generic opponents): 3.19 per pairing = butterfly 1.33 + perch defence 1.21 + b2b 0.48 + perch
  attack 0.17 + neutral 0.00.
- Butterfly (pass scans, lab/results/scan1_bfscan.jsonl, scratchpad bfpass.py): 37 non-W won pass 1 in 24 (net +10.4
  HP), lost pass 2 (net -16.7; window-entry ATA ours 11.9 vs foe 8.2; W games 6.6 vs 23.6). ~15 / 37 with us >= 800 ft
  ABOVE the foe at pass 2 (level_descend dive) -> BFLD; the others = foe above, we climb slow into its dive (trace
  vreact_04 blue: 375 -> 231 kt in level turns, ATA 5 -> 11 vs 13 -> 2) = head-on tracking lag (closed 11-18 lever).
- Perch defence: 15 of 22 losses at 72-75 s, after an even pass 1 at ~56 s, press_always vertical, level_descend
  dive into pass 2 (trace rf_06) -> PDLD. Single scan seed: the geometry may be seed-specific (dev uses fresh seeds).

## 11-23 01:40 BFLD DEV VERDICT: FAIL (chain289 00:40-01:39, 480 rows, rule registered 00:38)
- bf_nold vs rc3_b2b9, butterfly, scan1 x 2 fresh seeds, n 240: base 211-0-29 -> 206-0-34, dpts -0.062 opp-CI
  [-0.138, +0.013], dHP +0.0, flips +3/-8, deckL 0 -> 0. Fails dpts >= +0.02 and flips- <= flips+. rc3_b2b9 stays;
  gate chain290 NOT run.
- Split: seed 3842802720 (blue) dpts +0.050, 103 -> 105 W; seed 2979293949 (red) dpts -0.175, 108 -> 101 W, all 8
  down-flips there. The pass-2 level_descend dive wins in some geometries and loses in others; removing it costs more
  than it saves. A geometry-conditional dive would be fitted to 2-3 seeds (overfit risk) -> butterfly dive lever
  CLOSED. Remaining butterfly limitation: pass-2 window entry (ATA) vs opponents above / below, no tested fix.

## 11-23 02:25 EVO1 RESULT + HARD1 STRESS BASE (chain291 01:11-02:21, 640 rows, 0 errors; reader hard1.py)
- Children (64, EVO1 fresh seeds) 530-2-108-0X = 2.488 pts/g vs parents (16, their SCAN1 games) 125-0-35 = 2.344;
  21 / 64 children harder than their own parent = regression to the mean (parents were picked on those games).
  Children by scenario: neutral 126-0-2, perch attack 64-0-0, perch defence 37-0-27, butterfly 83-1-44, b2b 220-1-35.
- HARD1 (lab/_chk/hard1.txt) = 15 children + vreact_06. 13 of the 15 children carry a lowered doctrine slant_ft_hi
  (4,000-5,400; parents default 6,000) = strong pass-1 aimers in our own band (4,000 / 4,500). Non-W: butterfly and
  b2b at 26-37 s (pass-1 kills), perch defence at 74-86 s. Selection games: 17.6 of 48 pts lost per pairing
  (bf 9.0, b2b 4.4, pdef 3.4, neu 0.8, patt 0.0) - biased (top 16 of 80 on 10 games each).
- Pass 1 vs strong aimers = the known closed lever (doctrine slant is global: SL killed in b2b 11-22 19:15; P1A
  turn-in aim exhausted 11-22 16:30). HARD1 adds no new candidate; it is a stress set.
- HARD1 STRESS BASE (discovery, not a gate; registered before any game): rc3_b2b9 vs hard1.txt on fresh seeds,
  newseeds salt 11236, rule: b2b = first seed of each energy cell in draw order, then neutral 2, butterfly 2, perch 1
  in draw order -> lab/_chk/hard1_{b2b,neu,bf,pp}_seeds.txt; 10 games / opponent = 160 (chain294, --fast) ->
  lab/results/hard1s_*.jsonl. Read (hard1read.py): unbiased HARD1 difficulty by scenario vs the selection numbers.
  These seeds + rows are the stress base for every later candidate (candidate rows only, paired by cell; reported,
  never a veto unless the candidate rules say so).

## 11-23 02:48 HARD1 STRESS BASE RESULT + BFHS - butterfly stable head-on only when aligned (standing order 2;
   rules registered before any bf_hs game except 2 mechanism probes on one HARD1 cell, named below)
- HARD1 stress base (chain294 02:26-02:41, 160 rows, 0 errors): rc3_b2b9 loses 12.69 of 48 pts per pairing (selection
  games 17.6, SCAN1 generic pool 3.19) = HARD1 IS hard on fresh seeds. neutral 32-0-0, perch attack 16-0-0, perch
  defence 10-0-6 (79-97 s), butterfly 14-0-18 (seed 1068954382 blue 6-10, 2161276186 red 8-8; 15 of 18 non-W at
  26-34 s = pass 2, butterfly pass 1 is at ~12 s), b2b 44-1-19 (P1 kills at 28-39 s).
- Mechanism (scratchpad cell.py trace, rc3_b2b9 vs mx_12 butterfly 1068954382 blue, L 32.3 s): P1 at 13-14 s even
  (40.6 / 31.2 HP); zoom to 18,100 ft at 218 kt; level_descend over the top (pitch -87); from 29 s ho_pure (mode
  stable, HCA >= 150, 3-6.5 kft) holds ATA at 25 -> 18 -> 17 -> 16 deg while the climbing foe goes 10 -> 5 -> 1 deg;
  dead in the window. Stable mode has no doctrine pull and cannot null a large error (R4 cycle 52, why b2b only flies
  stable inside ho_skip_latch at ATA <= 3.5). bfly_mode flies its 2 stable head-on nodes at ANY ATA.
- Mechanism probes (diagnostic only, this one cell, not a criterion): bf_hs10 P2 ATA 14 -> 4 in 1 s (ho_pure_pull),
  game still L but the foe left at 0.3 HP (base 31.2); bf_hs6 L, foe 10.6 HP, P1 worse here (42.8 / 53.4).
- Candidates (lab/r2_tools/mk_bfhs.py on rc3_b2b9 -> my_agents/_sweep/finals/bfhs/; validator PASS; checked: top child
  [4] only, doctrine unchanged): each bfly_mode stable head-on node (ho_pure, headon_stable_low) gets NOT nose_far X
  (stable only at ATA <= X); a twin right after it, same conditions, flies plain pure (g_burst 1.0, g_full_ata_deg 20,
  aim 0 = the b2b ho_pure) when ATA > X. bf_hs10 (X 10 = the 10 deg cone) and bf_hs6 (X 6).
- Seeds (fresh, newseeds salt 11237): dev lab/_chk/bfhs_dev_seeds.txt (2), gate bfhs_gate_seeds.txt (4), broad
  bfhs_broad_seeds.txt (2).
- DEV (chain295, --fast, rc3_b2b9 + both, butterfly, sides alternate): lab/archetypes/scan1.txt (120) x bfhs_dev
  (2) -> n 240 paired per candidate. QUALIFY iff dpts >= +0.02 AND dHP >= 0 AND deckL <= base + 1 AND
  flips- <= flips+. LEAD = qualifier with the highest dpts; tie -> dHP -> bf_hs10. No qualifier -> stop.
  Reported, not a criterion: HARD1 stress (candidates x hard1.txt x hard1_bf_seeds, n 32, vs hard1s_bf rows).
- GATE (chain296 -Lead LEAD, only on QUALIFY; LEAD + rc3_b2b9, --fast, butterfly, sides alternate):
  (a) VALIDATION lab/archetypes/val1.txt (120) x bfhs_gate (4) -> n 480; (b) broad lab/_chk/rc2_gate_opps.txt (166) x
  bfhs_broad (2) -> n 332. PASS (a)+(b) pooled n 812: dpts > 0 AND opp-CI lower > -0.03 AND dHP >= 0 AND
  deckL <= base AND flips- <= flips+ + 2; AND (a) alone dpts >= 0.
  (c) identity: LEAD rows identical to rc3_b2b9 on perch defence b2b9i_pdef (24), perch attack b2b9i_patt (24),
  neutral b2b9i_neu (24), back_to_back b2b9_id_opps x b2b9_gate_seeds (96 vs b2b9g_b2b).
  (d) lab battery >= 117. Verdict PASS iff (a)(b) AND (c) AND (d) (scorer bfhsgate.py LEAD). Reported, not vetoes:
  HARD1 stress, by family, by side, kill time. League value = dpts x 4 butterfly games per pairing (+ finals bout).
  Adoption = user's call. If PDLD also passes: combined tree needs its own identity rows first.

## 11-23 02:50 PDLD DEV VERDICT: FAIL (chain292 01:39-02:48, 480 rows, rule registered 01:13)
- pd_nold vs rc3_b2b9, perch defence, scan1 x 2 fresh seeds, n 240: base 199-3-38 -> 198-2-40, dpts -0.017 opp-CI
  [-0.104, +0.058], dHP +0.6, flips +5/-6, deckL 2 -> 2. Fails dpts >= +0.02 and flips- <= flips+. rc3_b2b9 stays;
  gate chain293 NOT run. Down-flips are pass-2 deaths at 78-109 s (5 of 6 on seed 986683939): without the dive the
  pass-2 entry changes but is not better on average. Perch-defence dive lever CLOSED (with BFLD: the level_descend
  dive is not the fault in either mode). BFHS (stable head-on at large ATA) is the open pass-2 hypothesis.

## 11-23 03:35 BFHS DEV VERDICT: FAIL, both (chain295 02:48-03:33, 720 + 64 rows; rule registered 02:48)
- scan1 x 2 fresh seeds, n 240 each, base rc3_b2b9 215-0-25:
  bf_hs10 206-0-34 dpts -0.113 opp-CI [-0.263, +0.025] dHP -1.2 flips +16/-25 deckL 0 -> 1
  bf_hs6  193-2-45 dpts -0.267 opp-CI [-0.450, -0.100] dHP -10.2 flips +13/-35 deckL 0 -> 1
  No qualifier, LEAD none -> gate chain296 NOT run; rc3_b2b9 stays. Down-flips span every family (adv, rf, mut, bb,
  abt, rlf, roll, vreact), many at 24-37 s (pass 2): vs the generic pool the stable head-on at large ATA is a
  STRENGTH (a full pull in the slant band overshoots more than stable lags).
- HARD1 stress (reported, n 32 vs hard1s_bf): bf_hs10 14-18 -> 16-16 dpts +0.188 [-0.56, +0.94] dHP +10.4 flips
  +8/-6; bf_hs6 -> 6-2-24 dpts -0.688. Hint only (n 32): the pull may help vs strong pass-2 aimers and hurts vs the
  generic pool = a pool-composition trade, not a free gain. Follow-up (discovery, below): bf_hs10 vs the 64 EVO1
  children on their existing butterfly cells (evo1_bf base rows), candidate rows only.

## 11-23 03:35 SA1 - is the pass-2 pull a strong-aimer trade? (DISCOVERY after the BFHS FAIL; read rule registered
   before any game; bf_hs10 stays rejected whatever this shows)
- Run (chain297, --fast, candidate rows only): bf_hs10 x lab/archetypes/evo1.txt (64 children) x
  lab/_chk/evo1_bf_seeds.txt (2), butterfly, sides alternate (= the cells of the rc3_b2b9 rows evo1_bf) -> n 128
  paired. Split (reported): children with a mutated slant_ft_hi (< 6,000 = our band, strong pass-1/2 aimers) vs the
  rest.
- Read: TRADE CONFIRMED iff all-children dpts >= +0.10 AND opp-CI lower > 0 -> design an adaptive candidate (pull
  only after the foe proved it can aim, e.g. low_health after pass 1) under a NEW registration with fresh seeds and
  a gate that scores the generic pool and a strong-aimer pool separately. Else the head-on pull lever is closed.

## 11-23 03:42 SA1 RESULT: trade NOT confirmed -> head-on pull lever CLOSED (chain297 03:35-03:40, 128 rows)
- bf_hs10 vs rc3_b2b9 on the 128 EVO1-children butterfly cells: 83-1-44 -> 80-1-47, dpts -0.070 opp-CI [-0.359,
  +0.219], dHP -1.2, flips +20/-23. Slant-mutated children (n 60): -0.050; others (n 68): -0.088. The HARD1 +0.188
  (n 32) was selection noise.
- New fact (base rows): rc3_b2b9 wins only 28 / 60 butterfly games vs children with a lowered slant_ft_hi (our band,
  strong head-on aimers) vs 55 / 68 vs the rest. The opponent doctrine slant is the main danger factor vs our tree.
  Levers for it are spent: our doctrine (R4 cycles 19-52: sh47 / sh48 / gm13 / ip8 / band moves; SL 11-22 killed in
  b2b), turn-in aim (P1A), stable-vs-pull head-on (BFHS), pass-2 dive (BFLD / PDLD), post-merge plane (R4 cycles
  26-29). Remaining limitation, reported: strong head-on aimers win ~1 / 2 of butterfly and ~1 / 3 of b2b games.

## 11-23 06:46 OS1 - own-tree search, butterfly + perch defence (user "Yes, start search" 11-23 03:45; DISCOVERY +
   GATE, rules, variants and cells registered before any OS1 game)
- Why: every structural lever for the butterfly / perch-defence losses is spent (BFLD, PDLD, BFHS, SA1, P1A), but
  bfly_mode (R3) and pdef_mode (V18) were tuned before the R4 doctrine (slant 4000 / 4500, ebf 0.8) and never
  re-tuned under it. SCAN1 generic losses lead in bf (1.82 / pairing) and pdef (1.10).
- Variants: lab/r2_tools/os1.py build -> my_agents/_sweep/finals/os1/os1b01..b28 (bfly_mode, top child [4]) and
  os1p01..p16 (pdef_mode, [6]); one parameter (or one coupled head-on exit range) per variant, list + old -> new in
  my_agents/_sweep/finals/os1/MANIFEST.txt. Every variant validated, only its mode child differs from rc3_b2b9,
  doctrine identical; latch, deck guards and stall guard untouched. Nothing fitted to replays.
- Pools (mut family excluded everywhere = near-mirrors): dev generic G = scan1.txt non-mut (104); dev hard H:
  bf = the 30 EVO1 children with a mutated slant_ft_hi (strong head-on aimers: rc3_b2b9 28 / 60 bf W), pd = all 64
  EVO1 children (37 / 64 pdef W; the pdef danger is not slant). Held-out: G = val1.txt non-mut (104, never played);
  H = fresh children of lab/_chk/evo1_parents.txt: bf lab/archetypes/os1vb (mutate.py --seed 26112321 --per 2
  --force slant_ft_hi, 32), pd lab/archetypes/os1vp (--seed 26112322 --per 2, 32).
- Cells (all drawn now, os1.py cells: seeds newseeds rule salt 11238, opponent draws Random(26112300+ / 26112350+)):
  lab/_chk/os1_{bf,pd}_{r1,r2,r3,val,gate}.txt. bf (sides alternate per opponent): r1 12G x 2 + 12H x 2 = 48,
  r2 96, r3 48G x 2 + 24H x 4 = 192, val 104 x 2 + 32 x 4 = 336, gate rc2_gate_opps 166 x 2 = 332. pd (perch
  defence = perch_offense red): r1 20 + 20 = 40, r2 80, r3 72G + 36H x 2 = 144, val 104 + 32 x 2 = 168, gate 332.
- Score (paired vs rc3_b2b9 on the same cells, --fast): F = (dG + dH) / 2, dG / dH = mean point delta on the G / H
  cells, cumulative over r1..rk; ties by dHP.
  r1 -> r2: top 6 (bf) / 4 (pd) with F > 0. r2 -> r3: top 2 with F > 0 and dG > -0.05.
  r3 -> VAL qualify: F >= +0.05, dG >= -0.02, dHP >= 0, deckL <= base + 1, flips- <= flips+.
  VAL PASS (val cells only): F > 0, dG >= -0.02, dHP >= 0, deckL <= base, flips- <= flips+ + 2; mode winner =
  best VAL F. No winner -> that mode keeps rc3_b2b9's subtree.
- GATE (os1.py gate, only on a winner): final = rc3_b2b9 with each winning mode child swapped in (one variant per
  mode, no combos). (a) broad rc2_gate_opps x 2 fresh seeds per changed mode, base + final: pooled dpts > 0 AND
  opp-CI lower > -0.05 AND dHP >= 0 AND deckL <= base, each changed mode dpts >= -0.02. (b) identity: final rows
  == rc3_b2b9 rows (tag, points, HP, condition, time) on every unchanged scenario (b2b9i_neu / patt / pdef / bf,
  b2b9g_b2b on b2b9_id_opps). (c) lab battery >= 117. PASS iff (a)(b)(c). Info only: HARD1 stress cells.
- Budget ~7,600 games (~11 h at 16.8 bf / 7 pd games per min), chain298: bf, then pd, then gate. rc3_b2b9 stays
  the best checkpoint unless the gate passes AND the user orders adoption.

## 11-23 08:29 OS2 - OS1 follow-up on the butterfly turn-in (user "Keep going" 11-23; DISCOVERY, rules registered
   before any OS2 game; OS1 itself unchanged and still running)
- Evidence: OS1 r1 os1b28 (bf_turnin exit 6000 -> 8000 ft: press_always / level_descend replace the -1,500 ft dive aim from 8,000 to 6,500 ft) F -0.500,
  flips +3/-11, dHP -19.6 (n 48) = the only clearly sensitive butterfly parameter. Never played: its other side and
  turn-in aims between P1A's 1,500 ft steps (0 / -1,500 / -3,000 / +1,500 played; -1,500 kept).
- Variants (lab/r2_tools/os2.py build, my_agents/_sweep/finals/os1/MANIFEST_os2.txt; only bfly_mode bf_turnin
  changes): os1b29 exit 6000 -> 5000 ft, os1b30 -> 5500 ft, os1b31 aim -1,500 -> -2,000 ft, os1b32 -> -1,000 ft.
- Dev = the OS1 bf r2 + r3 cells (lab/_chk/os2_bf_dev.txt, 96 + 192 = 288; rc3_b2b9 rows from OS1, os1b28 never played them).
  Qualify = the OS1 r3 rule (F >= +0.05, dG >= -0.02, dHP >= 0, deckL <= base + 1, flips- <= flips+), top 2 by F.
- VAL = lab/_chk/os1_bf_val.txt (same held-out cells as OS1), OS1 VAL PASS rule. bf winner = best VAL F over the
  OS1 and OS2 passers. If it is an OS2 variant: os1.gate (same clauses) on rc3_b2b9 + it + the OS1 pd winner,
  after chain298 ends. 4 workers next to OS1's 8 (chain299). Adoption = user's call; rc3_b2b9 stays the checkpoint.

## 11-23 08:42 OS1 BUTTERFLY VERDICT: no qualifier -> bfly_mode keeps rc3_b2b9's subtree (rules 06:46)
- r1 (48): 6 kept, all from 1-4 flips (os1b05 / b19 +0.125). r2 (cumulative 144): leaders back to ~0, kept os1b08
  (head-on exit 2,500 ft) and os1b22 (one_circle_slow range 9,000 ft), both F +0.021 = 1 flip. r3 (cumulative 336,
  base 229 W): os1b08 F 0.000 (flips +2/-2), os1b22 F -0.018 (+2/-4) -> no VAL qualifier, VAL not played.
- 9 of 28 variants changed no result in r1; 4 were identical in all 48 games (gun-envelope ATA 40, def_break_lag
  aim / lag, reverse_in commit: those nodes rarely fire in butterfly). Only sensitive parameter: os1b28 bf_turnin exit 8,000 ft F -0.500 (flips
  +3/-11, dHP -19.6) -> OS2 (08:29) tests the other side and the turn-in aim. Read: bfly_mode is at a local
  optimum in one-parameter moves under the current doctrine.

## 11-23 09:50 OS3 - OS1 follow-up on the perch-defence extend exit (standing order 2 / user "Keep going"; DISCOVERY,
   rules registered before any OS3 game; OS1 and OS2 unchanged and still running)
- Evidence: OS1 pd r1 os1p15 (ext_escape until 4000 -> 6000 ft: the extension ends and def_break_lag starts with the
  attacker 6,000 ft behind instead of 4,000) F +0.325, dH +0.650, flips +6/-1, dHP +23.9 (n 40). Mechanism in the
  r1 rows: many base wins at 75-85 s with damage become 100-HP wins at 90-245 s; H losses at 72-79 s become wins.
  Costs seen: mx_30 L -> X (no_contact 300 s), mx_13 W -> L. The slope was never played.
- Variants (lab/r2_tools/os3.py build, my_agents/_sweep/finals/os1/MANIFEST_os3.txt; only pdef_mode ext_escape's
  exit range changes): os1p17 5,000 ft, os1p18 7,000 ft, os1p19 8,000 ft.
- Dev = the OS1 pd r2 + r3 cells (lab/_chk/os3_pd_dev.txt, 80 + 144 = 224; rc3_b2b9 rows from OS1, played by OS3 if
  OS1 stops after r2). Qualify = the OS1 r3 rule, top 2 by F. VAL = lab/_chk/os1_pd_val.txt, OS1 VAL PASS rule.
- Final pick after chain298 + chain299 end: bf winner = best VAL F over the OS1 + OS2 bf passers, pd winner = best
  VAL F over the OS1 + OS3 pd passers (same VAL cells per mode); os1.gate (same clauses) on rc3_b2b9 + those unless
  that exact final was already gated. 4 workers (chain300). Adoption = user's call; rc3_b2b9 stays the checkpoint.

## 11-23 11:22 OS4 - back-to-back relevance screen of the OS1 perch-defence lead (DISCOVERY; rule registered before
   any OS4 game)
- os1p15 (ext_escape exit 4000 -> 6000 ft) leads perch defence (r1-r3 F +0.436, n 264; in VAL now). Likely mechanism
  (RULEBOOK §3: perch attacker 6,000 ft +-20 % behind, +100 kt): rc3_b2b9 extends straight until 4,000 ft while the
  faster attacker closes; p15 breaks at once for starts under 6,000 ft. b2b_c0..c3 carry the same ext_escape node
  (16000 / 4000, cooldown 20 s); b2b is a live-finals game (RULEBOOK §8: neutral, butterfly, back_to_back).
- Variants (lab/r2_tools/os4.py build): os1k01 / os1k02 = rc3_b2b9 with ext_escape's exit 4000 -> 6000 / 8000 ft in
  all four b2b cells, nothing else (children 0-3 only).
- Screen: 96 back_to_back cells whose rc3_b2b9 rows exist (lab/_chk/os4_b2b_screen.txt: 48 SCAN1 non-mut + 48 EVO1
  slant-child cells, opponents round-robin), 2 workers. Rule: a variant changing < 5 % of the rows (tag, HP, time)
  is irrelevant in b2b -> closed. Otherwise: report; a b2b race + gate needs its own registration (not automatic).

## 11-23 12:22 OS1 PERCH-DEFENCE VERDICT: os1p15 passes VAL -> OS1 pd winner, gate running (rules 06:46)
- r1 (40): os1p15 F +0.325 (flips +6/-1), os1p01 +0.075, others <= 0 -> 2 kept. r2 (cum 120): p15 +0.408, p01
  +0.075. r3 (cum 264, base 194 W): p15 F +0.436 (dG +0.341 dH +0.530, opp-CI [+0.265,+0.616], dHP +33.3, W 194 ->
  233, flips +51/-12, deckL 8 -> 1); p01 +0.057 (flips +7/-2). Both qualified.
- VAL (168 held-out: val1 non-mut 104 + os1vp fresh children 64): os1p15 F +0.415 (dG +0.548 dH +0.281, dpts +0.446
  opp-CI [+0.241,+0.663], dHP +28.6, W 125 -> 150, flips +32/-7, deckL 2 -> 0) PASS; os1p01 F +0.168 (dpts +0.196,
  CI [+0.090,+0.317], flips +13/-2) also meets the rule; winner = best F = os1p15.
- Mechanism (RULEBOOK §3: perch attacker 6,000 ft +-20 % behind, +100 kt): rc3_b2b9's pdef ext_escape extends
  straight until the attacker is 4,000 ft back; p15 (exit 6,000) breaks (def_break_lag) at once for starts under
  6,000 ft. Own HP 41 -> 70 on r1+r2, wins later (median 83 -> 106 s), 1 no_contact X in 264.
- OS3 dev (monitoring, 11:55): exit 7,000 ft os1p18 F +0.643 vs p15 +0.455 on the same 224 cells -> OS3 final pick
  decides p15 vs p18 / p19 on these VAL cells. OS1 gate on os1f_xp15 running (chain298).

## 11-23 12:24 OS4 VERDICT: ext_escape exit IRRELEVANT in back_to_back -> closed (rule 11:22)
- os1k01 (6,000 ft) and os1k02 (8,000 ft) in b2b_c0..c3: rows identical to rc3_b2b9 in 96 / 96 b2b cells (48 SCAN1
  non-mut + 48 EVO1 slant children; base 77 W). ext_escape never decides a b2b game; the perch fix is pdef-only.

## 11-23 12:30 OS5 - perch-defence second step: re-tune the break on top of the break-at-once opening (user "Keep
   going"; DISCOVERY + gate, rules and cells registered before any OS5 game)
- Why: with ext_escape's exit raised (OS1 p15 VAL PASS; OS3 p18 / p19 lead dev), def_break_lag opens almost every
  perch-defence game, so its parameters now carry the game; OS1 tuned them only under the old extend-first opening
  (p01 aim -3,000 still met the VAL rule there, +0.196).
- BASE5 = the top-ranked variant of lab/results/os3_pd_dev.txt (OS3 dev F), read when chain302 starts.
- Variants (lab/r2_tools/os5.py build -> my_agents/_sweep/finals/os1/os5q01..q06, MANIFEST_os5.txt): BASE5 with one
  def_break_lag change: q01 aim -2,000 -> -3,000 ft, q02 -> -1,000 ft, q03 lag 3,000 -> 1,500 ft, q04 -> 5,000 ft,
  q05 g_burst 1.0 -> 0.7, q06 g_full_ata 20 -> 40 deg. Only pdef_mode differs from BASE5.
- Cells (os5.py cells, now; newseeds rule salt 11239, opponent draws Random(26112400+ / 26112450+)): lab/_chk/
  os5_pd_{r1,r2,r3,val}.txt: r1 20G + 20H, r2 40 + 40, r3 72G + 36H x 2, val = val1 non-mut 104 + os1vp 32 x 2 with
  fresh seeds (168). G = scan1 non-mut, H = EVO1 children (as OS1 pd).
- Rules = OS1's, every comparison paired vs BASE5: r1 top 4 with F > 0; r2 top 2 with F > 0 and dG > -0.05; r3 VAL
  qualify (F >= +0.05, dG >= -0.02, dHP >= 0, deckL <= base + 1, flips- <= flips+); VAL PASS (F > 0, dG >= -0.02,
  dHP >= 0, deckL <= base, flips- <= flips+ + 2), winner = best VAL F.
- Gate (only on an OS5 winner, after chain300 ends): os1.gate vs rc3_b2b9 on rc3_b2b9 + OS3's final bf pick + the
  OS5 winner's pdef child (same clauses). 4 workers (chain302). Adoption = user's call; rc3_b2b9 stays the checkpoint.

## 11-23 13:48 OS2 VERDICT: os1b32 FAILS VAL -> bfly_mode bf_turnin stays (exit 6,000 ft, aim -1,500 ft) (rules 08:29)
- Dev (288 OS1 r2 + r3 cells): os1b32 (aim -1,000) F +0.087 (flips +40/-31) qualified; b30 (exit 5,500) -0.021, b29 (5,000)
  -0.122, b31 (aim -2,000) -0.188. VAL (336 held-out): os1b32 F -0.096 (dG -0.106 dH -0.086, W 259 -> 248, flips +40/-51)
  -> no OS2 winner. Turn-in exit / aim confirmed at a peak (0, -1,000, -2,000, -3,000, +1,500 all <= -1,500).

## 11-23 14:03 OS6 - butterfly test of the perch-defence lever: bfly_mode ext_escape exit (user "Keep going",
   standing order 2; rules + cells registered before any OS6 game)
- Why: OS3 os1p19 (pdef_mode ext_escape exit 4,000 -> 8,000 ft = break at once, no straight extension) VAL 167 / 168
  F +0.636 (W 125 -> 160, flips +39/-4). bfly_mode holds the same node (merged 16,000 / NOT merged 4,000 ft,
  is_defensive 120, nose_far 120, cd 20 s). No bf variant of OS1 (b01-b28) or OS2 (b29-b32) touched it. OS4 showed it
  never changes a b2b game; bf is unknown.
- Variants (lab/r2_tools/os6.py build -> my_agents/_sweep/finals/os1/os1b33 = 6,000 ft, os1b34 = 8,000 ft,
  MANIFEST_os6.txt): rc3_b2b9 with only bfly_mode's ext_escape exit changed.
- Screen: lab/_chk/os1_bf_r1.txt (48 cells, rc3_b2b9 rows from OS1). A variant changing < 5 % of its rows (tag, HP,
  time) is irrelevant -> closed.
- Dev (relevant variants only): + OS1 bf r2 + r3 cells; standings cumulative r1 + r2 + r3 (336). Qualify = OS1 r3
  rule (F >= +0.05, dG >= -0.02, dHP >= 0, deckL <= base + 1, flips- <= flips+), top 2 by F.
- VAL: lab/_chk/os1_bf_val.txt (336; rc3_b2b9 rows from OS2), OS1 VAL PASS rule (F > 0, dG >= -0.02, dHP >= 0,
  deckL <= base, flips- <= flips+ + 2). Winner = best VAL F -> lab/results/os6_bf_winner.txt.
- Gate: only under its own registration, after the OS3 / OS5 gates (pd child = the gated pd pick then); same os1.gate
  clauses. chain303, 3 workers, log lab/results/os6.log, marker os6.done. Adoption = user's call; rc3_b2b9 stays the
  checkpoint.

## 11-23 14:57 OS1 GATE PASS (os1f_xp15), OS3 VAL PASS (os1p19 = final pd pick, gate running), OS6 closed, OS5 r1
- OS1 gate os1f_xp15 (rc3_b2b9 + os1p15 pdef child), 14:45: (a) broad pd n 332 dpts +0.289 CI [+0.145,+0.443]
  dHP +16.8 W 267 -> 299 flips +52/-20 deckL 5 -> 0; (b) identity 192 / 192; (c) battery 117 >= 117; info HARD1 n 16
  +0.562 (W 10 -> 13) => PASS. Not adopted (user's call).
- OS3 VAL (168): os1p19 (exit 8,000) F +0.654 dG +0.606 dH +0.703 CI [+0.431,+0.857] dHP +46.9 W 125 -> 161 flips
  +40/-4 deckL 2 -> 0 PASS; os1p18 (7,000) F +0.622 PASS. Final pick (best VAL F, OS1 p15 +0.415): pd = os1p19, bf =
  none -> os1.gate on os1f_xp19 started 14:46.
- OS6 screen (os1_bf_r1, 48): os1b33 (6,000) and os1b34 (8,000) identical to rc3_b2b9 in 48 / 48 rows -> IRRELEVANT,
  closed (as b2b in OS4): the break-at-once lever is perch-defence only.
- OS5 r1 (40 fresh cells vs os1p19, which wins 38 / 40): q04 (lag 5,000) F +0.075 (1 flip) is the only survivor; q06
  identical 40 / 40; q02 (aim -1,000) -0.225, dHP -25.3.

## 11-23 15:01 PDA1 - adversarial stress of the perch-defence pick os1p19 (standing order 2: hidden weaknesses, harder
   opponents, no regressions; rules registered before any PDA1 game)
- Why: os1p19 (pdef_mode ext_escape exit 4,000 -> 8,000 ft) passes VAL (W 125 -> 161 / 168) and is in its gate. The
  pools it was tuned and validated on are generic. Check that attackers evolved against it do not turn the
  break-at-once opening into a regression vs rc3_b2b9.
- Parents: the 16 hardest opponents for os1p19 over its OS3 dev + VAL perch-defence rows (pick_hard rule: mean points
  asc, then mean HP diff asc) -> lab/_chk/pda1_parents.txt. Children: lab/r2_tools/mutate.py --parents
  lab/_chk/pda1_parents.txt --seed 26112330 --per 4 --genes 3 --out lab/archetypes/pda1 (64 generic doctrine mutants).
- Cells: each child x 2 fresh seeds (newseeds rule, salt 11240), perch_offense, we red (defence) ->
  lab/_chk/pda1_cells.txt (128). Trees rc3_b2b9 + os1p19 -> lab/results/pda1.jsonl (256 games, 4 workers, chain304).
- Verdict (lab/r2_tools/pda1.py run -> lab/results/pda1.txt): REGRESSION if paired dpts (p19 - base) < 0 and its
  opp-CI upper bound < 0 (then p19 adoption is flagged), else ROBUST. Reported: W, own HP, deckL, children beating p19
  in both seeds. Info only for the gate; adoption = user's call.

## 11-23 15:26 OS5 VERDICT: no def_break_lag change beats os1p19 -> break parameters at a local optimum (rules 12:30)
- r1 (40): q04 (lag 3,000 -> 5,000 ft) F +0.075 only survivor (q06 identical 40 / 40, q02 aim -1,000 -0.225).
- r2 (cum 120): q04 F -0.075 (dG -0.100 dH -0.050, flips +3/-6, dHP -10.6) -> no survivor, no VAL, no OS5 gate.
  os1p19 wins 115 / 120 of the fresh OS5 cells. Perch-defence pick stays os1p19 (gate os1f_xp19 running).

## 11-23 15:46 PDA1 VERDICT: ROBUST (rules 15:01) - one family exposes a hidden weakness of break-at-once
- 128 cells (64 mutants of the 16 hardest attackers for os1p19): os1p19 vs rc3_b2b9 dpts +0.375 opp-CI [-0.023,+0.750]
  dHP +17.7, W 81 -> 97, flips +38/-22, deckL 2 -> 0, own HP mean 37.2 -> 67.4 -> not a regression (rule: dpts < 0
  and CI upper < 0).
- By parent (8 cells each): p19 worse vs val1_vreact/vreact_03 children (base W 8 -> p19 3, -1.88 pts / game; gap
  family, vr=follow), scan1_abt/abt_07 (7 -> 5), evo1/mx_44 (4 -> 2), val1_rl/rlf_08 (8 -> 7); better vs the os1vp /
  evo1 rf_06 + adv_09 kids (e.g. os1vp/mx_11 1 -> 8, mx_12 2 -> 8). p19 losses: 30 health_zero + 1 timeout, median
  77 s (20 deg tier). In OS3 dev + VAL the vreact family as a whole favours p19 (p19 lost 1 of 17 cells, base 6), so
  the weakness is the vreact_03 style (vertical follow), not the archetype.
- Children beating p19 in both seeds: mx_20 (mx_41 kid), mx_22 (vreact_03), mx_29 / mx_32 (mx_44), mx_35 / mx_36
  (os1vp/mx_22) -> rf_06 descendants + vreact_03 = residual perch-defence limit. Not chased (single style, overfit risk).

## 11-23 16:03 GATE PASS os1f_xp19 = rc3_b2b9 + os1p19 pdef child (OS3 final pick; rules OS1 06:46) - candidate, not adopted
- File my_agents/_sweep/finals/os1/os1f_xp19.yaml (sha1 4754efa3a2cb2072, agent_name os1f_xp19). Only change vs
  rc3_b2b9: selector[6] pdef_mode ext_escape NOT merged range_ft 4000 -> 8000 (perch defence breaks at once).
- (a) broad pd (rc2_gate_opps x 2 fresh seeds, n 332): dpts +0.530 opp-CI [+0.395,+0.669] dHP +35.7 W 267 -> 326
  flips +63/-4 deckL 5 -> 0 (os1f_xp15: +0.289). (b) identity 192 / 192 on neutral, perch attack, butterfly, b2b.
  (c) lab battery 120 >= 117 (rc3_b2b9 117). Info HARD1 n 16 +0.562 (W 10 -> 13). => PASS.
- Evidence chain: OS1 r1-r3 (p15 lead), OS3 dev 224 (F +0.643), VAL 168 (F +0.654, W 125 -> 161), gate 332
  (+0.530), PDA1 adversarial 128 (+0.375, ROBUST; weak vs vreact_03 vertical-follow style). OS5: break params at a
  local optimum on top. League value ~ 2 defence games / pairing x ~0.5 = ~+1 pt / pairing; perch is not in the live
  finals bouts (league + 12-01 pre-league seeding only). Adoption / upload = user's call; rc3_b2b9 untouched.
- 11-23 16:15 user "Yes, adopt" -> LEAGUE CANDIDATE = os1f_xp19: my_agents/SUBMIT_finals.yaml (agent_name os1f_xp19, parsed
  tree identical to my_agents/_sweep/finals/os1/os1f_xp19.yaml, tools/validate_agent.py PASS, sha256 ecb077e37658c630...).
  Upload file = my_agents/_sweep/finals/os1/os1f_xp19.yaml (bare code name, sha256 def9b39d0297f53b..., validator
  PASS). Previous pick rc3_b2b9 kept at my_agents/_sweep/finals/rc3/rc3_b2b9.yaml (parsed == the old SUBMIT_finals.yaml,
  checked before the overwrite; sha256 406fbb5861467a18... unchanged). Differs from rc3_b2b9 only in pdef_mode
  (identity 192 / 192). Scrims (user 11-23: The_Chase neutral; GH_StR neutral x 2, b2b x 2, perch; Wild_Turkey bf +
  perch; WhoAmI bf): os1f_xp19 for every scenario (= rc3_b2b9 outside perch defence; the perch scrims give the first
  real check of break-at-once). Nothing committed.

## 11-23 16:39 REAL SCRIMS 11-23 with os1f_xp19 (own study only; 6 matches = 24 games, replays acmi_scrim_agent_2)
- Record 16-0-8: GH_StR neutral 4-0, back_to_back 4-0, perch 3-1; Wild_Turkey perch 3-1, butterfly 1-3; WhoAmI
  butterfly 1-3. Perch attack 4-0, perch defence 2-2.
- Perch defence real check: break at once fires (def_break_lag from 0 s, no ext_escape). Seed 3138421709 (start
  5,020 ft): W 260 s and W 186 s at 100 HP (GH_StR, WT); the old tree on that seed took 88-92 HP at 8 s in 4 / 4 real
  games (maechuri_6 L, WT L and W at 11.6 HP, GH_StR W at 8.1 HP). Seed 4103905860 (5,922 ft): L 206 s (GH_StR, 30 deg
  tier after a long low fight) and L 79 s (WT: deck recovery at 28-34 s, then a slow one_circle_slow fight at
  230-300 kt, hit at 39 / 50 / 78 s); no early hit in either. The old tree won there vs both (11-20 / 11-22) after
  taking 23-48 HP early: 2 wins by the attacker's own hard-deck crash at ~30 s, 1 by a 100 HP shot at 50 s.
  => the break removes the early hit as designed; the s4103 losses = the known open low / slow fight, plus fewer
  attacker deck crashes (the extension fed them speed). n 4; lab evidence (gate n 332) stands; os1f_xp19 kept.
  Both start ranges < 6,000 ft, so p15 = p19 here.
- Butterfly 2-6 = the known AB-regime pass-1 loss on the 4 fixed scrim seeds (P1A / SL, 11-22): turn-in range peaks
  ~9.5 kft > our AB threshold 9 kft (slant_ft_hi 4,500) -> 367 vs 337 kt at 8 s, wider turn; first window foe ATA
  0.8-6 deg vs ours 9-11 (WhoAmI s3483118924: P1 -63 / 0). Lever = doctrine slant, blocked by b2b (SL killed 11-22
  19:15). League seeds are fresh (~1 / 3 of butterfly games in that regime); the finals butterfly bout is exposed.

## 11-23 16:56 REAL BATTERY os1f_xp19 (acmi22, own study only)
- 108 / 120, 36-0-4 (c62_rc real 105 35-0-5 on the same seeds, acmi21). Only change: red_rl perch_defense
  s1213749940 L 10.7 s (0 / 100) -> W 46.4 s by the attacker's hard-deck crash, at 8.8 / 100 HP (the break at once
  survives the first pass but still takes 91 HP). The other 4 losses are identical in time and HP to c62: red_rl
  headon s4118521139 L 36.9 s, red_rl headon s2802846966 L 86.3 s, red_rl neutral s540779695 L 30.5 s (0 / 100),
  red_tactician perch_offense s3033519802 L 92.2 s. Perch defence 10 / 10. Lab battery 120 (the red_rl stand-in
  lacks its ~1 deg aim).

## 11-23 17:04 BFR DESIGN CHECK (user "Yes, start BFR") - closed before any game; no candidate, os1f_xp19 unchanged
- Plan was: a bfly_mode node before bf_turnin: "turn-in opens past 9 kft (our AB_entry threshold) before 12 s" ->
  pass-1 denial aim (+1,500 / -3,000 ft) until 6,000 ft.
- Lab data (scratchpad bfr_diag.py / bfr_diag2.py over the 1,056 rc3_b2b9 P1 rows of lab/results/p1a_study; bf of
  os1f_xp19 = rc3_b2b9 by the gate identity): every turn-in passes 9 kft (rmax9 >= 9,000 in all rows) -> that
  trigger fires in every butterfly game = the P1A whole-turn-in aim change (ti15 / tim30 failed S1 / S1b, -31 / -38
  HP). Trace (bfr_trace.py): the range peaks at ~4 s at start range + ~3.4 kft, a seed property.
- Narrower regime (peak 9-12 kft, default foe off AB): P1 is still won on average (broad pool +17 .. +23 HP per
  1 kft bin; default mirror a11 / a12 with the foe off AB +5.8, won 33 / lost 39). No decision-time observable
  separates the losing cells (rmax9, t_in and speed-gap bins all mixed; the speed gap at 6 s correlates POSITIVELY
  with P1: broad gap >= 30 kt +33 HP). A gated denial would forfeit a won P1 in most triggered games -> not built.
- Real scrim P1 losses on the 4 fixed seeds = the foe's window tracking (lab mirror trace s225096538: foe ATA
  0.1-0.2 deg vs ours 4.4-4.8 in gun_track; regulate vs track_lock = doctrine). Levers spent: doctrine slant (SL),
  turn-in aim (P1A), head-on pull (BFHS / SA1), gun_track params (OS1 b11-b13). Limitation stays: strong head-on
  aimers win ~1 / 2 of butterfly games.

## 11-23 17:38 REAL SCRIMS The_Chase neutral 4-0 + LOW1 low/slow study + BF WINDOW finding (own study, no game run
   for LOW1 / WINDOW; replays never published)
- The_Chase neutral_duel scrims (acmi_scrim_agent_2, 11-23 17:02, os1f_xp19): 4-0, all at 100 HP, kills 93.4 / 105.5 /
  145.6 / 141.3 s. The long fights were low (2-3 kft) and we won them with a +1-2 deg/s turn-rate edge.
- LOW1 (user "Study low/slow fight"): lab perch-defence losses 63 / 988, 43 of them at 60-90 s (20 in 60-70 s), mostly
  0 HP dealt. Mechanism: an angle deficit from the perch start that never closes, press_always flown most of the time,
  bleed to 200-300 kt, kill once the 20 deg tier opens at 60 s. Real GH_StR perch s4103: 200 s low fight at 2.6-4.6 kft,
  ~270 kt, foe ATA 20-50 vs ours 60-110, recover_hard_deck 15-25 % of the time, kill after the 30 deg tier opens at
  180 s. Turn rates equal (17-20 deg/s both). Verdict: the low fight is a rate fight decided by entry angle and cone
  openings; no discriminative lever found. Nothing changed.
- BF WINDOW (new): pass-1 window aim over 287 real butterfly replays (scratchpad aimsum.py: first inbound 3,000 ft
  crossing to the range minimum). All foes: our window ATA 9.6 vs 18.6, < 2 deg share 0.11 / 0.06, W 225 L 62. Strong
  aimers (WhoAmI / wild_turkey / gh_str scrims 11-19..11-23, 3-9 for us): our window ATA 6-11 deg vs theirs 2.6-5.7,
  our < 2 deg share 0.00 in every game (foe 0.00-0.38), pass-1 HP even to -15. The gap is azimuth (ours 5-12 deg,
  theirs 0.5-6); elevation is equal (2-3 deg).
- Mechanism (aimdec.py traces, WhoAmI s3483118924 L, wild_turkey s225096538 L, gh_str s225096538 L): bfly ho_pure
  (mode stable = level-priority roll + signed pitch) nulls the elevation error left by bf_turnin aim -1500 by ~4.4 kft,
  then holds the wings level (roll -8..+8 deg) while the azimuth error grows ~5 deg/s (0 -> 5-12 deg at 3 kft).
  gun_track rolls from 3,000 ft (28 -> 77 deg in 1 s), too late for a 1.5 s window. The foes roll all the way, lift
  vector on us, through inverted, and hold azimuth 0-3 deg. Earlier closed levers are other cases: BFHS = pull at LARGE
  ATA (stable wins there, no overshoot); OS1 b09 = whole head-on exit 3,500 ft. The lab a12_tilvl window probes
  (w_pure / w_gt65 / w_ld3) did not reproduce the strong aimer (foe ATA 21-40 deg, no_contact).

## 11-23 17:38 BFA PROBE - butterfly head-on lateral tracking (standing order 2; variants + read rule registered before
   any BFA game)
- Variants (scratchpad mk_bfa.py on os1f_xp19 -> my_agents/_sweep/finals/bfa/; validator PASS; checked: top child [4]
  only, doctrine unchanged, own copy of the node, no shared anchor):
  bfa_r45 = stable ho_pure 6,500-4,500 ft, then plain pure regulate (g_burst 1.0, g_full_ata 20, aim 0 = the b2b
  ho_pure law) 4,500-3,000 ft; bfa_a4 = stable ho_pure only while ATA > 4 deg, a twin flies the plain pure law at
  ATA <= 4; bfa_l45 = as r45 with lead 0.25 s at 4,500-3,000 ft.
- PROBE (diagnostic; picks the LEAD only, no adoption): os1f_xp19 + 3 variants x lab/_chk/os1_bf_r1.txt + os1_bf_r2.txt
  (144 cells, already played in OS1 dev), 25 s games, pass-1 window stats only (scratchpad labwin.py), paired.
  QUALIFY iff mean window ATA <= base - 1.0 deg AND < 2 deg share >= base + 0.05 AND pass-1 HP lost <= base + 1.0 AND
  pass-1 net (dealt - lost) >= base + 2.0 HP. LEAD = qualifier with the largest net gain; tie -> < 2 deg share.
  No qualifier -> lever closed.
- DEV (only with a LEAD; fresh cells drawn before any DEV game, newseeds rule): LEAD vs os1f_xp19, full games,
  butterfly, sides alternate, --fast: generic G = scan1.txt non-mut x 2 fresh seeds, hard H = the 30 EVO1 slant
  children x 4 fresh seeds. QUALIFY iff F = (dG + dH) / 2 >= +0.05 AND dG >= -0.02 AND dHP >= 0 AND
  deckL <= base + 1 AND flips- <= flips+.
- VAL (only on DEV QUALIFY): val1.txt non-mut x 2 fresh + os1vb x 4 fresh. PASS iff F > 0 AND dG >= -0.02 AND
  dHP >= 0 AND deckL <= base AND flips- <= flips+ + 2.
- GATE (only on VAL PASS): broad rc2_gate_opps x 2 fresh seeds butterfly: dpts > 0 AND opp-CI lower > -0.03 AND
  dHP >= 0; identity rows equal to os1f_xp19 on b2b / neutral / perch attack / perch defence; lab battery >= 117.
  Adoption = user's call.
- 11-23 17:42 ADDENDUM (before any bfa_r40 game; R4 cycle 52 re-read: the doctrine initial pull, gmode initial_pull 7 G at slant
  4,500-4,000 ft, knocks an aligned nose off ~4 deg and stable mode never pulls): bfa_r40 = stable ho_pure 6,500-3,950 ft
  (past the pull band = the b2b ho_skip end), then the plain pure law 3,950-3,000 ft. Same probe cells, same QUALIFY /
  LEAD rule; joins the probe as a 4th variant. DEV / VAL / GATE cells lab/_chk/bfa_{dev,val,gate}.txt drawn 17:40.

## 11-23 17:59 BFA PROBE VERDICT: NO QUALIFIER -> butterfly head-on lateral-tracking lever CLOSED; os1f_xp19 unchanged
- Probe (scratchpad labwin.py, 25 s games, 144 cells os1_bf_r1 + r2, paired, no missing pass): pass-1 window
  mean ATA / < 2 deg share / net HP (dealt - lost), all | G | H:
  os1f_xp19 5.70 / 0.219 / +13.8 | 8.03 / 0.144 / +17.9 | 3.37 / 0.294 / +9.8
  bfa_r45   7.50 / 0.009 / +10.6 | 8.83 / 0.006 / +17.0 | 6.18 / 0.012 / +4.2
  bfa_a4    6.99 / 0.023 / +10.3 | 8.93 / 0.024 / +15.5 | 5.06 / 0.023 / +5.0
  bfa_l45   7.66 / 0.007 / +10.7 | 8.80 / 0.004 / +17.5 | 6.53 / 0.011 / +3.9
  bfa_r40   6.21 / 0.050 / +12.2 | 7.87 / 0.079 / +19.5 | 4.54 / 0.021 / +4.8
  Every variant fails ata - 1, < 2 + 0.05 and net + 2 (HP lost within + 1 for all). DEV / VAL / GATE not run; cells
  lab/_chk/bfa_{dev,val,gate}.txt stay unplayed (fresh for a later registration).
- Why: the plain pure law costs elevation precision. Mean window el error 2.9 -> 4.1-5.1 deg in every variant. At
  4,500-4,000 ft it also takes the doctrine initial pull (r45 / a4 / l45). bfa_r40 avoids the pull band and still
  trades azimuth -0.8 deg for elevation +1.5 deg. Trace evo1 mx_27 s3402284562 red (lab case with the real
  signature: our az 6.7 vs foe 1.1): r40 azimuth 4.6 -> 1.2 deg but elevation 2.0 -> 9.0, the pass lost by 7 HP
  more. mx_27 itself flies the opposite pairing: lead 0.5 regulate approach, then stable in the window.
- Lab vs real: lab hard (H) foes approach near-mirror. Our az median is 1.2 deg there and our < 2 deg share is 0.29
  (we out-aim H: 3.37 vs 5.26). Real strong aimers leave a ~300 ft lateral miss distance (HCA 175-178 deg). The stable
  law at wings level leaves that error out of its pitch plane (dphi 0.6-4 deg logged while az grows to 6). At
  3,000 ft gun_track starts from dphi ~78 deg and needs ~0.8 s to roll there (real L2 log, wild_turkey s225096538).
- After pass 1 (rphase, 8 real strong-aimer L): pass 1 lost by 4-15 HP. Then either pass 2 at 25-30 s from 1.5-5
  kft above (level_descend -> ho_pure stable from a large error; foe min ATA 7.8-9 vs ours 6-12; P2 dealt 0 in 3 of
  5), or an extension race (gh_str: foe 440 -> 718 kt dive, re-merge at ~90 s low). The pass-2 levers are already
  closed (BFLD, BFHS, SA1).
- Remaining limitation (reported): vs strong head-on aimers with an offset approach path we lose the pass-1
  window. Our < 2 deg share is 0.00 in 12 / 12 real games, and no DSL law tested tracks lateral drift without losing
  elevation precision. The levers tried for it are BFA r45 / a4 / l45 / r40, BFHS, OS1 b08 / b09 / b11-b13 and
  R4 cycle 52.

## 11-23 18:08 SA1 STRONG-AIMER POOL - registration (before any sa1 game)
- Why: BFA verdict 17:59. Lab hard foes approach near-mirror (our pass-1 window az median 1.2 deg). Real strong
  aimers leave a lateral miss distance and keep rolling onto it (our < 2 deg share 0.00 in 12 / 12 real games). No
  lab pool reproduces the real butterfly pass-1 window loss, so no lever for it can be measured.
- Family lab/archetypes/sa1 (list lab/archetypes/sa1.txt) = lab/r2_tools/mk_aimfam.py --seed 20261123 --n 48,
  generated 18:06. Members are mk_realfam style trees with three nodes replaced or added:
  - turn-in: pure / lead / lag / rundown, each with its own turn rate and aim offset, active before 12-25 s and
    outside 5-9 kft;
  - head-on: lead / pure, regulate law, never mode stable;
  - gun: pure + track_lock / lead + track_lock / stable.
  Each member also gets 0-3 doctrine genes in the mutate.py bands. All values are uniform draws over the open DSL
  bands, with stratified styles. Nothing is fitted to replays or teams.
- S1 screen (pass-1 probe): each member plays 6 fresh butterfly seeds (sides alternate) vs os1f_xp19, 25 s games,
  scratchpad labwin.py, 288 games. Cells: lab/_chk/sa1_s1.txt.
- SELECTION per member, over its S1 cells that reach a pass 1 (at least 4 of 6 needed):
  (a) foe mean window ATA <= our mean window ATA - 1.0 deg;
  (b) mean pass-1 net HP (foe lost - our lost) < 0.
  Pool = members that pass both (a) and (b). If fewer than 8 do, fill to 8 with the (a)-passers that have the lowest
  mean net, but never with a member that fails (a). If fewer than 8 members pass (a), the pool is reported thin and
  nothing is forced.
- S2 check (fresh seeds, no reselection): each pool member plays 4 fresh butterfly seeds, full 300 s games vs
  os1f_xp19 (labwin.py, 7 workers). Cells lab/_chk/sa1_s2.txt are drawn now for all 48 members; only pool members
  are played. Reported on S2:
  - the pass-1 signature: foe vs our window ATA, < 2 deg shares, net HP;
  - W-D-L and points per game vs os1f_xp19.
  Both are compared with the real strong-aimer losses: our window ATA 6-11, foe 2.6-5.7, our < 2 deg share 0.00,
  foe 0-0.38, pass-1 net -4..-15, real record 3-9 vs strong aimers. The pool is accepted as a lab proxy when (a) and
  (b) hold on the pool mean over S2. os1f_xp19 does not change; the pool is only a measuring stick.
- Seeds: newseeds rule (os1.used_seeds), salt 11240, S1 then S2 in one stream (scratchpad sa_cells.py).

## 11-23 18:21 SA1 VERDICT: strong-aimer pool ACCEPTED as lab proxy (thin, 7 members); os1f_xp19 unchanged
- S1 (288 probe games, 25 s, all 48 members reached pass 1 in 6 / 6): family mean our window ATA 6.53 vs foe 9.97,
  our az 5.2 deg (old lab hard foes: 1.2), pass-1 net +12.4 HP. Rule (a) 7 members, (a)+(b) 6 -> pool 7 =
  sa_02, sa_06, sa_23, sa_26, sa_33, sa_38, sa_41 (lab/_chk/sa1_pool.txt), THIN (< 8 (a)-passers, nothing forced).
  Styles in the pool: lead or pure gun laws 5 / 7, stable 1, track 1; all four turn-in laws present.
- S2 (28 full games, fresh seeds, lab/_chk/sa1_s2_pool.txt): pool mean our ATA 8.14 vs foe 5.93, < 2 deg share
  0.12 vs 0.15, az 6.1 vs 4.5, pass-1 lost 54.4 / dealt 38.8 = net -15.6 HP -> (a) and (b) hold -> ACCEPTED.
  Our < 2 deg share is 0.00 in 20 / 28. Full games: os1f_xp19 18-0-10 (1.93 pts / game).
- Real reference, same rule on all 287 real butterfly games with a pass 1 (scratchpad real_ref.py over
  aimsum_real_bf.txt, every version of ours): (a) 36 games (12.5 %), record 10-0-26; (a)+(b) 32 games, 9-0-23, our ATA
  7.38 vs foe 3.72, < 2 share 0.02 vs 0.32, az 6.5 vs 2.1, net -12.1. These 26 losses are 42 % of our 62 real
  butterfly losses.
- Fit: the pool reproduces our lateral error (az 6.1 vs real 6.5) and the pass-1 HP loss (-15.6 vs -12.1). Its foes
  aim worse than the real ones (foe ATA 5.9 vs 3.7, foe az 4.5 vs 2.1, foe < 2 share 0.15 vs 0.32), and os1f_xp19
  wins 64 % of full games vs 28 % real. Hardest three: sa_26 0-0-4 (pass 1 nearly even, -1.2: lost later),
  sa_41 1-0-3 (pass 1 -43.6), sa_33 2-0-2 -> 3-9 combined. The other four lose pass 1 and still lose 1 of 16.
- Use: dev / probe pool for butterfly head-on levers. Fresh seeds per use (S1 / S2 seeds are spent). Generator
  lab/r2_tools/mk_aimfam.py (a new --seed gives a new family for validation).

## 11-23 18:30 BFB - butterfly head-on: regulate twin when OUT-AIMED inside 3,950 ft (standing order 3: "fix known
   weaknesses ... verify across diverse opponents and held-out seeds"; rules registered before any BFB game except
   the one diagnostic trace named below)
- Evidence (scratchpad passscan.py / aimgate.py, all head-on passes with ATA < 45 both at the 3,000 ft entry):
  - Mechanism, same in pass 1 and pass 2. Traces os1f_xp19 vs sa_41 s1434161518 red (pass 1) and vs sa_26
    s2216578430 blue (pass 2, P1 even, L at 26.9 s). Stable ho_pure rolls toward wings level (level-priority roll),
    nulls elevation, and leaves the azimuth error to grow 4 -> 13 deg while the banked foe (40-65 deg) holds 1-6 deg.
    gun_track takes over only at 3,000 ft and needs ~0.8 s to roll.
  - Gate at the last tick before entry with range >= 3,500 ft, foe ATA <= 5 AND our ATA > foe + 2:
    real P1 7 % of 287 passes, net -2.5 HP, pass lost by > 5 HP in 42 % (all passes: 8 %);
    real P2 4 % of 263, net -30.9, lost 82 %; SA pool P1 36 %, net -32.2, lost 90 %; generic G P1 0 %; H P1 0 %.
    A foe-bank gate is weak: real foes bank >= 45 deg in 71 % of P1 passes, drift share 0.55 vs 0.33.
- Variants (scratchpad mk_bfb.py on os1f_xp19 -> my_agents/_sweep/finals/bfb/). bfly_mode [4] only, doctrine
  unchanged, validator PASS. Each stable head-on node (ho_pure, headon_stable_low) gets a twin right before it, with
  the same conditions plus the gate, flying plain pure regulate (g_burst 1, g_full_ata_deg 20, aim 0 = the b2b ho_pure
  law). The gate is foe_threat aspect 180-F (foe ATA <= F) AND nose_far N (our ATA > N) AND merged 3,950 (inside
  3,950 ft = past the doctrine initial-pull band 4,500-4,000). Variants:
  - bfb_t5n6_c3950 (F 5, N 6);
  - bfb_t5n4_c3950 (F 5, N 4);
  - bfb_t8n6_c3950 (F 8, N 6);
  - bfb_b45_c3950 (foe_banked 45 instead of the out-aimed pair; control).
  One diagnostic trace has been played: bfb_t5n4 vs sa_26 s2216578430 blue (a probe cell). The twin fired at
  3,700 ft in P1 and P2, and the game went L -> W (4.4 HP). It is not a criterion.
- PROBE (screen, spent cells): scratchpad bank_cells.txt = SA pool S2 28 + G 72 + H 72 (= BFA probe cells). 60 s
  games, labwin.py, paired with the os1f_xp19 rows bank_lab.jsonl. pnet = sum over passes 1-2 of (dealt - lost);
  end = hp_me - hp_op at game end. QUALIFY iff:
  - SA mean pnet gain >= +5 HP;
  - G+H mean pnet change >= -0.5;
  - G+H mean end change >= -1.0.
  Up to two qualifiers, highest SA gain first, go to DEV. None -> stop, report.
- DEV (fresh): (i) SA pool x 8 fresh seeds each, 56 cells, lab/_chk/bfb_sa_dev.txt; (ii) broad lab/_chk/bfa_dev.txt
  (328, unplayed). Butterfly, full games, league.py --fast via os1.play, paired vs os1f_xp19.
  QUALIFY iff (i) SA dpts >= +0.20 per game AND (ii) broad dpts >= -0.01, dHP >= 0, deckL <= base + 1, and
  flips- <= flips+ + 2.
- VAL: (i) SA pool x 8 more fresh seeds, lab/_chk/bfb_sa_val.txt (56); (ii) lab/_chk/bfa_val.txt (336). PASS iff
  (i) SA dpts > 0 AND (ii) broad dpts >= -0.01, dHP >= 0, deckL <= base.
- GATE:
  - (a) broad lab/_chk/bfa_gate.txt (332): dpts >= -0.01, opp-CI lower > -0.03, dHP >= 0.
  - (b) HELD-OUT strong aimers: new family sa2 = mk_aimfam.py --seed 20261124 --n 48, selected by the SA1 rule
    (a)+(b) on os1f_xp19 probe rows. The selection is played before any candidate game on sa2. Then pool x 8 fresh
    seeds, full games: dpts > 0.
  - (c) identity: LEAD == os1f_xp19 on lab/_chk/bfa_id_cells.txt (non-butterfly scenarios + 48 perch defence).
  - (d) lab battery >= 117.
  PASS iff (a)-(d). Adoption is the user's call.
  Reported, not criteria: league value = SA-type share of real butterfly games (12.5 %) x dpts.
- Seeds: newseeds rule (os1.used_seeds), salt 11241 for the bfb_sa_dev / bfb_sa_val cells (drawn now); salt 11242
  for sa2 when it is drawn.

## 11-23 18:55 BFB PROBE (3 of 4 variants scored; b45 control still playing): no qualifier so far -> BFB2 registered
- PROBE on the 172 spent cells, 60 s, paired with the os1f_xp19 rows (pnet = passes 1-2 dealt - lost; end = HP diff):
  - bfb_t5n6_c3950: SA pnet -0.51, end -3.17 | G+H pnet +2.25, end +2.33;
  - bfb_t5n4_c3950: SA +1.62 / -1.04 | G+H +2.41 / +2.24;
  - bfb_t8n6_c3950: SA +2.10 / -1.32 | G+H +3.47 / +3.21.
  None reaches SA pnet >= +5, so none goes to BFB DEV. The b45 control is scored when it finishes. The BFB DEV / VAL
  cells stay unplayed.
- Split (descriptive, scratchpad bfb_split.py). A pass counts as a fire when the base pre-3,500 ft tick meets the
  variant's gate. Axis: VERT if |el| > |az|, else LAT. Values are the variant - base pass-net change:
  - t5n6: G+H P2 LAT n 22, +13.1 (13 better / 4 worse); SA P2 LAT n 2, +16.3; SA P1 VERT n 7, -12.6 (4 worse).
  - t5n4: G+H P2 LAT n 24, +13.8 (15 / 4); G+H P2 VERT n 1, +6.8; SA P1 VERT n 7, -12.6; SA P1 LAT n 2, +5.7.
  - t8n6: G+H P2 LAT n 26, +17.8 (16 / 3); SA P2 LAT n 3, +31.6; SA P1 LAT n 3, +20.3; SA P1 VERT n 9, -9.8 (5 worse).
  Passes that do not fire are unchanged (|dnet| <= 0.6).
- Root cause, revised. Almost every lab pass-1 fire is an ELEVATION error left by the bf_turnin dive. Trace os1f_xp19
  vs sa_38 s2105931423 blue, pass 1: the foe is 500 ft above, our pitch is -9 deg, and the LOS is 13 deg above the
  nose. The stable law pulls the nose up at ~17 deg/s; the regulate twin pulls at ~10 deg/s, because its G is
  proportional to angle / g_full_ata_deg and the floor is 20. Pass 1 then loses 69.5 HP instead of 12.4. The stable
  law is already the best DSL law for that case: there is no az / el split condition, g_full_ata_deg >= 20, and the
  track window ends at 3,000 ft. Pass 2+ is LATERAL drift under the stable law, which the twin fixes.
- Real check (291 real butterfly replays, scratchpad gate_axis.py, gate F 5 / N 6):
  - pass 1 fires are rare (6 / 287) and nearly even;
  - after 20 s the gate fires in 21 passes, all bad: P2 LAT n 6 net -34.9 (all lost); P2 VERT n 3, -31.2; P3 LAT
    n 3, -20.8; P3 VERT n 9, -11.8.
  Lab base, same gate: P2 LAT n 25, net -29.4, lost 92 %.

## 11-23 18:55 BFB2 - butterfly head-on, pass 2+: regulate twin when out-aimed inside 3,950 ft after 20 s
   (standing order 3; rules registered before any BFB2 game)
- Variants (scratchpad mk_bfb2.py on os1f_xp19 -> my_agents/_sweep/finals/bfb/). They are the BFB twins plus
  condition elapsed min_s 20. That is bf_turnin's own phase boundary (NOT elapsed 20.0, asserted by the generator).
  Pass-entry times: lab P1 <= 13.8 s and P2 >= 22.1 s; real P1 <= 14.9 s and P2 >= 19.3 s. bfly_mode [4] only,
  doctrine unchanged, validator PASS. F brackets the gate:
  - bfb2_t5n6_c3950_e20_g20;
  - bfb2_t8n6_c3950_e20_g20;
  - bfb2_t12n6_c3950_e20_g20.
  (A g_full_ata_deg 8 twin was refused by the validator, whose floor is 20.)
- Risk the lab cannot measure: the twin also fires on real VERT passes after 20 s (12 of 21 real fires); the lab has
  1 such fire (+6.8). Reported, not gated.
- PROBE (bank_cells, 60 s, labwin.py, paired with bank_lab.jsonl). QUALIFY iff:
  - G+H pnet >= +1.0 AND G+H end >= +0.5;
  - SA pnet >= -0.5 AND SA end >= -1.0.
  The qualifier with the highest G+H end goes to DEV; a tie goes to the larger F. None -> stop, report.
- DEV (fresh, unplayed; the BFB DEV cells): lab/_chk/bfb_sa_dev.txt (56) + lab/_chk/bfa_dev.txt (328) =
  lab/_chk/bfb_dev_all.txt, full games, league.py --fast via os1.play, paired vs os1f_xp19 (scratchpad bfb2_run.py).
  QUALIFY iff all of:
  - pooled dpts >= +0.03;
  - broad dHP >= 0;
  - SA dpts >= -0.06 (one net W -> L allowed);
  - deckL <= base + 1;
  - flips- <= flips+.
- VAL: lab/_chk/bfb_sa_val.txt (56) + lab/_chk/bfa_val.txt (336). PASS iff all of:
  - pooled dpts > 0;
  - broad dHP >= 0;
  - SA dpts >= -0.06;
  - deckL <= base;
  - flips- <= flips+ + 2.
- GATE:
  - (a) lab/_chk/bfa_gate.txt (332): dpts > 0, opp-CI lower > -0.03, dHP >= 0.
  - (b) HELD-OUT strong aimers sa2 (lab/archetypes/sa2 = mk_aimfam.py --seed 20261124 --n 48, generated 18:34;
    cells lab/_chk/sa2_s1.txt 288 + sa2_gate.txt 384, salt 11242, drawn 18:35 before any sa2 game). The pool is
    selected by the SA1 rule on os1f_xp19 S1 rows (25 s) before any candidate game on sa2; pool cells
    lab/_chk/sa2_gate_pool.txt, full games: dpts >= -0.02.
  - (c) identity on lab/_chk/bfa_id_cells.txt (os1_id_cells without butterfly + first 48 os1_pd_gate).
  - (d) lab battery >= 117.
  PASS iff (a)-(d). Adoption is the user's call. os1f_xp19 stays the best checkpoint until then.

## 11-23 19:27 BFB PROBE final + BFB2 PROBE verdict: bfb2_t12n6_c3950_e20_g20 -> DEV; sa2 pool selected
- BFB control bfb_b45_c3950: SA pnet +2.54 end -6.63 | G+H -3.44 / -5.50 (H -10.75, changed 121 / 144). The foe-bank
  gate is a bad discriminator. BFB final: no qualifier; BFB DEV / VAL cells unplayed (now used by BFB2).
- BFB2 PROBE (172 spent cells, 60 s; BFB2 rule applied by hand; the scorer's printed flag is the BFB rule):
  - bfb2_t5n6:  G+H pnet +2.06, end +1.90 | SA +1.38 / +0.35 -> qualifies;
  - bfb2_t8n6:  G+H +3.28 / +2.77 | SA +5.33 / +5.08 -> qualifies;
  - bfb2_t12n6: G+H +3.81 / +3.17 | SA +5.06 / +5.07 -> qualifies, highest G+H end -> DEV.
  Pass 1 is identical to os1f_xp19 in every cell for all three (the elapsed 20 gate works).
  t12n6 split: G+H P2 LAT fires n 37, +14.0 HP per pass (21 better / 6 worse); G+H P2 VERT n 2, -2.1; SA P2 LAT n 5,
  +18.2; SA P2 VERT n 3, -10.0 (1 worse). The VERT risk shows up in the lab only as small counts.
- sa2 held-out selection (os1f_xp19 S1 rows, scratchpad sa2_s1.jsonl, 288 games 25 s, no candidate game on sa2):
  SA1 rule (a) 4, (a)+(b) 4 -> pool 4, THIN: sa_31, sa_09, sa_37, sa_01 (lab/_chk/sa2_pool.txt). Pool S1 mean: our
  window ATA 8.02 vs foe 5.84, az 6.3 vs 4.3, pass-1 net -9.8. GATE (b) cells lab/_chk/sa2_gate_pool.txt (32).
## 11-23 20:35 BFB2 VERDICT: VAL FAIL -> BFB2 closed, os1f_xp19 unchanged
- DEV (lab/_chk/bfb_dev_all.txt 384 fresh, full games): PASS at the bar. Pooled dpts +0.031, opp-CI [-0.034, +0.094],
  dHP +1.5, W 286 -> 290, flips +11 / -7, deckL 0 -> 0. Split: G -0.029, H +0.150, SA 0.000. Up-flips are H pass-2
  losses at 26-32 s turned into wins. The G down-flip rf_09 s1559774878 blue is noise (trace: both builds lose the
  same pass 2, -37 HP; base survives on 5.0 HP and wins at 111 s, the lead dies at 30.5 s).
- VAL (lab/_chk/bfb_val_all.txt 392 fresh): FAIL. Pooled dpts -0.003, opp-CI [-0.070, +0.070], dHP +0.4,
  W 307 -> 306, flips +12 / -13, deckL 1 -> 1. Split: G -0.014, H +0.016, SA 0.000.
- DEV + VAL pooled (776): ~+0.014 pts / game, flips +23 / -20, dHP ~+0.9. The pass-2 HP gain on firing passes
  (+14 HP, probe) does not turn into points on fresh broad cells. GATE not run; sa2 pool (4) unplayed by candidates.
- Lesson: the bf pass-2 lateral drift is real (real after-20 s fires: 21 passes, all lost), but fixing the pass alone
  is points-neutral. The fired passes are mostly games already decided by energy / position, and the extra HP only
  moves the margin. The pass-1 elevation case belongs to the stable law (no DSL lever). Bf head-on twin levers CLOSED.
## 11-23 20:53 SAVE POINT (user "save all progress, and wait for my cue for next task")
- Live league build behind the 11-23 #2 (2575) = rc3_b2b9 (user-corrected). The user uploads os1f_xp19
  (my_agents/_sweep/finals/os1/os1f_xp19.yaml, sha256 def9b39d0297f53b, agent_name os1f_xp19) before the 11-25 close.
- Session scratchpad saved to lab/results/finals_scratch/ (282 files, 8.1 MB, hash-checked, no ACMI). README there.
  lab/results is git-ignored = local only.
- In-repo, uncommitted:
  - lab/r2_tools/mk_aimfam.py;
  - lab/archetypes/sa1 + sa2 (+ .txt);
  - lab/_chk/sa1_*, sa2_*, bfb_*, bfa_*;
  - my_agents/_sweep/finals/bfa + bfb.
  Nothing committed since 694bab8 (Codex gate + commit on the user's word).
- Next task waits for the user's cue: hunt another scenario's losses (perch defence / b2b). Fresh unplayed cells
  left: lab/_chk/bfa_gate.txt (332) and lab/_chk/sa2_gate_pool.txt (32, sa2 pool).
- 11-23 user confirmed: os1f_xp19 upload went through -> live league build = os1f_xp19 (from the 11-25 close). Next step awaits user pick: SCAN2 or perch-def vertical-follow pocket.

- 11-23 late: all 11-23 scrims parsed (lab/results/real/scrim_1123.jsonl, 52 g, os1f_xp19 assumed): 32-16-4X; neutral 20-4-4X (all L / X = low fight 1.5-2.2 kft, ALTRECOVER 58-87 %, hits after 150-290 s; The_Chase changed agent 3x on the same seeds: 4-0 -> 1-0-3X -> 1-3; LOVEATTACK 3-1 / 3-0-1X), bf 2-10 (P1, fixed 9-12 kft scrim seeds), b2b 4-0, perch att 4-0 / def 2-2 (s4103). Nothing built; next = user pick.

## 11-24 LO NEUTRAL LOW FIGHT (user "Neutral low fight") - study, probe design
- CORRECTION to the 11-23 late entry: league_scan "ALTRECOVER" = time below 4,000 ft, NOT time in recover_* nodes.
- Real mechanism (juju_tf.py + turnrate.py on the 11-23 scrims, os1f_xp19 assumed): every neutral L / X vs The_Chase
  23:03 / 19:07 and LOVEATTACK = level low turn at 1.4-2.2 kft, both ~280 kt, Nz ~5, equal Es. 60-230 s split:
  press_always 51-71 % of the time, our yaw 19.3-20.4 vs foe 19.0-19.9 deg/s, our ATA drift -0.2..-1.0 deg/s (we gain);
  recover_* 29-49 %, our yaw 17.3-18.6 vs 19.2-19.8, ATA drift +0.4..+3.3 deg/s (we lose) -> net loss, foe ATA 75 -> 13-25
  by 150-290 s, hit at the 20 / 30 deg tiers. The 17:02 4-0 vs the older The_Chase: recover 0-11 %.
  Cause: neutral deck_guard low_altitude(1,500 ft, 5 s) fires on mild sink in a 1.7-2.0 kft level turn; commit 3 s
  (child re-ticked, a failing child HOLDS the last command) with _lo aim 1,500 ft over the foe tilts the lift vector
  ~28 deg out of the turn plane (cos 28 = 0.88 ~ 17.4 / 19.9) -> climb, then press dives at the foe -> next trigger.
- Lab repro (os1f_xp19 vs st_opps level turners on the 4 scrim seeds, real sides; labacmi.py, design data): 14-1-5X;
  same split (recover 7-37 %, recover yaw -2.0..-2.6 deg/s vs foe, ATA drift +0.1..+4.5 deg/s); a8_lowturn_1800 closest
  to real (recover 30-37 %, 1-1-2X). Lab proxies are weaker than the real teams (more W / X), the mechanism is the same.
- Variants lab/r2_tools/mk_lo.py on os1f_xp19 -> my_agents/_sweep/finals/lo/ (neutral_mode deck_stab / deck_guard
  only; steep branch within 6 s of the deck never weakened): lo_a10 (_lo aim 1,500 -> 1,000), lo_a5 (-> 500), lo_c1
  (split commit, _lo hold 3 -> 1 s), lo_c1a10, lo_t3 (split, _lo trigger lookahead 5 -> 3 s). Split note: the steep
  branch then holds aim 4,000 for its full 3 s (before: could switch back to _lo mid-commit) = more conservative.
- DESIGN PROBE (design data only, never a criterion): 7 opps (5 level turners, a6_deckhug_2300, a9_follow_2300) x the
  4 scrim seeds, real sides, ACMI kept (scratchpad low2/), base + 5 variants.
- New generic families (lab/r2_tools/mk_lofam.py, NOT replay-fitted): a14 = LO DEV (7 level turners 1.6-2.4 kft with
  pure / lead 0.5-1.5 s / lag, g 0.8-1.0, own guard margins 350-500 + 1 deck-hug); a15 = LO GATE (5 level + 1 hug,
  other params), never in design / dev. a13 (RX2 held-out) confirmed never played -> joins the gate pool.
  Seeds (newseeds.py salt 20261124): lab/_chk/lo_dev_seeds.txt (8), lo_gate_low.txt (16), lo_gate_broad.txt (8).
  Pools: lab/_chk/lo_dev_opps.txt (st_opps 8 + a14 8), lab/_chk/lo_gate_opps.txt (a13 6 + a15 6).
- REGISTERED 11-24 06:50 (before any LO dev / gate game; the design probe is design data, chosen candidates <= 2):
  DEV, --fast, sides alternate (no --both), base os1f_xp19 in the same files:
    D1 low band: lab/_chk/lo_dev_opps.txt (16) x lab/_chk/lo_dev_seeds.txt (8), n 128 / tree -> lab/results/lod_low.jsonl
    D2 broad regression: lab/_chk/pd_opps.txt (43) x lab/_chk/dk_dev.txt (5), n 215 / tree -> lab/results/lod_broad.jsonl
    QUALIFY iff D1 dpts > 0, D1 flips + > flips -, D1 dHP >= 0, D1 deckL <= base + 1; AND D2 dpts >= -0.03,
    D2 flips - <= flips + + 2, D2 deckL <= base + 1, D2 X <= base + 2. LEAD = higher D1 dpts (tie: D1 dHP, then the
    smaller change in the order lo_a10, lo_a5, lo_c1, lo_t3, lo_c1a10).
  GATE (LEAD vs os1f_xp19, --fast, sides alternate):
    (a) broad neutral: lab/archetypes/vbroad7.txt (166) x lab/_chk/lo_gate_broad.txt seeds 1-4, n 664: dpts >= 0,
        opponent-cluster CI lower > -0.03, dHP >= 0, deckL <= base + 2, X <= base + 3.
    (b) held-out low band: lab/_chk/lo_gate_opps.txt (a13 6 + a15 6) x lab/_chk/lo_gate_low.txt (16), n 192:
        (opponent, seed)-cell CI lower > 0 AND deckL <= base + 2.
    (c) identity: perch attack / perch defence / butterfly / back_to_back rows identical to os1f_xp19 (os1i + os1g_pd cells).
    (d) lab battery (lab/r2_tools/battery.py) >= 117 (os1f_xp19 lab 120); any W -> L reported.
    PASS (a)-(d) -> adoptable (user's call; real check = neutral scrim vs a low turner). Else os1f_xp19 stays.
- 11-24 06:58 COUNT FIX (rules unchanged): D2 = pd_opps 42 opponents x dk_dev 4 seeds = n 168 / tree (the 43 / 5 above
  counted header lines). Gate (c) cells written: lab/_chk/lo_id_cells.txt = os1f_xp19 rows of os1i (b2b 96, bf 48,
  perch attack 24) + every 7th os1g_pd row (perch defence red, 48) = 216 cells; identity = same tag + HP + t_end.
- 11-24 06:58 side check (real 11-23 pdef L s4103 vs GH_StR, 206 s, 71 % below 4 kft): turnrate split press 69 % ATA
  drift +0.26 deg/s (we lose), recover 31 % -1.37 (we gain) = NOT the neutral recovery-cost mechanism -> LO stays
  neutral_mode only.
- 11-24 07:10 DESIGN PROBE result (148 g, 7 opps x 4 scrim seeds, real sides; design data, not a criterion):
    os1f_xp19 21-0-2-5X deckL 1 dHP/g +63.3 | recover share 18 %, recover dyaw -2.97 deg/s vs foe, recover dATA +2.03
    lo_a10    23-0-0-5X deckL 0 +72.0 | 21 %, -2.60, +0.49 | flips +4 / -2
    lo_a5     27-0-0-1X deckL 0 +83.5 | 22 %, -1.44, -0.07 | flips +7 / -1
    lo_c1     21-0-6-1X deckL 2 +56.0 | lo_c1a10 20-0-7-1X deckL 2 +53.7 | lo_t3 17-0-11-0X deckL 4 +21.2 (flips +3 / -7)
  Reading: the recovery aim is the lever (aim 500 = recovery no longer loses angle, dATA ~0); every SPLIT-commit
  variant is worse (the split steep branch holds aim 4,000 for its full 3 s and fires more; lo_t3 recover dATA +4.68).
  PICK (<= 2): lo_a5, lo_a10. No lower aim built: the mechanism is neutralised at 500, lower only adds deck risk.
  DEV launched 07:12: D1 then D2 (rules above), --workers 7; then base os1f_xp19 gate rows (a) / (b) run
  speculatively (lab/_chk/lo_gate_broad4.txt = seeds 1-4 of lo_gate_broad) so the gate does not wait on them.
- 11-24 07:14 deck-margin check on the probe ACMIs (scratchpad zmarg.py; our min altitude per game): lo_a5 median
  1,540 ft, p10 1,282, min 1,239, 0 games below 1,200 ft; lo_a10 1,612 / 1,461 / 1,408; split variants reach 998-999
  (lo_t3 5 games < 1,200, steep branch 28 s/g vs 9-10). lo_a5 flies ~70 ft lower but never near the deck here.
  Note: in deck_stab (foe >= 1,000 ft below us) aim foe + 500 points BELOW us -> keeps diving at the foe until the
  steep branch (6 s to the 1,000 ft deck, aim 4,000) takes over; deck-hug foes in D1 (a6, a14_hug) / gate (a15_hug) test it.

## 11-24 07:40 SCAN2 - fresh discovery scan of os1f_xp19 (DISCOVERY, not a gate; registered before any scan game)
- Purpose (user 11-24 directive "uncover hidden or overlooked failures masked by noise"): re-measure what costs the
  live build points after the pdef break-at-once fix (SCAN1 was rc3_b2b9: generic 3.19 per pairing = bf 1.33, pdef
  1.21, b2b 0.48, patt 0.17, neutral 0.00). No tree change here.
- Opponents lab/archetypes/scan2.txt (104): SCAN1's 8 non-mut generators, same commands, fresh generator seeds
  26112401-08 (rf 24, bfadv 16, abt 8, roll 8, vreact 8, b2b 16, tt 12, rl 12). mut dropped (SCAN1: near-mirror
  symmetry, not a field style). Every opponent flies all 4 scenarios.
- Seeds (newseeds.py salt 11241, rule fixed before the draw was read: b2b = first draw per energy cell 0-3, then
  neutral 2, butterfly 2, perch 1 in draw order): lab/_chk/scan2_{b2b,neu,bf,pp}_seeds.txt.
- Games (--fast, os1f_xp19 only): butterfly x 2 (sides alternate), back_to_back x 4 (alternate), perch_offense x 1
  seed x both roles, neutral x 2 (alternate) = 10 / opponent, 1,040 games, run in that order on 3 workers beside LO.
  Out lab/results/scan2_{bf,b2b,pp,neu}.jsonl.
- Read (lab/results/finals_scratch/scan2read.py = scan1read.py rules): points lost per 16-game pairing equivalent
  (4 neu / 2 patt / 2 pdef / 4 bf / 4 b2b) by family x scenario, hardest 16, every loss; then ACMI traces of the worst
  losses grouped by mechanism.
- Follow-up rule (= SCAN1): a mechanism becomes a fix candidate only if it costs >= 0.25 pts per pairing on the scan
  or also appears in real losses, and is not a closed lever. Each fix gets its own registered dev + gate on a
  validation pool from the same generators reseeded 26112411-18, + broad gate + identity + lab battery.

## 11-24 09:00 P2 - butterfly PASS-2 approach from above (user 11-24 directive: first-pass / head-on losses, missed
   firing opportunities; registered before any P2 game)
- NEW EVIDENCE (real 11-23 butterfly scrims vs strong aimers, scrim_1123.jsonl passes): pass 1 is an EVEN trade in 10 of
  12 games (we take 52-64 HP, deal 51-59; net -1..-8; exceptions WhoAmI s3483 -63/+0, s777 -60/+7). Pass 2 at 25-30 s
  decides: we take 24-43, deal 0 in 8 of 12 (our window ATA 8-18 deg, never better than at entry; foe 4-10; we are
  1.5-2.5 kft ABOVE, dEs +2,400-3,500 ft). Before 60 s only ATA < 10 deg deals damage -> our pass 2 deals nothing.
  The 11-23 "bf = pass-1 loss" reading was wrong for these 12 games: pass 1 is lost by a few HP, pass 2 by ~40.
- Trace (real The_Chase s777037865 blue): after pass 1 we climb (+40 deg, 374 -> 270 kt), foe dives (-75, 405 kt);
  level_descend (aim 2,000 ft below the foe, 9-5 kft) dives us at -50..-79 deg at a foe climbing +45; at 5 kft our ATA
  19.7, ho_pure stable 11.1 -> 7.3 at 3.9 kft, then 10.3 -> 13.5 -> 15.1 in the window (gun_track). Lab SCAN2 losses
  abt_02 / bb_07 (labacmi replays, scratchpad s2bf/): same shape (5 kft 22-25 deg -> 6.5-9 at 3.5 kft -> 11-12.6 in the
  window, foe 9-10), pass 1 even (-57..-63 / +58..+70). Earlier closed levers were pass 1 (BFA / ap_* / BFB) or pass 2
  vs lab generic without this geometry (BFLD = no dive, BFB2 = regulate twin); SA1 / SA2 strong aimers did not exist
  when BFLD ran.
- Hypothesis: the pass-2 window ATA is set by the error level_descend leaves at 5 kft; a shorter / shallower dive
  lets the stable head-on law settle before 3 kft, moving our pass-2 ATA under 10 deg (0 -> 0.75 tier).
- Variants lab/r2_tools/mk_p2.py -> my_agents/_sweep/finals/p2/ (bfly_mode level_descend only; other scenarios
  identical by construction; level_descend cannot fire in pass 1): p2_ld7 (band 9-7 kft), p2_a10 (aim -1,000),
  p2_ld7a10 (both), p2_nold (no level_descend = BFLD, reference).
- DESIGN PROBE (design data only): the 23 SCAN2 butterfly non-wins + 20 random SCAN2 butterfly wins (Random(20261124))
  = 43 cells x 5 trees, labacmi with ACMI, scratchpad p2probe/. Read: W-L, pass-2 window ATA us / foe, pass-2 HP,
  flips vs base. Pick <= 2 for DEV.
- DEV (registered now, --fast, sides alternate, base os1f_xp19 in the same files):
    D1 strong aimers: lab/archetypes/sa1 pool (lab/_chk/sa1_pool.txt, 7) x 8 fresh butterfly seeds -> lab/_chk/p2_dev_sa_seeds.txt
    D2 broad: lab/archetypes/scan2.txt (104) x 2 fresh butterfly seeds -> lab/_chk/p2_dev_seeds.txt
    out lab/results/p2d_{sa,broad}.jsonl. QUALIFY iff pooled (D1 + D2) dpts > 0, flips + > flips -, dHP >= 0,
    deckL <= base + 1, AND D1 dpts >= 0. LEAD = higher pooled dpts (tie: pooled dHP, then p2_a10, p2_ld7, p2_ld7a10).
    p2_nold may qualify only if it beats the others on pooled dpts by >= 0.05 (it failed BFLD).
  GATE (LEAD vs os1f_xp19): (a) VALIDATION = SCAN2 generators reseeded 26112411-18 (lab/archetypes/p2val.txt, 104,
  never played) x 2 fresh butterfly seeds x BOTH sides (n 416): dpts >= 0, opp-CI lower > -0.03, dHP >= 0;
  (b) held-out strong aimers lab/_chk/sa2_gate_pool.txt (4, never played by candidates) x 8 fresh seeds both sides
  (n 64): dpts >= -0.05; (c) identity: non-butterfly cells of lab/_chk/lo_id_cells.txt identical; (d) lab battery
  >= 117 (os1f_xp19 120), W -> L reported. PASS -> adoptable (user's call).
- 09:20 ADDENDUM (before any p2_reg game): SCAN2 loss node traces (scratchpad p2nodes.py, 23 lab bf losses): at 5 kft
  the node is ho_pure 13 / level_descend 6 / other 4; under ho_pure (STABLE) our ATA DIVERGES 5 -> 3 kft on crossing
  passes (HCA 155-170; rf_08 5 -> 12 -> 19, rf_15 6 -> 15 -> 22, rlf_11 5 -> 10 -> 20) while the foe's converges
  (13 -> 3 -> 0). Pass 1 (HCA ~177) does not show it. BFB2 switched to regulate only inside 3,950 ft and only when
  out-aimed = after the divergence starts. Added variants (mk_p2.py): p2_reg = pass 2+ (elapsed >= 20 s) head-on
  approach 6,500-3,000 ft (is_head_on 120, closing 600) flies plain pure regulate (g_burst 1, g_full_ata 20, aim 0,
  node ho_reg2) before ho_pure / headon_stable_low / approach_lead5; p2_regld7 = p2_reg + p2_ld7. Same probe cells,
  same DEV / GATE rules (LEAD tie order: p2_reg, p2_a10, p2_ld7, p2_regld7, p2_ld7a10).
- 11-24 09:15 LO DEV VERDICT (lab/results/lod_score.txt): LEAD = lo_a5. D1 low n 128: 96-0-9-23X -> 121-0-2-5X, dpts
  +0.586 opp-CI [+0.328, +0.867], dHP +26.4, flips +29/-4, deckL 5 -> 2; D2 broad n 168: identical outcomes (167-0-1),
  dHP +1.6. lo_a10 also qualifies (D1 +0.141, CI [-0.094, +0.398], flips +15/-9). GATE (a)-(d) on lo_a5 launched; the
  lo_a5 rows go to lab/results/lodg_{broad,low,id}_c.jsonl (base rows run in lodg_{broad,low}.jsonl by the DEV chain;
  no two writers on one file), battery -> lab/results/batt_lo_a5.json.
- 09:35 ADDENDUM (before any p2b game): SCAN2 back_to_back losses show the same pass-2 shape (adv_04 / adv_05 / rf_08:
  P1 even or won, P2 lost with our ATA 10-15 vs foe 4-9). p2b_reg (mk_p2.py) = the ho_reg2 node in b2b_c0..c3 before
  ho_pure with elapsed >= 24 s (b2b P1 windows 15-18 s, P2 28-39 s). Design probe: 17 SCAN2 b2b non-wins + 20 random
  SCAN2 b2b wins (Random(20261124)) x {os1f_xp19, p2b_reg}, scratchpad p2bprobe/. Its DEV / GATE get their own
  registration if the probe shows a pass-2 gain without down-flips.
- 11-24 09:58 P2 DESIGN PROBE read (design data, scratchpad p2probe/, p2sum.py; 43 cells = 23 SCAN2 bf non-wins + 20 wins):
    os1f_xp19 20-0-23 | P2 our ATA_min 12.2 foe 20.2, our < 10 deg 20/43, P2 net HP -6.6
    p2_reg    35-0-8  flips +15 / -0, dHP/g +15.7 | P2 our 8.4, < 10 deg 30/43, P2 net HP +14.0
    p2_ld7    22-0-21 flips +2 / -0, dHP/g -2.9 | P2 our 14.2 (worse), < 10 deg 12/43
    p2_regld7 7-0-0 on the first 7 cells (all base losses, +7 / -0); p2_a10 1-0-4 on 5; p2_ld7a10 / p2_nold not run.
  Reading: the pass-2 regulate law is the lever (no down-flip on the 20 base-won cells); the dive band / aim levers
  are weak (shorter band makes our pass-2 ATA worse). Probe stopped there (remaining p2_a10 / p2_ld7a10 / p2_nold /
  p2_regld7 jobs cancelled to free CPU; design data only).
  PICK (<= 2): p2_reg, p2_regld7 (ld7 gives ho_reg2 the 6.5-5 kft leg when we arrive from ABOVE = the real-scrim
  geometry; the sa1 D1 pool tests it). DEV launched 10:00 as registered 09:00 (D1 then D2, --workers 5).
- 11-24 10:40 P2 DEV D1 done (interim, not a verdict; D2 broad running): strong aimers sa1 x 8 fresh seeds, n 56 / tree:
    p2_reg    36-0-20 -> 45-0-11, dpts +0.482 opp-CI [+0.000, +1.018], dHP +10.8, flips +11 / -2, deckL 0 -> 0
    p2_regld7 36-0-20 -> 49-0-7,  dpts +0.696 opp-CI [+0.214, +1.179], dHP +17.4, flips +14 / -1, deckL 0 -> 0
  Down-flips: sa_06 s2533806751 red (both), sa_41 s1488091270 blue (p2_reg). Traced for diagnosis only (scratchpad p2dn/).
  Mechanism check (probe cell rf_18 s2427274878 red, L -> W 72 HP): at 3,650 ft both builds sit at ATA 4 deg in a -60 deg
  dive at a foe climbing +72; base ho_pure (stable) hands gun_track a lift vector off the error -> 11.5 deg 1 s later,
  pass 2 lost 56 HP / dealt 5; p2_reg ho_reg2 hands over at 4.7 deg -> kill at 30.7 s.
- 11-24 10:40 p2b probe restart: the 10:05 3-worker relaunch failed on PYTHONPATH (labacmi needs the repo root; 0 games
  lost, 18 of 74 done). Relaunched with scratchpad runjobs.sh. b2b seeds for a possible P2B DEV / GATE drawn before the
  probe read (newseeds salt 11243, first draws per energy cell): lab/_chk/p2b_dev_sa_seeds.txt (8, 2 per cell),
  p2b_dev_seeds.txt (4, 1 per cell), p2b_gate_seeds.txt (4), p2b_gate_sa2_seeds.txt (8).
- 11-24 10:40 combination builder lab/r2_tools/mk_combo.py: applies mk_lo / mk_p2 edits to os1f_xp19 and asserts each
  top-level selector child equals the single-edit tree that owns it (lo_* -> child 5 neutral_mode, p2_* -> child 4
  bfly_mode, p2b_* -> children 0-3 b2b_c0..c3; pdef_mode child 6 and the default nodes 7-23 untouched; overlapping
  edits refused). Test builds: my_agents/_sweep/finals/combo/cmb_a5_reg(.yaml), cmb_a5_reg_b.
- 11-24 10:40 SCAN2 pp done (patt + pdef, read with neu at the end); neu running.
- 11-24 10:52 P2 D1 down-flip diagnosis (scratchpad p2dn/, tl.py; diagnosis only, not a criterion):
  sa_06 s2533806751 red (both candidates): pass 1 lost 37 HP / dealt 0. Pass 2 at 24-28 s: ho_reg2 points us straight
  in (our ATA 13.8 -> 10.1, never < 10) while the foe holds 7.4-8.3 -> we take 48.7 HP and die at 28.4 s. Base stable
  law diverges (12.4 -> 18.8) and takes only 20 HP, then wins at 83 s. = committed straight-in head-on when out-aimed.
  sa_41 s1488091270 blue (p2_reg only): pass 2 at 22 s, HCA 143 (< 150, outside ho_pure): base flies approach_lead5
  (lead 0.5 regulate) -> gun_track at 7.0 deg, deals 44.7; ho_reg2 (inserted before it) -> 8.3 deg, deals 25.9.
  = ho_reg2 pre-empts a lead approach that was working.
  bfly_mode order (p2_reg): 12 ho_reg2 (HCA >= 120, 3-6.5 kft, pass 2+) > 13 ho_pure (HCA >= 150, stable) >
  14 headon_stable_low > 15 approach_lead5 (HCA >= 120, 3-5 kft) > ... > 18 level_descend (5-9 kft, foe 800 below).
  So ho_reg2 also replaces level_descend at 5-6.5 kft when head-on; p2_regld7 differs from p2_reg only at 6.5-7 kft
  and on non-head-on 5-7 kft legs (less diving).
- 11-24 11:02 LO GATE (b) PASS (lo_a5, held-out low band a13 6 + a15 6 x lo_gate_low 16, n 192): os1f_xp19 96-0-35-61X
  -> lo_a5 173-0-3-16X, dpts +1.203 opp-CI [+0.750, +1.641], dHP +51.7, flips +79 / -2, deckL 7 -> 0; cell-CI
  [+1.000, +1.422] lower > 0. Down: a13_lvl_2700_pure s1823438502 red W -> X, a15_hug_1700 s4230475027 red W -> L
  (timeout). (a) broad + (c) identity + (d) battery still running.
- 11-24 11:12 p2b_reg CLOSED before DEV (probe stopped at 18 + 22 jobs; design data): on the first 11 SCAN2 b2b non-win
  cells p2b_reg flips 1 (bb_07 s3299317329 L -> W), 4 cells end identical, the rest within a few HP. Cause, by
  construction: b2b_c* ho_pure is ALREADY the plain pure regulate law (no mode stable); stable is only ho_skip (HCA >= 150,
  3,950-4,800 ft, latched, inside 4,520 ft with ATA < 3.5 = aligned) and headon_stable_low. ho_reg2 inserted before
  ho_pure changes only headon_stable_low / approach_lead5 legs. The b2b pass-2 losses have another cause (open).
  Not registered for DEV; the p2b seed files stay unplayed.
- 11-24 11:14 P2 GATE base rows started speculatively (os1f_xp19 only; candidate rows wait for the DEV LEAD, no two
  writers per file): (b) lab/results/p2g_sa2.jsonl = lab/_chk/p2_sa2_opps.txt (sa2 4) x p2_gate_sa2_seeds (8) --both
  (n 64); then (a) lab/results/p2g_val.jsonl = lab/archetypes/p2val.txt (104) x p2_gate_seeds (2) --both (n 416).
  Candidate rows -> p2g_sa2_c / p2g_val_c.

## 11-24 11:48 PL - pass-2 LEAD approach, back_to_back + butterfly (DISCOVERY; registered before any PL game)
- Evidence (scratchpad p2bprobe/b2bpass_base.txt = league_scan passes of the 37 SCAN2 b2b probe cells, os1f_xp19):
  every b2b non-win = P1 won or even (our P1 ATA_min 0.1-6.0), then P2 at 25-40 s: we enter the window at 7.9-15.9 deg
  and our ATA_min EQUALS the entry value (no convergence in the window), the foe converges 2-8 deg (to 3.3-8.8):
  adv_04 11.9 -> 10.1 vs 14.4 -> 6.2 (-27 / +0); adv_05 10.7 -> 10.5 vs 7.7 -> 3.9 (-37 / 0); rf_08 12.3 -> 12.2 vs
  6.1 -> 4.4 (-83 / 0); rlf_11 15.6 -> 15.2 vs 10.1 -> 8.8 (-58 / 0); vreact_08 9.5 vs 10.2 -> 7.2 (-78 / +9).
  The strong foes fly a LEAD approach: rf_08 (mk_realfam ho=lead) ho_lead lead 0.7 s from 7,200 ft, gun_track from
  4,350 ft (pure + the same track window). DSL: track_rng_ft max 3,000 (docs/REFERENCE.md), so the fine-track window
  cannot start earlier; the approach law is what differs. Ours: b2b ho_pure = plain pure (HCA >= 150, 3-6.5 kft).
  bf: the P2 D1 down-flip sa_41 (approach_lead5, lead 0.5 -> 7.0 deg at the window vs ho_reg2 pure 8.3).
  Pure pursuit lags a rotating LOS (crossing pass-2 geometry); lead anticipates it. Earlier lead tests were PASS 1
  only (BFA bfa_l45 lead 0.25 at 4.5-3 kft: worse window vs lab near-mirror foes) -> materially different.
- Variants (mk_p2.py; mode subtrees only, pass 1 unchanged by the elapsed gate):
    p2b_l5 / p2b_l7 = b2b_c0..c3: twin of ho_pure (same HCA 150 / 3-6.5 kft / closing 600 conditions) with
      elapsed >= 22 s (b2b P1 windows end <= 20 s), pursuit lead, lead_time_s 0.5 / 0.7, inserted before ho_pure.
    p2_rl5 = p2_reg with ho_reg2 pursuit lead 0.5 (bf).
- DESIGN PROBE (design data only): b2b = the 37 p2bprobe cells (17 SCAN2 b2b non-wins + 20 random wins; base rows +
  ACMI exist) x {p2b_l5, p2b_l7}; bf = the 43 p2probe cells x p2_rl5 (base + p2_reg rows exist). Read: W-L, flips vs
  base, P2 window ATA us / foe, P2 HP. A b2b variant goes to its own DEV only with flips + >= 3 and flips - <= 1 on
  the 37 cells; p2_rl5 replaces p2_reg / p2_regld7 in a later step only through its own DEV + gate.
- 11-24 11:52 PL variants built (p2b_l5 / p2b_l7: top-level children 0-3 only; p2_rl5: child 4 only; doctrine unchanged); probe launched (117 jobs, 3 workers, scratchpad plprobe/).
- 11-24 12:12 SCAN2 COMPLETE (os1f_xp19, 1,040 games, 104 fresh generic opponents x 4 scenarios; lab/results/scan2_read.txt):
  2.154 pts lost per 16-game pairing (of 48) = 95.5 % of max; W 994 / 1,040 = 95.6 %.
    neu  207-0-1  0.058 | patt 102-0-2 0.115 | pdef 101-0-3 0.173 | bf 185-0-23 1.327 | b2b 399-1-16 0.481 (deckL 1)
  bf = 62 % of the generic loss (P2 line), b2b = 22 % (PL line); perch / neutral below the 0.25 follow-up bar (SCAN rule).
  Families: vreact 4.88 per pairing (patt / pdef losses at 0 / 100 HP), abt 3.00, rf 2.83, roll 2.25, bfadv 2.06.

## 11-24 12:30 FINAL - untouched final test (registered before any FINAL game; user 11-24 "separate training,
   validation, and untouched final tests")
- Pool lab/archetypes/fin.txt (104): SCAN2's 8 generators reseeded 26112421-28 (rf 24, bfadv 16, abt 8, roll 8,
  vreact 8, b2b 16, tt 12, rl 12), generated 12:25, never played by any tree. Seeds (newseeds salt 11244, SCAN2 rule):
  lab/_chk/fin_b2b_seeds.txt (4, one per energy cell), fin_neu_seeds (2), fin_bf_seeds (2), fin_pp_seeds (1).
- Trees: os1f_xp19 (incumbent) vs the FINAL candidate = the mk_combo.py union of every line that PASSES its own gate
  (now: lo_a5 if LO passes, + the P2 LEAD if P2 passes). Played ONCE, after the candidate is fixed; nothing changes
  after reading it.
- Games per tree (--fast): neutral x 2 (alternate), butterfly x 2 (alternate), back_to_back x 4 (alternate),
  perch_offense x 1 seed --both = 10 / opponent = 1,040 / tree -> lab/results/fin_{neu,bf,b2b,pp}.jsonl.
- Read lab/results/finals_scratch/finread.py CAND: pts lost per 16-game pairing (4 neu / 2 patt / 2 pdef / 4 bf /
  4 b2b) for both trees, W rate, per-scenario paired dpts / flips / dHP, pairing-weighted gain with an opponent
  bootstrap 95 % CI, every flip.
- Decision: the candidate is reported as the strongest validated build iff the pairing-weighted gain >= 0 AND no
  scenario loses more than 0.25 pts per pairing vs os1f_xp19. Else os1f_xp19 stays recommended and the failing
  scenario is reported. Adoption / upload = the user's call.
- 11-24 12:50 LO gate (a) runner restarted at --workers 8 (the base chain finished and freed 7 workers): stopped the
  4-worker lodg_broad_c league tree at 113 valid rows (league.py resumes by hash; one writer at a time). The original
  chain then went on to (d) battery (lab/results/batt_lo_a5.json). Same games, same rule.
- 11-24 12:50 FINAL base rows (os1f_xp19) started at BELOW-NORMAL CPU priority (scratchpad fin_base.cmd: b2b, bf,
  pp, neu -> lab/results/fin_*.jsonl, status lab/results/fin_base_status.txt); candidate rows will go to fin_*_c.jsonl.
- 11-24 12:55 LO GATE (c) PASS: lo_a5 identical to os1f_xp19 on all 216 identity cells (b2b 96, bf 48, perch attack 24, perch defence 48). (a) partial n 114: identical outcomes (112-0-2 both), dHP +0.0.
- 11-24 13:08 P2 DEV VERDICT (lab/results/p2d_score.txt, rules 09:00): LEAD = p2_regld7.
    p2_regld7 D1 sa n 56: 36-0-20 -> 49-0-7, +0.696 [+0.214, +1.179]; D2 broad n 208: 193-0-15 -> 201-0-7, +0.115
      [+0.014, +0.231], dHP +3.0; pooled n 264: 229-0-35 -> 250-0-14, dpts +0.239 opp-CI [+0.115, +0.696], dHP +6.0,
      flips +25 / -4, deckL 0 -> 0. QUALIFY.
    p2_reg    pooled 229-0-35 -> 245-0-19, +0.182 [+0.101, +0.482], dHP +3.7, flips +22 / -6. QUALIFY.
  Down-flips (p2_regld7): sa_06 s2533806751, roll_06 s764500742, vreact_03 s764500742, vreact_08 s2360185804.
  GATE (a)-(d) on p2_regld7 launched (candidate rows p2g_sa2_c, p2g_val_c, p2g_id_c on lab/_chk/p2_id_cells.txt,
  battery batt_p2_regld7).
- 11-24 13:09 LO GATE (d) PASS: lab battery lo_a5 120 / 120 (= os1f_xp19 120; no game differs in result or HP). LO gate: (b) (c) (d) PASS, (a) broad running (8 workers).
- 11-24 13:14 PL PROBE READ (design data; scratchpad plprobe/, base rows p2bprobe/res*.txt + p2probe/res*.txt):
    b2b 37 cells: p2b_l5 flips +2 / -0, 28 identical, dHP/g +3.0 | p2b_l7 +3 / -0, 28 identical, dHP/g +5.1
      (up: abt_06 s619047872, vreact_01 s3299317329, vreact_04 s619047872)
    bf 43 cells: p2_rl5 +16 / -0, 18 identical, dHP/g +17.4 (p2_reg +15 / -0, +15.7)
  Trace (adv_05 s619047872): ho_lead2 fires 28.5-29.5 s only (1.5 s); the b2b pass-2 approach is mostly the
  turn-around (b2b_turn_down until ATA < 45, then press_always); turn-around rates are equal (14.5 vs 15 deg/s),
  the foe out-converges us in the last 2 s (23 -> 5 vs 24 -> 10.5). G law: commanded G ~ aim-point angle /
  g_full_ata (floor 20) -> at small ATA pure pursuit pulls little; a lead aim point keeps the error larger.
  Rule (11:48): p2b_l7 meets the bar (+3 >= 3, -0 <= 1) -> P2B DEV (registered now). p2b_l5 does not. p2_rl5 stays a
  follow-up (needs its own DEV + gate; the P2 gate runs on p2_regld7).
  Note: the closed p2b_reg finished 22 cells at +3 / -0 (rows existed in p2bprobe/res_r.txt); it stays closed (the
  11:12 decision; p2b_l7 is the same-scope successor).
- 11-24 13:14 P2B DEV (p2b_l7 vs os1f_xp19; registered before any P2B dev game; --fast, sides alternate; run at
  BELOW-NORMAL priority after the LO / P2 gates):
    D1 strong aimers lab/_chk/sa1_pool.txt (7) x lab/_chk/p2b_dev_sa_seeds.txt (8, 2 per energy cell) -> n 56 / tree,
       lab/results/p2bd_sa.jsonl
    D2 broad lab/archetypes/scan2.txt (104) x lab/_chk/p2b_dev_seeds.txt (4, 1 per cell) -> n 416 / tree,
       lab/results/p2bd_broad.jsonl
    QUALIFY iff pooled dpts > 0, flips + > flips -, dHP >= 0, deckL <= base + 1, AND D1 dpts >= 0
    (lab/results/finals_scratch/p2bscore.py dev p2b_l7).
  GATE (p2bscore.py gate): (a) lab/archetypes/p2val.txt x lab/_chk/p2b_gate_seeds.txt (4, 1 per cell), sides
  alternate, n 416: dpts >= 0, opp-CI lower > -0.03, dHP >= 0; (b) lab/_chk/p2_sa2_opps.txt x
  lab/_chk/p2b_gate_sa2_seeds.txt (8) --both, n 64: dpts >= -0.05; (c) identity on the non-b2b cells of
  lab/_chk/lo_id_cells.txt (120); (d) lab battery >= 117. PASS -> joins the combination as the b2b part.
- 11-24 13:18 P2 DEV broad down-flip traces (scratchpad p2dn2/, b2bpass.py; diagnosis only): all three are later-pass
  divergences, not a pass-2 failure. vreact_08 s2360185804 blue: P2 better (+54.6 vs +50.5 dealt), P4 at 49.7 s we
  enter 12.0 vs base 8.8 and miss the last 4.8 HP (base W at 18.8 HP, cand L with the foe at 0.7). vreact_03
  s764500742 red: P2 entry better (12.0 vs 17.1, still > 10 = no damage), then a different fight: P3 / P4 lost at
  33 deg vs foe 0.5-5.5 (base W at 105 s, 100 HP). roll_06 s764500742 red: identical to P3 (38 s), then different
  long fights (base W 181.8 s, cand L 85.9 s). Up-flips are pass-2 kills at 25-35 s (probe / D1 traces).
- 11-24 13:55 RELAUNCH: all lab jobs had died with the old session at ~13:41 (no python running at 13:51). Resumed by
  hash through lab/r2_tools/detach.ps1 (survives session end): chain305 LO gate (a) lodg_broad_c (359 / 664 done, 3 w),
  chain306 P2 gate (a) base p2g_val (309 / 416, 2 w), chain307 P2 candidate chain p2g_val_c (95 / 416) -> p2g_id_c ->
  batt_p2_regld7 (3 w), chain308 FINAL base rows os1f_xp19 (fin_*.jsonl, BELOW-NORMAL, 4 w). Same args, same rules.
  P2B DEV (p2bd.cmd) not started yet (queued behind the gates).

## 11-24 14:20 PD (perch defence vs following attackers; standing loop order; registered before any PD game)
- Real evidence (scrims 11-24 13:07-13:17, os1f_xp19 vs GH_StR's NEW perch tree; lab/results/real/scrim_1124.jsonl):
  perch 1-0-3 (11-23 GH 3-0-1). Defence s4103 L 59.9 s, s3138 L 64.0 s, foe 100 HP: we porpoise (def_break_lag aim
  -2,000 / press_always dives -> deck_guard pull-out at 2-3 kft -> zoom to 213-260 kt -> dive again); the attacker
  follows in the vertical and shoots during the pull-out (foe ATA 9-17 deg, 1.5-2 kft); 85-90 % of the damage in
  recover_hard_deck; first hits 41.7 s / 60.0 s (20 deg WEZ opening). Attack s3138 L 227 s: rd_gun follow-down to
  1.3 kft at 535 kt, defender reverses in the pull-out, then a 190 s low vertical fight (report only).
  Butterfly 1-3 tick-identical to 11-22 (both trees unchanged); neutral 4-0. Real os1f_xp19 pdef total 2-4.
- Lab proxies (traces scratchpad pdl/): PDA1 os1p19 (= os1f_xp19 pdef) 31 L / 128, mostly 61-80 s with the attacker
  at 100 HP; SCAN2 pdef L adv_04 / adv_12 / vreact_07: same yo-yo at 5-11 kft without the deck (zoom to 180-230 kt,
  level_descend nose-over, press_always dive at a foe whose nose is on us).
- Variants lab/r2_tools/mk_pd.py (pdef_mode only, asserted): pd_a5 (deck_guard gentle aim 1,500 -> 500), pd_a5s20
  (+ steep aim 4,000 -> 2,000), pd_pa10 (press_always aim 0 -> -1,000), pd_ga35 (press_always g_full_ata 20 -> 35),
  pd_sg23 (stall_guard 190 -> 230 kcas), pd_ld10 (level_descend aim -2,000 -> -1,000).
- PROBE (design data, chain309): os1f_xp19 + 6 variants on lab/_chk/pd_probe_cells.txt = all 34 os1f_xp19 pdef
  non-W cells of PDA1 + SCAN2 + 22 W controls -> lab/results/pdp_probe.jsonl. QUALIFY for PD DEV iff
  (L-cell flips to W) - (W-control flips to non-W) >= 5 AND W-control flips <= 2. DEV / GATE rules registered
  before any DEV game (fresh mutants + broad attackers; held-out gate; identity; battery).
- 11-24 14:31 PD DEV / GATE registered (before any DEV game; probe rows unread). Pools: lab/archetypes/pda2 + pda3 =
  mutate.py --parents lab/_chk/pda1_parents.txt --per 4 --genes 3 --seed 26112431 / 26112432 (64 new kids each; PDA1
  parents = 16 hardest attackers for os1p19). Seeds newseeds salt 11245 (dev) / 11246 (gate), cells written by
  scratchpad pdcells.py; we red (defence), --fast.
  DEV lab/_chk/pd_dev_cells.txt (168): D1 pda2 kid x 1 seed (64), D2 lab/archetypes/p2val.txt x 1 seed (104, never
    played in perch) -> lab/results/pdd.jsonl, os1f_xp19 + at most the 2 best probe qualifiers (probe net, then fewer
    W-control flips). QUALIFY iff pooled dpts > 0, flips + > flips -, dHP >= 0, deckL <= base + 1, AND D2 dpts >= -0.03.
  GATE (lead only): (a) lab/_chk/pd_gate_a.txt = vbroad7 (166) x 2 seeds (332): dpts >= 0, opp-CI lower > -0.03,
    dHP >= 0, deckL <= base + 2; (b) lab/_chk/pd_gate_b.txt = pda3 x 1 seed (64): dpts >= 0; (c) identity on the
    non-pdef cells of lab/_chk/lo_id_cells.txt (168): all identical; (d) lab battery >= 117. PASS -> joins the
    combination as the pdef part (FINAL pdef rows = that tree's perch --both red rows; other modes unchanged by
    construction).
- 11-24 14:46 P2 GATE (a) PASS: p2_regld7 vs os1f_xp19 on p2val x p2_gate_seeds --both n 416: 384-1-31 -> 396-1-19,
  dpts +0.087 opp-CI [+0.002, +0.173], dHP +3.1, flips +22 / -10, deckL 1 -> 0. (b) PASS: sa2 n 64 34-0-30 -> 40-0-24,
  +0.281 [-0.328, +0.984], dHP +8.0, flips +14 / -8. (c) identity + (d) battery running (chain307).
- 11-24 15:49 P2 GATE (c) PASS: p2_regld7 identical to os1f_xp19 on all 168 non-butterfly cells of lab/_chk/p2_id_cells.txt.
  (d) battery running (chain307).
- 11-24 15:49 PD PROBE partial (design data; 4 of 6 variants complete, pd_sg23 / pd_ld10 still running):
    pd_a5 +1 / -0, pd_a5s20 +1 / -0, pd_ga35 (43 of 56) +1 / -0 -> no lever (deck guard rarely decides the lab losses).
    pd_pa10 L-cells +31 of 34, W-controls -3 of 22 (mx_46 s1330441001, mx_13 s1763254534, roll_08 s1448150826),
      net +28, dHP/g +83.1 -> QUALIFY False (W-control flips 3 > 2). Rule kept: pd_pa10 does NOT go to DEV.
  Traces (scratchpad pdl/trace_pa10.txt, labacmi + realtrace): the up-flips come while the attacker is ABOVE us
  (mx_32: foe 400-2,000 ft above for the whole press phase; aiming under him = no zoom, fast low fight, no damage).
  The W -> L come when the foe is level / below: roll_08 30 s foe 500 ft below at 2.9 kft -> aim 1,000 under him ->
  512 fps sink -> deck_guard too late -> hard_deck 35.7 s; mx_13 32-36 s foe 700-840 ft below -> 570 fps dive into
  his nose (foe ATA 5.9 deg, 1.7 kft) -> 64 -> 18 HP.
## 11-24 15:49 PD2 - conditional press-low twins (design from the PD probe traces; registered before any PD2 game)
- Variants (lab/r2_tools/mk_pd.py, pdef_mode only, asserted; relative-altitude condition, no absolute threshold):
    pd_pa10fa: new sequence before press_always: foe_above (min_ft 500) -> pure, g_burst 1.0, g_full_ata 20, aim
      -1,000 ft (press_low); else press_always unchanged (aim 0). = "do not chase a foe that is above; press a foe
      that is level or below at his altitude".
    pd_pa5: press_always aim 0 -> -500 ft (half dose, unconditional).
- PROBE (design data, chain312, starts after lodg_broad_c.done): the 2 twins on the same 56 cells of
  lab/_chk/pd_probe_cells.txt -> lab/results/pdp2_probe.jsonl (base rows = os1f_xp19 rows of pdp_probe.jsonl; same
  cells were used to design the twins, so the probe only screens; DEV / GATE cells stay unseen). Same QUALIFY rule:
  net >= 5 AND W-control flips <= 2. DEV takes at most the 2 best qualifiers of PD + PD2 (probe net, then fewer
  W-control flips), DEV / GATE rules unchanged (14:31).
- 11-24 16:00 LO GATE (a) PASS -> LO lo_a5 PASSES (a)-(d): (a) vbroad7 x lo_gate_broad4 n 664: 654-0-10 -> 655-0-9,
  dpts +0.005 opp-CI [+0.000, +0.014], dHP +0.0, flips +1 / -0, deckL 0 -> 0; (b) low n 192 96-0-35-61X ->
  173-0-3-16X, +1.203 [+0.750, +1.641], dHP +51.7, flips +79 / -2, deckL 7 -> 0; (c) 216 / 216 identical; (d) 120 / 120.
- 11-24 16:00 P2 GATE (d) PASS -> P2 p2_regld7 PASSES (a)-(d): lab battery 120 / 120 (40-0-0, avg dHP +88.4, kill wins
  38; = os1f_xp19 120, no W -> L).
- 11-24 16:00 FINAL CANDIDATE FIXED (rule 12:30): cmb1_a5rl7 = os1f_xp19 + lo_a5 (neutral_mode) + p2_regld7 (bfly_mode),
  my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml (built 13:21 by mk_combo.py). Checked against the GATED files
  (scratchpad cmbchk.py): child 4 = p2/p2_regld7.yaml, child 5 = lo/lo_a5.yaml, every other child + doctrine =
  os1f_xp19. lab/results/fin_cand.txt written; chain310 launched (detached, 4 workers): candidate rows in the order
  bf, neu (the changed modes), then b2b, pp (identical by construction, gate (c) identity already 216 + 168 cells).
  Base rows chain308 (b2b 331 / 416 at 16:00, then bf, pp, neu). Read with finread.py when both trees are complete.
- 11-24 16:11 P2B DEV launched as registered (13:14): chain311 (detached, 3 workers, starts when the PD probe runner
  ends) -> lab/results/p2bd_sa.jsonl, p2bd_broad.jsonl; score p2bscore.py dev p2b_l7.
- 11-24 16:11 PD DEV / GATE runners staged (no game yet): chain313 (DEV, reads lab/results/pd_dev_cands.txt),
  chain314 (GATE on lab/results/pd_lead.txt: (a) pdg_a, (b) pdg_b, (c) pdg_id_c on lab/_chk/pd_id_cells.txt = the
  168 non-pdef cells of lo_id_cells.txt, (d) battery); scorer lab/results/finals_scratch/pdscore.py (rules 14:31).
- 11-24 16:38 PD + PD2 PROBE READ (design data, lab/results/finals_scratch/pdprobe.py on pdp_probe + pdp2_probe; 34 L
  cells / 22 W controls, rule net >= 5 AND W-control flips <= 2):
    pd_pa5    +34 / -1 (mx_13 s1763254534 W -> L 79.1 s)  net +33, dHP/g +100.9  QUALIFY
    pd_pa10fa +32 / -1 (mx_13 s1763254534 W -> L 61.9 s)  net +31, dHP/g  +92.0  QUALIFY
    pd_pa10   +31 / -3                                    net +28, dHP/g  +83.1  no (W-control flips 3)
    pd_sg23   +12 / -0  net +12, dHP/g +30.1  QUALIFY | pd_ld10 +10 / -0 net +10, +17.4 QUALIFY
    pd_a5 / pd_a5s20 / pd_ga35 +1 / -0  no
  Caution: the 34 L cells come from attackers SELECTED against os1f_xp19 (PDA1 adversarial mutants), so any change
  to the pressing geometry can break them; the DEV (fresh pda2 kids + 104 broad attackers never played in perch) and
  the GATE (166 broad vbroad7 + pda3) decide, not the probe.
  DEV candidates (2 best by net, then fewer W-control flips): pd_pa5, pd_pa10fa -> lab/results/pd_dev_cands.txt;
  chain313 launched (detached, 3 workers) -> lab/results/pdd.jsonl; score pdscore.py dev pd_pa5 pd_pa10fa.
- 11-24 16:49 REAL RE-MINING (lab/results/real/scrim_1124.jsonl = 11-23 / 11-24 scrims, 56 unique games; scratchpad
  realsum.py / realbf.py; evidence only, no tree change): neutral 22-0-1 (W our HP 88-97), perch attack 5-0-1, perch
  defence 2-0-4, back_to_back 4-0-0 but every W at 22-31 HP (close: pass 1 trades 60-90 HP each way), BUTTERFLY 3-0-13
  (red 0-8; W at 19.5 HP; foes WhoAmI, Wild_Turkey, The_Chase, GH_StR). Every butterfly loss = pass 1 even (we deal
  51-62, take 52-70), pass 2 at 25-30 s lost: our entry ATA 9-24 deg vs foe 4-10 -> we deal 0 (< 10 deg tier before
  60 s), take 24-43. Same shape in real b2b vs Wild_Turkey 11-19 (1-3: P2 our 10-31 deg vs foe 0-13) while vs GH_StR
  we win P2 (ours 0.7-9.4 vs 12-19). => pass-2 aim is the dominant real lever in the two 4-game scenarios: P2
  (bf, in cmb1_a5rl7) and P2B (b2b, DEV running) are the right lines; FINAL bf / b2b rows measure them on unseen foes.
- 11-24 17:31 FINAL base runner reordered (no result read): stopped chain308 during perch (fin_pp 138 / 208 valid rows
  kept; league.py resumes by hash) and started chain308b (detached, 5 workers): base neutral FIRST, then the rest of
  perch --both. Same games / args (fin.txt x fin_<x>_seeds.txt, --fast, os1f_xp19); only the order changes, because
  the candidate differs from os1f_xp19 only in neutral + butterfly and base neutral was last in the queue.
- 11-24 18:32 REBOOT: the machine restarted at 18:20:41 (LastBootUpTime); every lab job died at 18:19:5x (no game read
  in between). Power overlay still Best performance on AC. Relaunched (detach.ps1, resume by hash, same args):
  chain308b FINAL base (neu 195 / 208, then pp 138 / 208), chain313 PD DEV (pdd 234 / 504), chain311 P2B DEV (D2
  p2bd_broad 326 / 832), chain310b FINAL candidate b2b (164 / 416) + pp at BELOW-NORMAL (identical to os1f_xp19 by
  construction; they fill idle CPU only). The FINAL decision rows (neu + bf, the two modes cmb1_a5rl7 changes) are read
  first; the b2b / pp candidate rows are read when they land (nothing about the candidate changes in between).
- 11-24 18:42 STAGE DAEMON (lab/r2_tools/chain315.ps1, detached; executes the registered rules only, log
  lab/results/daemon315.log): FINAL prelim read (neu + bf) -> fin_read_cmb1_prelim.txt; PD DEV score (pdscore.py dev,
  pdd_score.txt) -> DEV LEAD -> pd_lead.txt + chain314 PD GATE -> gatecheck.py pd (pdg_verdict.txt, (a)-(d) as 14:31);
  P2B DEV score (p2bscore.py dev, p2bd_score.txt) -> DEV LEAD -> p2b_lead.txt + chain316 P2B GATE ((a) p2val x
  p2b_gate_seeds b2b n 416, (b) p2_sa2_opps x p2b_gate_sa2_seeds --both n 64, (c) lab/_chk/p2b_id_cells.txt = 120
  non-b2b cells of lo_id_cells, (d) battery; gatecheck.py p2b -> p2bg_verdict.txt, rules as 13:14); a gate PASS ->
  chain317 = that lead's rows of its own scenario on the untouched FINAL pool (pd: fin.txt x fin_pp_seeds perch
  --side red -> fin_pdef_pd.jsonl = the same games as the red half of --both; p2b: fin.txt x fin_b2b_seeds b2b ->
  fin_b2b_p2b.jsonl); full cmb1 read -> fin_read_cmb1.txt; combined read finread.py cmb1_a5rl7 --part pdef=LEAD
  --part b2b=LEAD (only the passed parts) -> fin_read_combo.txt. Composition rule = 12:30 / 14:31 / 13:14 (each part
  replaces the rows of its own scenario; other scenarios unchanged by construction). Same decision rule as 12:30:
  gain >= 0 AND no scenario worse than -0.25 pts / pairing vs os1f_xp19. Adoption / upload = the user's call.
- 11-24 18:44 FINAL READ (decision rows; lab/results/fin_read_cmb1_prelim.txt, finread.py, rule 12:30): cmb1_a5rl7 vs
  os1f_xp19 on the untouched FINAL pool (104 opponents never played), 587 paired rows:
    neu n 208: 208-0-0 -> 207-0-1, dpts/g -0.014, flips +0 / -1 (bb_14 s989896601 blue W 93.6 -> L 124.4), dHP +0.3,
      lost / pairing 0.000 -> 0.058
    bf  n 208: 183-2-22-1X -> 191-0-15-2X, dpts/g +0.106, flips +17 / -9, dHP +2.6, lost / pairing 1.404 -> 0.981
      (15 of 17 up-flips = pass-2 kills at 25-34 s; down-flips end 25-300 s, incl. rlf_11 s3862175811 red W 227.3 ->
      X 300 no contact)
    b2b n 171 of 416 so far: identical (167-0-4 both; identical by construction)
    pts lost per 16-game pairing 1.685 -> 1.319, GAIN +0.365, opponent-bootstrap 95 % CI [-0.212, +1.000];
    W rate 95.1 % -> 96.3 %.
  RULE: gain +0.365 >= 0 AND no scenario worse than -0.25 pts / pairing (neu -0.058, bf +0.423, b2b 0) -> cmb1_a5rl7 =
  STRONGEST VALIDATED BUILD (perch + rest of b2b candidate rows still to land; identical to os1f_xp19 by construction,
  the full read fin_read_cmb1.txt confirms). The CI includes 0: the FINAL supports "no regression + likely bf gain",
  the size is uncertain (+0.42 bf pts / pairing point estimate). Adoption / upload = the user's call.
- 11-24 18:48 FINAL flip diagnosis (labacmi replays reproduce both rows tick-exact; scratchpad fdiag/; report only, no
  design from FINAL cells):
    neu bb_14 s989896601 blue (W 93.6 -> L 124.4): identical to 51 s; lo_a5's deck recovery (aim 500 vs 1,500 ft)
      pulls out ~100 ft lower, at 60 s one_circle_slow instead of press_always -> we gain a tail position (ATA 3-7,
      foe ATA 170) at 63-99 s but chase at the 375 kt cap while the foe extends to 550 kt (range 3.6 -> 10 kft, no
      shot), he reverses, the 111 s / 114 s head-on trades are even (-35 / -30, -53 / -40) and he kills us at 124 s.
      = generic weakness W1 (speed-capped pure-pursuit tail chase of an extending foe), present in both trees.
    bf rlf_11 s3862175811 red (W 227.3 -> X 300 no contact): identical to 18 s; level_descend (p2_ld7 band) climbs
      ~250 ft higher at 24 s; then both trees fly the same 30 s press_always dive / zoom / stall_guard cycle at
      150-320 kt, 14-23 kft (foe passive, its ATA 55-155); base gets 17-21 deg gun_track / rd_gun shots after
      60 s / 180 s, the candidate never gets under 30 deg -> no contact. = generic weakness W2 (low-energy vertical
      stalemate), present in both trees; rare (bf X: FINAL base 1 / cand 2 of 208; P2 val + sa2 + dev 0 of 744).
  Lab loss modes of the live components (scratchpad lossmodes.py): bf p2_regld7 744 g non-W 58 (7.8 %; base 97 =
  13.0 %): 38 end < 40 s (passes 1-2), 6 at 40-60 s, 12 after 60 s; b2b os1f_xp19 832 g non-W 32 (3.8 %): 11 < 40 s,
  5 hard_deck < 40 s (low energy cell), 15 after 40 s. => pass 1-2 head-on aim remains the main lab + real bf / b2b
  loss source (P2 / P2B lines); W1 / W2 noted as vulnerabilities, not opened as lines (rare; no time for a full cycle
  plus a fresh FINAL pool before the 11-25 close).
- 11-24 19:24 PD DEV VERDICT (lab/results/pdd_score.txt, rules 14:31): NONE QUALIFIES -> os1f_xp19 pdef stays, PD closed
  for this cycle (no gate run).
    pd_pa5    D1 pda2 n 64: 50-0-14 -> 57-0-7, +0.328 [-0.047, +0.703], flips +12 / -5 | D2 p2val n 104: 103-0-1 ->
      100-0-4, -0.087 [-0.231, +0.029], dHP -4.3 | pooled +0.071, flips +13 / -9, deckL 0 -> 2 -> FAIL (D2 < -0.03,
      deckL 2 > 0 + 1)
    pd_pa10fa D1 61-0-3 (+0.516 [+0.188, +0.844]) | D2 97-0-7, -0.173 [-0.346, -0.029], dHP -10.5 | pooled +0.089,
      flips +14 / -9, deckL 0 -> 2 -> FAIL
  Reading: pressing under the attacker beats the adversarial vertical followers (pda2 = mutants of the 16 hardest
  PDA1 attackers) but breaks long defensive wins vs broad attackers (base W at 234-259 s -> cand L at 22-87 s, 2 deck
  crashes); the foe_above condition made it worse. Exactly the overfit the D2 clause guards against. Real perch
  defence vs vertical followers (GH_StR 0-3, Wild_Turkey 0-1 in the 11-23 / 24 scrims) stays an OPEN vulnerability.
- 11-24 19:27 P2B GATE split (no game read; same games / rule as 13:14): chain319 (started now on idle CPU, 3 workers)
  plays the os1f_xp19 BASE rows of gate (a) / (b) into lab/results/p2bg_val.jsonl / p2bg_sa2.jsonl before the DEV
  verdict; chain316 (only if P2B DEV gives a lead) now plays the LEAD rows into p2bg_val_c.jsonl / p2bg_sa2_c.jsonl
  (one writer per file; p2bscore.py gate merges both) and writes "Gd exit" only after chain319's "Bb exit".
  PD trace (diagnosis, scratchpad fdiag/pd_rf11_trace.txt): vs broad attacker rf_11 both trees are in the same low
  defensive spiral (2-5 kft, attacker 1.5-3 kft behind at ATA 15-45 deg) and both are hit when the 20 deg cone opens
  at 60-66 s; os1f_xp19 survives at 41 HP and wins at 234 s, pd_pa5 (more def_break_lag / deck recovery time) dies at
  65.9 s. Vulnerability V-pdef: a patient attacker that holds 15-25 deg at 1.5-3 kft until 60 s gets the shots.
- 11-24 19:43 P2B DEV VERDICT (lab/results/p2bd_score.txt): p2b_l7 IDENTICAL to os1f_xp19 - D1 sa n 56 48-0-8 both,
  D2 broad n 416 409-0-7 both, flips +0 / -0, dHP +0.1, deckL 1 -> 1. QUALIFY False (dpts +0.000 not > 0).
  = the b2b pass-2 lead twin almost never fires on fresh seeds (probe trace: 1.5 s). P2B CLOSED; no b2b part joins
  the FINAL candidate (stays cmb1_a5rl7 = lo_a5 + p2_regld7). chain319 (P2B gate base rows) stopped at p2bg_val
  79 / 416 (rows kept, unused); chain316 never started.

## 11-24 19:53 P3 - butterfly pass-2 approach plateau on top of p2_regld7 (standing loop order; registered before
   any P3 game; cells + sa3 drawn just before this entry, no P3 game played)
- Evidence (scratchpad bfx_scan.jsonl = p2_regld7 vs sa1 D1 + sa2 gate (b) non-wins + 12 W controls, 43 cells;
  scratchpad p2geo.py; design data): pass 2 (first pass >= 18 s) median entry ATA us 11.8 vs foe 9.1 in the 31 L,
  9.6 vs 15.4 in the 12 W (before 60 s only < 10 deg deals damage). L groups: (A) foe >= 500 ft above, 9 L (sa_31 6,
  sa_01 2, sa_37 1; W 3): our entry 10.3-12.9, sa_31 min 10.2-10.9 = just over the 10 deg cut, foe 5-10;
  (B) we above AND 50-110 kt faster, pass 2 late (31-36 s), our ATA 14-24 vs 5-7 (late turn-around; sa_26 3,
  sa_09 2, sa_38 1); (C) level, same speed; (D) pass 1 decided. Law (11-18 / BFB notes): regulate G = 9 g x
  aim-point angle / g_full_ata_deg (floor 20) -> the steady error grows with the G needed; climbing onto a foe above
  needs ~+1 g (~+2 deg); the stable law pulls elevation faster (BFB: 17 vs 10 deg/s). Group B has no lever here.
- Variants (lab/r2_tools/mk_p2.py, bfly_mode child 4 only, on p2_regld7, load_policy OK, doctrine unchanged):
  p3_ab2 = twin of ho_reg2 right before it + foe_above 500, aim_above_ft +200 (bias against the climb plateau);
  p3_st  = the same twin flying mode stable (the os1f_xp19 head-on law, only when the foe is above);
  p3_rl5 = ho_reg2 pursuit lead 0.5 (= p2_rl5 on the ld7 band; PL probe 13:14 p2_rl5 +16 / -0 vs p2_reg +15 / -0).
- DESIGN PROBE (spent cells, design data only): scratchpad bfx_cells.txt (43) + p3probe/broad_cells.txt (47 = all 7
  non-W + 40 random W of p2_regld7 in p2d_broad, Random(112420)); labwin.py full games; trees p2_regld7 (base rows
  replayed by labwin) + the 3 variants. Read: flips vs the base, pass-2 window ATA / net. To DEV iff BFX flips+ >= 4
  AND flips- <= 1 AND broad flips- <= 1 AND broad mean end-HP-diff change >= -1.0. At most one goes on: most net BFX
  flips, tie -> broad end HP. None -> P3 closed, reported.
- DEV (fresh; lab/results/finals_scratch/p3_cells.py, newseeds salt 11247): D1 lab/_chk/p3_dev_sa.txt (sa1 pool 7 x 8,
  n 56), D2 lab/_chk/p3_dev_broad.txt (scan2 104 x 2 shared seeds, one per side, n 208); league.py --fast, base
  p2_regld7 (= the FINAL candidate's bf part). QUALIFY iff pooled dpts > 0, flips+ > flips-, dHP >= 0,
  deckL <= base + 1, D1 dpts >= 0, D2 dpts >= -0.03.
- GATE: (a) lab/_chk/p3_gate_a.txt (p2val 104 x 2 fresh, n 208): dpts >= 0, opp-CI lower > -0.03, dHP >= 0;
  (b) held-out strong aimers sa3 = mk_aimfam.py --seed 20261125 --n 48 (lab/archetypes/sa3, generated 19:52): pool
  by the SA1 rule (a)+(b) on p2_regld7 S1 rows (lab/_chk/sa3_s1.txt, 25 s, labwin) before any candidate game on sa3;
  then pool x sa3_gate cells (8 each), full games: dpts >= -0.02; (c) identity: LEAD == p2_regld7 on
  lab/_chk/p2_id_cells.txt (168 non-bf cells, base rows lab/results/p2g_id_c.jsonl); (d) lab battery >= 117.
- FINAL part (second look at lab/archetypes/fin.txt, reported as such): LEAD on fin.txt x fin_bf_seeds (n 208) replaces
  the candidate's bf rows (finread.py --part bf=LEAD). The P3 combination (cmb1_a5rl7 with LEAD as child 4) is
  reported as the stronger build iff (a)-(d) PASS AND its FINAL bf part >= cmb1_a5rl7's bf (paired dpts >= 0).
  Else cmb1_a5rl7 stays. Adoption / upload = the user's call.

## 11-24 20:04 P4 - butterfly post-pass-1 turn-around when the foe goes down (standing loop order; registered before
   any P4 game except the diagnostic traces named below)
- Evidence (scratchpad p3diag/, labacmi + tl.py, p2_regld7, design data): group B of the P3 entry. In 5 traces
  (L: sa_26 s237648101 / s3719329282 blue, sa_38 s1638116380 blue, sa_09 s2093381535 blue; W: sa_38 s2533806751 red,
  sa_41 s1638116380 blue) the foe split-S's after the pass-1 merge (pitch -55..-84 deg). In the L games we pull
  pure vertical UP (press_always / one_circle_slow / bf_turnin, pitch +62..+77, HCA stays 150-175, +3.3..+4.4 kft,
  208-260 kcas over the top), the diving foe's nose comes around first (ATA 80 vs our 107 at 20 s, s237648101) and
  pass 2 opens at our 20.7 deg vs 7.0 -> we die. In the W games our pull is shallower / oblique (pitch <= +40,
  HCA 148 -> 56 and 152 -> 27 within 4 s), we stay at 290-360 kcas and enter pass 2 at 3.6 / 1.2 deg.
  Pure pursuit at ATA ~150 (foe behind-below) pulls up although nose-down is the shorter way (L2 law; no own-pitch
  condition in the DSL). This also breaks the agent rule "no big climbs".
- Variants (mk_p2.py p4_split, bfly_mode child 4 only, on p2_regld7, load_policy OK): one node right before
  bf_turnin: elapsed >= 10 AND NOT elapsed >= 20 AND nose_far 100 AND foe_below 300 ->
  p4_sd = pure, g_burst 1, g_full 20, aim_above_ft -3000 (aim well below the foe = nose-low follow);
  p4_ld = lead, lead_time_s 2.0, g_burst 1, g_full 20, aim 0 (lead point along the foe's dive).
  Before pass 1 the node cannot fire on a head-on approach (nose_far 100 false); deck / stall guards stay first.
- DESIGN PROBE: the P3 probe cells and tools (scratchpad bfx_cells.txt 43 + p3probe/broad_cells.txt 47, labwin, base
  rows p2_regld7 shared with P3), same rule: to DEV iff BFX flips+ >= 4 AND flips- <= 1 AND broad flips- <= 1 AND
  broad dEnd >= -1.0; at most one P4 variant (most net BFX flips).
- DEV / GATE / FINAL part: the P3 rules and cells (lab/_chk/p3_*, sa3). If a P3 lead and a P4 lead both qualify in
  DEV, only the one with the higher DEV pooled dpts goes to the GATE (no untested combination).
- Diagnostic traces (not criteria, disclosed): p4_sd and p4_ld vs sa_38 s1638116380 blue, played next to check that
  the node turns the split nose-low at all.
- 11-24 20:06 FINAL FULL READ (lab/results/fin_read_cmb1.txt, 1,040 / 1,040 paired rows; rule 12:30): cmb1_a5rl7 vs
  os1f_xp19: neu 208-0-0 -> 207-0-1 (-0.014 / g) | patt 103-0-1 = | pdef 101-0-3 = | bf 183-2-22-1X -> 191-0-15-2X
  (+0.106 / g, flips +17 / -9, dHP +2.6) | b2b 401-0-15 = (patt / pdef / b2b identical row for row, as built).
  Pts lost per 16-game pairing 2.067 -> 1.702 (gain +0.365, opp-bootstrap 95 % CI [-0.212, +1.000]); W 95.8 -> 96.4 %.
  DECISION: gain >= 0 and no scenario below -0.25 / pairing -> cmb1_a5rl7 = STRONGEST VALIDATED BUILD
  (my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml; adoption / upload = the user's call). Lab battery
  (lab/results/batt_cmb1_a5rl7.json): 120 / 120, 40-0-0, avg HP diff +88.44 (38 games identical to os1f_xp19, 2 neutral
  games differ in time only). Daemon chain315 done 20:02 (no PD / P2B part passed).

## 11-24 20:16 P3 / P4 PROBE (BFX set read; broad set still playing) + P4b registration (before any P4b game)
- BFX 43 cells, labwin, vs p2_regld7 base rows (base labwin tags == league rows 43 / 43):
    p3_ab2 +2 / -1, dEnd +6.66 (P2 changed 14: our ATA 11.0 -> 9.8, net -13.2 -> +4.3)  -> fails BFX bar
    p3_st  +8 / -1, dEnd +12.83 (P2 changed 15: our ATA 10.9 -> 25.4, net -16.5 -> -19.8; wins come later, 86-253 s
           = the stable law skips the losing pass-2 shot) -> meets the BFX bar; up-flips 6 / 8 on sa_31 (concentrated)
    p3_rl5 +2 / -3, dEnd -4.35 -> fails
    p4_sd  +10 / -3, dEnd +11.45 (P2 changed 21: our ATA 12.2 -> 6.9, foe 11.7 -> 13.5, net -7.6 -> +12.3) ->
           FAILS the registered bar (flips- 3 > 1); up-flips 7 / 10 on sa_09. Down-flips sa_41 s1638116380 blue,
           sa_26 s1286041048 red, sa_31 s3055273082 blue = games where the base was already in a level / oblique turn.
- P4b (refinement, own line): p4h_sd = p4_sd + is_head_on hca 150 (fire only while the split is still pure vertical:
  in the L traces HCA stays 150-176 for 3-4 s after the merge, in the W traces it drops below 150 within ~1.5 s).
  mk_p2.py p4_split(extra=...), bfly_mode child 4 only, load_policy OK. Probe: the same cells / tools / rule as P3
  (BFX flips+ >= 4 AND flips- <= 1 AND broad flips- <= 1 AND broad dEnd >= -1.0). DEV / GATE / FINAL part: the P3
  rules and cells; if a P3 and a P4b lead both qualify in DEV, only the higher pooled dpts goes to the GATE.

## 11-24 20:31 P3 / P4 / P4b PROBE FULL READ (scratchpad p3probe/, p3read.py; BFX 43 + broad 47, labwin, base p2_regld7)
- broad 47 (base 40-0-7): p3_ab2 +2 / -0 dEnd +4.29 | p3_st +2 / -1 dEnd +4.48 (DN rlf_11 s764500742 red, W -> L) |
  p4_sd +3 / -1 dEnd +1.31 | p4_ld +1 / -2 dEnd -3.70 | p4h_sd +1 / -1 dEnd -2.35 (DN vreact_03 s2360185804 blue) |
  p3_rl5 stopped at broad n 6 (had already failed the BFX bar, +2 / -3).
- Verdict by the registered rule: p3_st QUALIFIES (BFX +8 / -1, broad flips- 1, dEnd +4.48) -> P3 PROBE LEAD = p3_st.
  p3_ab2, p3_rl5, p4_sd, p4_ld fail. p4h_sd (best BFX: +10 / -0, dEnd +17.16, pass-2 our ATA 13.4 -> 5.7) fails the
  broad dEnd bar (-2.35 < -1.0) -> P4 / P4b CLOSED at probe. No further variant on these probe cells (a third
  variant tuned to them would fit the probe set).
- Caveat carried to DEV: p3_st BFX up-flips 6 / 8 on sa_31 (sa2 member); D1 = sa1 pool (no sa_31) = out-of-sample.
- DEV launched 20:32: chain322 -leads p3_st (p2_regld7 + p3_st on p3_dev_sa n 56 + p3_dev_broad n 208, 8 workers,
  scorer p3score.py dev -> lab/results/p3d_score.txt).

## 11-24 20:59 P3 DEV VERDICT (lab/results/p3d_score.txt, rules 19:53): NONE QUALIFIES -> p2_regld7 stays, P3 CLOSED
- p3_st vs p2_regld7: D1 sa1 n 56: 48-0-8 -> 49-0-7, dpts +0.054 [+0.000, +0.161], flips +1 / -0 | D2 broad n 208:
  198-0-10 -> 190-0-18, dpts -0.115 [-0.231, -0.029], dHP -1.6, flips +0 / -8, deckL 0 -> 1 | pooled -0.080, flips +1 / -8.
  Down-flips: adv_12 s3165513602 red, rf_06 s142605711 blue / s3165513602 red, rlf_03 s142605711 blue / s3165513602 red,
  rlf_11 s142605711 blue / s3165513602 red (hard_deck), vreact_05 s3165513602 red; 4 of 8 were pass-2 kills at 25-34 s
  that the plain regulate law gets when the foe is above (the stable law gives them away).
- Reading: the probe gain (6 / 8 up-flips on one opponent, sa_31) did not carry to fresh strong aimers (sa1: +1) and
  costs generic pass-2 kills. Gate / FINAL part not run. cmb1_a5rl7 stays the strongest validated build.

## 11-24 21:12 FINAL2 - second untouched confirmation test of cmb1_a5rl7 (registered before the pool exists or any game)
- Why: FINAL gain +0.365 per pairing, opponent CI [-0.212, +1.000] includes 0, and the upload decision for the 11-25
  close is the user's. A second independent untouched pool tightens the estimate. No tree changes: candidate fixed =
  my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml (sha256 8564601e05599ea2...), base os1f_xp19 (def9b39d0297f53b...).
- Pool lab/archetypes/fin2.txt (104): the SCAN1 / SCAN2 / FINAL generator commands with fresh generator seeds
  26112441-48: rf mk_realfam --n 24, bfadv mk_bfadv --n 16, abt / roll / vreact mk_bfgap --fam X --n 8, b2b mk_b2bfam
  --n 16, tt mk_ttfam --n 12, rl mk_rlfam --n 12 -> lab/archetypes/fin2_<fam>; never played before this test.
- Cells (lab/results/finals_scratch/fin2_cells.py, newseeds rule os1.used_seeds, salt 11248, one stream: neutral 2
  shared seeds, then butterfly 2 shared seeds; seed 1 blue / seed 2 red): lab/_chk/fin2_neu.txt (n 208),
  lab/_chk/fin2_bf.txt (n 208).
- Only neutral and butterfly are played: cmb1_a5rl7 differs from os1f_xp19 only in neutral_mode and bfly_mode (mode
  latch < 1 s, held 300 s); perch attack / perch defence / back_to_back were identical row for row on FINAL (624 rows)
  and on the 216 + 168 identity cells, so their pairing difference is 0 by construction.
- Games: os1f_xp19 + cmb1_a5rl7, league.py --cells --fast --workers 8 -> lab/results/fin2_neu.jsonl, fin2_bf.jsonl.
- Read: lab/results/finals_scratch/fin2read.py = finread.py on the fin2 rows only (pts lost per 16-game pairing, 4 neu
  / 4 bf; patt / pdef / b2b contribute 0), then pooled FINAL + FINAL2; paired dpts / flips / dHP per scenario,
  opponent-bootstrap 95 % CI, every flip.
- Decision: FINAL2 CONFIRMS cmb1_a5rl7 iff its pairing-weighted gain >= 0 AND neither scenario loses more than 0.25
  pts per pairing. If not, both results are reported and cmb1_a5rl7 stays the recommendation iff the pooled FINAL +
  FINAL2 gain >= 0 and no pooled scenario loses more than 0.25 per pairing; else os1f_xp19 is recommended. Played
  once; nothing changes after reading it. Upload = the user's call.
- Timing note (FINAL2): the "21:12" in the entry label was written ahead of the clock. Real order: rules written
  ~21:03, pool generated 21:04:55 (lab/archetypes/fin2_*, fin2.txt 21:05:08), cells drawn 21:05:27 (neu seeds
  971591504 / 544429472, bf seeds 671852681 / 716717392), games from 21:06 (chain327, bf then neu, 8 workers). Reader
  check: fin2read.py's per-scenario logic reproduces FINAL (1,040 paired, gain +0.365) on the fin_* rows.

## 11-24 21:32 SCRIM REQUESTS (user screenshot: 9 received, all waiting for our file) - real scrim read + file pick
- Requests: GH_StR neutral / b2b x2 / perch / bf, Wild_Turkey bf, The_Chase bf, WhoAmI neutral, horse_power neutral.
- Real scrim history vs them (lab/results/real/scrim_1124.jsonl + scrim_all.jsonl, our study only; fixed seeds per
  scenario, so identical rows = both trees unchanged):
    GH_StR  neutral 4-0 (11-24 13:17 = 11-23 16:24 row for row), b2b 4-0 (11-23), bf 1-3 (11-24 = 11-22 row for row,
            losses at 108 s after recover_fast_dive), perch 11-23 3-1 -> 11-24 1-3 = THEY CHANGED perch: the fight is
            pulled down to 2-4 kft; both pdef losses die inside recover_hard_deck (90.3 / 85.0 HP taken there, our zmin
            2,050 / 1,470 ft, their ATA 7-9 deg at 38-45 s / 51-61 s); patt s3138421709 L 227.3 (zmin 1,268 ft).
    Wild_Turkey bf 11-19 3-1 -> 11-23 1-3 (losses 27-31 s = pass 2); perch 11-23 3-1; b2b 11-19 1-3.
    The_Chase bf 11-23 0-4 (27-43 s, pass 2); neutral 11-23 4-0 -> 1-0-0-3X -> 1-3 within 6 h (adapted fast; losses
            in low fights, recover_hard_deck_lo).
    WhoAmI bf 11-23 1-3 (26-29 s); no neutral scrim on file.   horse_power neutral 11-23 4-0.
- File given: my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml (agent_name cmb1_a5rl7, tools/validate_agent.py pass,
  sha256 8564601e05599ea2). = os1f_xp19 in perch / b2b (those scrims measure only THEIR changes on fixed seeds); bf /
  neutral = P2 / LO, built against exactly these teams' 11-23 bf losses. Note: scrims show them the new bf pass 2.
- FINAL2 interim (not the verdict): bf done 21:27, 208 paired: os1f_xp19 178 W -> cmb1_a5rl7 194 W, flips +21 / -5.

## 11-24 21:40 PDT - perch-defence deck trap (user "Yes, start it"; registered before any PDT game; a16 + cells drawn
   right after this entry)
- Real evidence (our study only; design data): GH_StR perch 11-23 16:24 3-1 -> 11-24 13:07 1-3 on the same seeds = their
  change. tl.py on both pdef losses (s4103905860 L 59.9, s3138421709 L 64.0): the attacker parks LOW (2-3.5 kft) below us;
  our press_always (aim at the foe) and def_break_lag (aim 2,000 ft below the foe) dive us at -40..-65 deg from ~4 kft;
  deck_guard (1,500 ft / 5 s, commit 3 s) pulls up (aim 4,000 / 1,500 over the foe), def_break_lag climbs slow (225-260
  kt), press dives again -> cycle; kills inside recover_hard_deck (90.3 / 85.0 HP) at the foe's ATA 7-16 deg, 1.5-2 kft
  (s4103905860 at 42-44 s, s3138421709 after the 60 s cone opened). Same class as the LO neutral finding (11-24).
- Variants (lab/r2_tools/mk_pdt.py, on cmb1_a5rl7, top-level child 6 = pdef_mode only, asserted; steep deck branch never
  weakened): pdt_a5 (_lo recovery aim 1,500 -> 500 = lo_a5 in pdef), pdt_sh (before press_always: foe_below 500 AND
  low_altitude 2,500 ft / 8 s -> pure, aim 1,000 ft over the foe), pdt_shb (pdt_sh + the same gate on a def_break_lag twin
  with aim 0 instead of -2,000). Built + validated 21:38.
- Proxies: generic only (no replay fitting). Design: st_opps 8 + a14 8 (mk_lofam deck-hug / level turners) + deck_dev 24.
  Dev: a13 6 + a15 6 + deck_val 24. Gate: NEW a16 (lab/r2_tools/mk_a16.py, 4 deck-hug + 4 level turners at 2.0-3.0 kft,
  other params; generated after this entry, gate only) + deck_test 24.
- Cells (lab/results/finals_scratch/pdt_cells.py, newseeds salt 11249, us red = pdef, perch_offense): SCAN pdt_scan 160
  (40 opps x the 2 real scrim perch seeds + 2 fresh; design data), D1 pdt_dev_trap 144 (36 x 4), D2 pdt_dev_broad 168
  (p2val 104 + pda2 64, x 1), Ga pdt_gate_a 294 (vbroad7 166 x 1 + pda3 64 x 2), Gb pdt_gate_b 128 (32 x 4), F2 pdt_fin2 104.
- PROBE (design data): base cmb1_a5rl7 + the 3 variants on SCAN, league.py --fast. If base has < 4 non-W on SCAN the
  proxy does not show a trap -> line stops (reported). Else to DEV iff flips+ >= 3 AND flips- <= 1 AND deckL <= base AND
  dHP >= 0 (vs base); at most 2 (most net flips, tie: dHP).
- DEV (D1 + D2, base + leads, --fast): QUALIFY iff D1 dpts > 0 AND D1 flips+ > flips- AND D2 dpts >= -0.03 AND D2
  flips- <= flips+ + 1 AND deckL(D1 + D2) <= base + 1 AND pooled dHP >= 0. LEAD = highest D1 dpts.
- GATE (LEAD vs cmb1_a5rl7): (a) Ga dpts >= 0 AND opp-CI lower > -0.03; (b) Gb dpts > 0; (c) identity: LEAD rows ==
  p2_regld7 rows (lab/results/p2g_id_c.jsonl) on lab/_chk/p2_id_cells.txt minus the perch-red cells; (d) lab battery >= 117.
- FINAL check (pdef only; other scenarios identical by construction): F2 pdt_fin2 (fin2 never played in perch) dpts >= 0;
  F1 second look fin.txt x fin_pp_seeds red (cmb1 rows in lab/results/fin_pp_c.jsonl) dpts >= 0. Pass -> cmb2 = cmb1_a5rl7
  with LEAD's child 6, reported as stronger. Upload = the user's call; time box: verdict by 11-25 18:00.
- 21:47 ADDENDUM (before any PDT game; derived files, no new draws): gate (c) cells lab/_chk/pdt_id_cells.txt = p2_id_cells
  minus the 48 perch-red cells (b2b 96 + perch attack 24 = 120); FINAL F1 cells lab/_chk/pdt_f1_cells.txt = fin.txt x
  fin_pp_seeds 2940801069 red (104, base = the cmb1_a5rl7 rows already in fin_pp_c.jsonl). Stage daemon chain329 runs
  DEV -> GATE -> FINAL by the registered verdicts (pdtscore.py; stops at the first no-lead / FAIL). The LEAD tree is
  already cmb1_a5rl7 + its pdef edit (= the combined build; agent_name = file name).
- 22:04 FINAL2 RESULT (chain327, 416 / 416 paired): neu 205-0-3 -> 204-0-4 (-0.058 pts / pairing, +0 / -1), bf
  178-0-30 -> 194-0-14 (+0.923, +21 / -5); gain +0.865, opponent-bootstrap CI [+0.288, +1.500]. FINAL2 VERDICT:
  CONFIRMS cmb1_a5rl7. Pooled FINAL + FINAL2 n 1456: +0.615 [+0.154, +1.029]. PDT probe (chain328) started 22:04.
- 22:20 REAL SCRIMS with cmb1_a5rl7 (11-24 21:40-22:07, parsed lab/results/real/scrim_1124b.jsonl; same fixed seeds):
  GH_StR b2b 4-0 row-identical to 11-22/11-23 (their b2b unchanged). horse_power neu 4-0 again but slower (kills 116-164 s
  -> 158-300 s, 2 timeouts won on HP): they CHANGED their low dive recovery (replays identical until their steep-dive
  pull-out at 37-47 s diverges first while we fly the unchanged recover_hard_deck). WhoAmI neu (first meeting) 3-1: the
  loss (s3683890511 red, 0 / 5.0 HP at 64 s) = foe dives on us from 3.6 kft while we climb out in recover_hard_deck_lo
  (foe ATA 2.9 deg, ours 15) = same deck-recovery class as PDT. The_Chase bf 0-4 (11-23) -> 2-2, but The_Chase ALSO changed
  their bf tree (their pitch diverges first at 8-10 s in pass 1), so the flips are not attributable to P2; both losses = pass 2 with us 308-312 kt vs foe 194-208
  kt (foe ATA 1.7-3.6, ours 14-16) = the dv >= 40 kt head-on plateau (global speed doctrine; not opened).
- 22:25 GH_StR neu with cmb1_a5rl7 vs 11-24 13:17 (os1f_xp19, same seeds; our side diverges first at 45 s = lo_a5,
  GH_StR neu unchanged): s1917832445 W 145.7 s -> X 300 s (100 / 100, no hits), s3683890511 W 300 s on HP -> W 240.6 s
  kill, s3824149955 identical W 86 s, s3983940447 W 89.5 -> W 213.2 s. Real lo_a5 net here: one W -> draw. Noted, not
  re-litigated on 4 games (lab FINAL + FINAL2 neutral cost -0.058 pts / pairing each).
- 22:45 REAL SCRIM SET COMPLETE (cmb1_a5rl7, 9 scrims x 4 = 36 games 21:40-22:24, all ended normally; scrim_1124b.jsonl):
  26-1-9. horse_power neu 4-0, GH_StR b2b 4-0 + 4-0 (row-identical), WhoAmI neu 3-1, The_Chase bf 2-2, GH_StR neu 3-1X,
  GH_StR perch 1-3 (tick-identical to 11-24 13:07: neither pdef nor default tree changed on either side), GH_StR bf 1-3,
  Wild_Turkey bf 4-0 (was 1-3 on 11-23, but Wild_Turkey diverges first at 10-12 s = they changed too).
  Attributable to cmb1 (opponent unchanged): GH_StR neu 1 W -> X (lo_a5 side diverges first); GH_StR bf 0 flips but foe
  HP left in our 3 losses 35 / 37 / 18 -> 8 / 4 / 2 (we diverge first at 16 s = P2 level_descend band). GH_StR bf losses =
  strong-aimer pass 1 (their ATA 0.2-2.3 vs ours 5-8), they extend ~60 s at 700 kt, pass 2 at 93 s (we 635 kt, inside
  recover_fast_dive), pass 3 coin toss at 2-9 HP each.
  NEW REAL CLASS EVIDENCE: the perch ATTACK loss vs GH_StR (s3138421709 blue, L 227 s 0 / 83.6) is the same deck trap in
  the DEFAULT tree (children 7-23, used only by perch attack): their split-S drags us to 1.6 kft by 30 s, then ~190 s
  low scissors at 2-5 kft where our deck_guard (aim +4000, no _lo split) fires every ~18 s, climbs us to 5-6.5 kft at
  203-235 kt, and GH_StR kills us after the 180 s cone opens. Deck-recovery trap now seen in pdef (PDT running), default /
  perch attack (not opened) and neutral (WhoAmI loss, GH_StR draw).

## 11-24 22:55 PAT (perch-ATTACK deck trap) - registered before any PAT game (user: "Yes, after PDT")
Evidence: real 11-24 GH_StR perch attack s3138421709 (blue) L 227 s 0 / 83.6, tick-identical at 13:07 and 22:17. Their
defence split-S drags us to 1.6 kft by 30 s; then ~190 s low scissors at 2-5 kft where the DEFAULT tree (top-level
children 7-23, used only when no mode latches = perch attack) deck_guard (low_altitude 2,500 ft / 2.5 s, commit 3 s,
single recovery aim +4,000 ft, no _lo split) fires every ~18 s and climbs us to 5-6.5 kft at 203-235 kt; kills land
after the 180 s cone opens. Same class as LO (neutral, fixed by the _lo split + lo_a5) and PDT (pdef, running).
Variants (lab/r2_tools/mk_pat.py; built on cmb1_a5rl7; only top-level children >= 7 may differ; doctrine equal):
  pat_lo    children 7-9 (deck_stab / deck_guard / fast_deck_guard) <- the neutral_mode guard trio as it is in
            cmb1_a5rl7 (low_altitude 1,500 ft / 5 s triggers; mild-sink _lo branch aim 500 / 500 / 1,500; steep
            branch aim 4,000 kept)
  pat_lo15  pat_lo with the deck_stab_lo / hard_deck_lo aim 1,500 (pdef / b2b guard style)
  pat_losh  pat_lo + press_shallow before press_always (foe_below 500 AND low_altitude 2,500 ft / 8 s -> pure, aim
            +1,000) = the PDT sh gate
Cells (lab/results/finals_scratch/pat_cells.py, newseeds rule salt 11250, all "blue perch_offense" = us attacking):
  SCAN pat_scan.txt       st_opps 8 + a14 8 + deck_dev 24 x 3138421709 / 4103905860 + 2 fresh   n 160 (design data)
  D1   pat_dev_trap.txt   a13 6 + a15 6 + deck_val 24 x 4 fresh shared seeds                    n 144
  D2   pat_dev_broad.txt  p2val 104 + pda2 64 x 1 fresh                                          n 168
  Ga   pat_gate_a.txt     vbroad7 166 x 1 fresh + pda3 64 x 2 fresh                              n 294
  Gb   pat_gate_b.txt     a17 8 (NEW held-out generic low defenders, lab/r2_tools/mk_a17.py, mk_lofam
                          hug() / level() at heights + params unused by a13-a16) + deck_test 24 x 4 fresh  n 128
  F2   pat_fin2.txt       fin2 104 x 1 fresh (never played in perch attack)                      n 104
  F1   pat_f1_cells.txt   fin.txt x fin_pp seed 2940801069 blue (base = cmb1_a5rl7 rows in fin_pp_c) n 104
  ID   pat_id_cells.txt   p2_id_cells minus perch-blue (b2b 96 + pdef 48) + first 48 cells of fin2_neu.txt and of
                          fin2_bf.txt (base rows: p2_regld7 in p2g_id_c for b2b / pdef = cmb1 there; cmb1_a5rl7 in
                          fin2_neu / fin2_bf)                                                       n 240
Rules (lab/results/finals_scratch/patscore.py; same thresholds as PDT; base = cmb1_a5rl7):
  PROBE: base non-W on SCAN < 4 -> proxy shows no trap, PAT stops. Variant qualifies iff up >= 3, dn <= 1,
         deck_c <= deck_b, dHP >= 0; up to 2 leads (net flips, then dHP).
  DEV:   D1 dpts > 0 and up > dn; D2 dpts >= -0.03 and dn <= up + 1; deck_c(D1+D2) <= deck_b + 1; pooled dHP >= 0;
         lead = highest D1 dpts.
  GATE:  (a) Ga dpts >= 0 and CI lower > -0.03; (b) Gb dpts > 0; (c) all ID rows identical (tag, time, HP);
         (d) lab battery >= 117.
  FINAL: F2 dpts >= 0 and F1 dpts >= 0.
Start: chain331 waits for the PDT daemon to end ("daemon done" / "daemon stop" in pdt_status.txt), then probe; stage
daemon chain332 DEV -> GATE -> FINAL. Composition: PAT edits only children >= 7 (perch attack), PDT only child 6 (pdef),
so if both pass the combined file = PDT lead + PAT children (built by mk_pat.py --on LEAD, diff-asserted, validated,
plus the PAT ID rows). Time box: any stage not done by 11-25 18:00 = not adopted.
- 22:59 PAT built + checked before any PAT game: mk_pat.py -> my_agents/_sweep/finals/pat/pat_lo / pat_lo15 / pat_losh
  (validator pass; children 0-6 asserted equal; pat_lo / lo15 differ in 7-9, pat_losh in 7-9 + inserted press_shallow);
  a17 generated (mk_a17.py, 8 members); cells drawn (pat_cells.py; ID base coverage 240 / 240 checked); scorer
  patscore.py smoke-tested (incomplete paths). chain331 (probe, waits for PDT "daemon done|daemon stop") and chain332
  (stage daemon) launched detached; status lab/results/pat_status.txt.
- 23:12 PDT PROBE (pdt_probe.txt): proxy DOES show the trap (base cmb1_a5rl7 non-W 52 / 160: a14 29 / 32 L, a8 8 / 8,
  a9 10 / 20, deck_dev 1 / 24; losses cluster at 62-67 s = the 20 deg cone opening). No variant qualifies: pdt_a5 +7 / -3
  (dn 3 > 1), pdt_sh +3 / -5, pdt_shb +3 / -4 -> PROBE LEADS none -> PDT CLOSED by its rules (daemon stop 23:12). The
  PDT DEV / GATE / FINAL cells were never played (still untouched). PAT probe (chain331) started 23:12.
- 23:15 USER UPLOADED cmb1_a5rl7 to the training centre = LIVE league build. os1f_xp19 = fallback. Frozen read-only
  copies: my_agents/_checkpoints/ (cmb1_a5rl7 8564601e05599ea2, os1f_xp19 def9b39d0297f53b).
- 23:15 SDK check: metadata.json v3.13.0 engine d925627b; engine WEZ_TIER_OPEN_S timed = (0, 0, 60, 180) s;
  SCENARIO_WEZ 'timed' for every scenario (neutral_duel, perch, butterfly, back_to_back); league env c7f2f552dbe1c590.

## 11-24 23:22 PDT2 (perch defence vs low pressers: timed cone extension) - registered before any PDT2 game
Evidence (PDT probe design data, pdt_scan, base cmb1_a5rl7): 50 L of 160; loss times 62-69 s for 33 of them (+ 74-85 s
x 8, ~180 s x 5). Trace (a14_lvl_1900_lead05 s4103905860): the low presser holds our six at ATA 15-48 deg / 1.6-2.9
kft for 60 s without a < 10 deg solution; at 60 s the 20 deg cone opens and we die in 4 s. Damage needs range <= 3,000 ft
(rulebook 4) and non-rundown pursuit is speed-capped by the power schedule, while `extend` is max thrust (60 s / game).
Materially different from PDT (aim / pursuit tweaks): use the KNOWN cone schedule - extend away before it widens.
Variants (lab/r2_tools/mk_pdx.py, cmb1_a5rl7 + one node inserted in pdef_mode before reverse_in, top child 6 only):
  pdx_w12      commit 12 s: elapsed in [50, 58) s AND is_defensive 120 AND range < 4,000 ft -> extend, aim_above 0
  pdx_w25      same, commit 25 s
  pdx_long     commit 6 s, window [50, 120) s, range < 5,000 ft (re-arms while close; bounded by the 60 s budget)
  pdx_long_a5  pdx_long + pdt_a5 (pdef _lo recovery aim 500)
Stages: SCREEN = the PDT probe rule on pdt_scan (design data; base rows already there) -> <= 2 leads; then DEV / GATE
/ FINAL on the UNTOUCHED PDT cells (pdt_dev_trap / pdt_dev_broad / pdt_gate_a / pdt_gate_b (a16 held out) / pdt_fin2 /
pdt_f1_cells / pdt_id_cells) with exactly the PDT rules (pdtscore.py dev / gate / final, VARS extended to the pdx
names only). Rows: pdt_scan (screen), pdt2_d1 / d2 / ga / gb / id / f2 / f1. Time box 11-25 18:00 for an adoption
inside the 11-25 close; else it continues to 11-29 (league ranking counted only on 11-29).
- 23:27 PDT2 CLOSED AT DESIGN (no screen games run): trace pdx_long vs a14_lvl_1900_lead05 s4103905860 (design cell)
  dies at 59.3 s (base 64.3): the extension starts at 305 kt from 2.1 kft, the presser holds 317-332 kt, range stays
  2.1-2.3 kft and the straight path drops his ATA 36 -> 2.4 deg -> killed inside the < 2 / < 10 deg cones. Close-range
  extension from low speed = steady target (same finding as OS1's ext_escape exit 8000). PDT cells stay untouched.

## 11-24 23:33 PDT3 (perch defence vs low pressers: structural screen) - registered before any PDT3 game
Why: PDT proxy reproduces the real GH_StR perch-defence weakness (base 108-0-50 on pdt_scan; real pdef since 11-22
6-6), PDT aim tweaks and PDT2 extension failed. Base W vs low turners only when they level at 3-5 kft (a9_lvl_5000 4/4,
a9_lvl_3000 3/4) and in 60-75 s coin flips vs a14 -> the low band itself loses: our pursuit nodes aim AT a foe that sits
1-2 kft below us (press_always aim 0, def_break_lag aim -2,000, level_descend -2,000), the deck guard (1,500 ft / 5 s)
interrupts, and the foe (level at h) out-turns our vertical cycle.
Variants (lab/r2_tools/mk_pdq.py, cmb1_a5rl7 + pdef_mode edit only (top child 6), names pdq_XX):
  q01 def_break_lag aim -2000 -> -500        q02 def_break_lag aim -2000 -> 0
  q03 floor 5000: before def_break_lag a twin with low_altitude(5000 ft, 8 s) -> same lag, aim_alt_ft 5000
  q04 press_always aim 0 -> +1000            q05 floor 5000: before press_always, low_altitude(5000, 8) AND foe_below 500
                                                 -> pure, aim_alt_ft 5000
  q06 q03 + q05                              q07 = q06 with floor 3500
  q08 deck_guard trigger 1500 ft / 5 s -> 2500 ft / 5 s   q09 = pdt_a5 (_lo aim 500)   q10 q06 + q09
  q11 level_descend aim -2000 -> 0           q12 def_break_lag g_full_ata 20 -> 35
  q13 reverse_in commit 8 -> 4 s             q14 one_circle_slow aim +700 -> 0
  q15 def_break_lag g_burst 1.0 -> 0.7       q16 press_always + def_break_lag g_burst 1.0 -> 0.8
SCREEN: all 16 on lab/_chk/pdt_scan.txt (design data; base rows exist) -> rows lab/results/pdt_scan.jsonl. Qualify = the
PDT probe rule (up >= 3, dn <= 1, deck_c <= deck_b, dHP >= 0); <= 2 leads by (net flips, dHP). With 16 variants a
screen pass is a weak signal (multiple comparisons) - the decisions are DEV / GATE / FINAL on the UNTOUCHED PDT cells
with the PDT rules (rows pdt3_d1 / d2 / ga / gb / id / f2 / f1; scorer pdt3score.py = pdtscore.py on those rows).
- 23:37 PDT3 built (mk_pdq.py, 16 variants, validator pass, child 6 only) + scorer pdt3score.py; chain333 (screen, 4
  workers, beside PAT) and chain334 (stage daemon) launched detached; status lab/results/pdt3_status.txt.
- 23:46 PAT PROBE (pat_probe.txt): proxy shows the trap (base cmb1_a5rl7 non-W 24 / 160). pat_lo +18 / -3 flips,
  dpts +0.281 [+0.131, +0.431], dHP +15.6, deckL 16 -> 7; pat_lo15 +14 / -3; pat_losh +17 / -2. All fail dn <= 1 ->
  PROBE LEADS none, PAT closed by its rule (daemon stop 23:46). DEV / GATE / FINAL cells never played (untouched).
  Down flips traced (design data): deck_13 s4103905860 L hard_deck 27.8 s = the mild-sink _lo branch (aim foe +500, pure)
  fired at 2.8 kft / pitch -9 deg with the foe BEHIND us (ATA 161 deg) -> pursuit turned nose-down into the deck; base
  (aim +4,000 only) bottomed at 1,280 ft and lived. a14_lvl_1800 / 1900 W -> X no_contact = 1.6 kft scissors stalemate
  where the _lo action (g_burst 0.8) holds 140-260 s instead of press_always (g 1.0).

## 11-24 23:53 PAT2 (perch-attack deck trap, fixed _lo branch)
Same line, same rules, same cells as PAT (rules unchanged; DEV / GATE / FINAL cells still untouched; SCAN = design data,
now seen twice, so the probe is only a screen). Variants (lab/r2_tools/mk_pat.py, on cmb1_a5rl7, children >= 7 only):
  pat_fa    pat_lo + the _lo branch also needs inverter(nose_far 90) (foe within 90 deg of the nose; else steep +4,000)
  pat_fag   pat_fa + _lo actions g_burst 1.0
  pat_fash  pat_fa + press_shallow (= pat_losh gate)
Scorer lab/results/finals_scratch/pat2score.py (= patscore.py, VARS + row names pat2_*; probe on the shared pat_scan rows).
chain335 (probe, 4 workers, starts at once) + chain336 (stage daemon, 4 workers); status lab/results/pat2_status.txt.
Time box unchanged: any stage not done by 11-25 18:00 = not adopted.

## 11-25 00:09 AIM1 - butterfly pass-1 aim-law search (registered before any search game)
- Why: real since 11-22 butterfly 12-24 = the largest real loss; pass 1 is lost in 25 / 36 real games (our window ATA
  4-10 deg, theirs 0.1-2.3 deg). Real 11-24 GH_StR s3483118924 pass 1 decoded: bf_turnin (pure, aim 1,500 ft below the
  foe) holds to 5.9 kft with our nose 20 deg off (theirs 7.5); ho_pure (stable) then pulls pitch -5 -> +22 deg in 2 s and
  overshoots (window ATA 8-12 vs theirs 0.7-4.5; HP lost 70 vs 54). Real strong aimers use the same DSL (memory
  opponents-same-sdk), so a sub-2-deg pass-1 law exists in the DSL. Hand variants (BFA / BFHS / OS1 b08-b13 / P1A) each
  tried one law; AIM1 = a systematic search of the pass-1 law space (materially different method).
- Genome (lab/r2_tools/mk_aim1.py; on cmb1_a5rl7; only top child 4 = bfly_mode changes, asserted): two pass-1-only
  nodes before bf_turnin (after the deck / stall guards), both gated elapsed < 20 s + closing >= 300 fps:
    a1_gun  is_head_on 120, range < RG               -> PG (pure / lead LG), MG (none / stable), track TR / TA, g 1.0
    a1_app  is_head_on H, RG <= range < R1           -> P (pure / lead L), M (none / stable), g_burst GB, GF, aim AA
  R1 5,000-9,000 / 500, RG 2,500-4,500 / 250 (< R1), H 120-165 / 5, L 0.2-1.5, GB 0.6-1.0, GF 20-35 / 5 (not with
  stable), AA -500..500 / 100, LG 0.1-1.0, TR 1,000-3,000 / 250, TA 10-30 / 5. 64 genomes, random.Random(112521).
- Fitness (lab/results/finals_scratch/aim1.py, no ACMI): butterfly games cut at 20 s (pass 1 ends ~10-13 s), F = mean
  (our HP - foe HP) at 20 s over the cells; base = cmb1_a5rl7 on the same cells. Butterfly is mirror-symmetric
  (checked: same seed blue / red = same result), so one side per cell (alternating).
- Cells (lab/results/finals_scratch/aim1_cells.py, newseeds rule os1.used_seeds, salt 11252, one stream, one fresh seed
  per cell unless shared is stated):
    R1   lab/_chk/aim1_r1.txt   sa1 48 + scan1 24 (random.Random(11252).sample) + cmb1_a5rl7 mirror x 8      n  80
    R2   lab/_chk/aim1_r2.txt   same pools, new seeds (48 + 24 + 8) + R1 top-4 genomes as opponents x 4 seeds  n  96
                                (the 16 genome-opponent seeds are drawn now; the opponents are filled in after R1)
    DEV  lab/_chk/aim1_dev.txt  sa2 48 x 2 + p2val 104 x 1 (full 300 s games)                               n 200
    Ga   lab/_chk/aim1_ga.txt   vbroad7 166 + pda2 64 + pda3 64 (pda never played in butterfly)            n 294
    Gb   lab/_chk/aim1_gb.txt   sa3 48 x 4 (held-out strong aimers, never played)                         n 192
    F3   lab/_chk/aim1_f3.txt   fin3 104 x 2 (NEW pool: FINAL2's 8 generator commands, seeds 26112551-58,
                                generated now, never played before the candidate is fixed)                n 208
    ID   lab/_chk/aim1_id.txt   pat_id_cells.txt minus butterfly (192) + p2_id_cells perch_offense blue (24)   n 216
- Stages (fixed now; stage daemon chain338):
    R1:  all 64 + base on R1. Keep top 16 by F.
    R2:  the 16 + base on R2. Keep up to 4 with R2-only F > base R2-only F, ranked by pooled R1+R2 F.
    DEV: up to 4 + base, full games (league.py --fast). Qualify iff sa2 part dpts > 0, p2val part dpts >= -0.03,
         up > dn over DEV, deck_c <= deck_b + 1, pooled dHP >= 0. Lead = highest DEV dpts.
    GATE: (a) Ga dpts >= 0 and opp-CI lower > -0.03; (b) Gb dpts > 0; (c) all ID rows identical to the base rows
         (p2_regld7 in p2g_id_c for b2b / pdef / perch att, cmb1_a5rl7 in fin2_neu); (d) lab battery >= 117.
    FINAL: F3 dpts >= 0 AND pooled butterfly dpts over F1 + F2 + F3 >= 0 (F1 / F2 = the lead on lab/_chk/fin_bf_seeds.txt
         cells / fin2_bf.txt vs the cmb1_a5rl7 rows there).
  dpts = rc3score points per game (butterfly). Time box: not through FINAL by 11-28 12:00 = not adopted.
- Opponent escalation: the R1 top-4 genomes join R2 as opponents (stronger lab aimers than sa1, which reaches only
  5.9 deg window ATA vs real 0.1-2.3).
- Design data already seen: 16 test games (cmb1 / aim1_t0 vs sa1 01-04 on real seed 3483118924), scratchpad only.
- 00:21 AIM1 built + launched: fin3 pool generated 00:11 (8 generators, seeds 26112551-58, 104 opponents, lab/archetypes/
  fin3.txt; never played); cells drawn 00:13 (aim1_cells.py: r1 80, r2 80, r2g 16 seeds, dev 200, ga 294, gb 192, f3 208,
  f1 208 derived from fin_bf_c, id 216); 64 genomes (mk_aim1.py gen 64 112521, all valid, genomes.json); scorer
  aim1score.py; chain337 (R1 -> R2, aim1.py 4 workers) + chain338 (stage daemon, 6 workers) detached 00:21.
- 00:43 PAT2 PROBE (pat2_probe.txt): pat_fa +20 / -2 (dpts +0.338 [+0.206, +0.487], deckL 16 -> 4) no (dn 2);
  pat_fag +19 / -1, dpts +0.338 [+0.225, +0.469], dHP +18.5, deckL 16 -> 4 -> QUALIFY; pat_fash +19 / -2 no.
  PROBE LEADS = pat_fag; DEV (pat_dev_trap / pat_dev_broad, untouched) started 00:43 by chain336.

## 11-25 01:40 FAX - the PAT2 recovery fix in every mode with the _lo split (registered before any FAX game)
- User 11-25: "Keep going, do everything to fix as many weaknesses as possible". The mild-sink _lo deck-guard branch
  (pure, aim 500-1,500 above the foe, g 0.8, no foe-ahead check) sits in back_to_back (children 0-3), neutral_mode (5) and
  pdef_mode (6). Traced failures: pursuit of a foe behind us at 2.8 kft (deck crash), 0.8 g in a low scissors (PAT), and
  the real 11-24 WhoAmI neutral loss (head-on pass flown inside the _lo branch at ATA 24 deg, aim +500 at 2.4 kft).
- Variants (lab/r2_tools/mk_fax.py, on cmb1_a5rl7; only children 0-3, 5, 6 change; 17 _lo branches; asserted):
    fax_fa   every _lo branch also needs inverter(nose_far 90)
    fax_fag  fax_fa + _lo g_burst 1.0                                               (= pat_fag per mode)
    fax_fgg  fax_fag + a gun sub-branch before each _lo action: in_gun_envelope 3,000 / 30 AND foe_above 300 ->
             pure aim 0, g 1.0, track 3,000 / 30
- Each scenario uses only its own mode subtree (mode latch < 1 s, held 300 s), so one tree is scored per scenario and
  each scenario's verdict decides its mode on its own. X = n neutral (child 5), p perch defence (6), b back_to_back (0-3).
- Cells (lab/results/finals_scratch/fax_cells.py, newseeds rule, salt 11253; see its docstring): SCAN design sn 80 /
  sp 160 (= pdt_scan, base rows in pdt_scan.jsonl) / sb 87 (b2b_dev x 2 + the 15 FINAL b2b cmb1 losses); DEV dn 176 /
  dp 136 / db 126; GATE gn 230 / gp 230 / gb 184; FINAL fin3 x 2 per scenario (fn / fp / fb 208 each; fin3 never played
  in these scenarios); ID fax_id 72 (48 fin2_bf + 24 perch attack blue).
- Rules (lab/results/finals_scratch/faxscore.py; base cmb1_a5rl7):
    PROBE X: base non-W on SCAN_X >= 4 else X stops. Qualify iff up >= 3 (b: >= 2), dn <= 1, deck_c <= deck_b, dHP >= 0;
             up to 2 leads (net flips, then dHP).
    DEV X:   dpts > 0, up > dn, deck_c <= deck_b + 1, dHP >= 0; lead = highest dpts.
    GATE X:  dpts >= 0, opp-CI lower > -0.03, dn <= up + 1.
    FINAL X: fin3 dpts >= 0.
    ASM:     fax_asm = cmb1_a5rl7 with each passing X's mode subtree from its lead (mk_fax.py --asm); all 72 ID rows
             identical to the base rows (fin2_bf cmb1, p2g_id_c p2_regld7) and lab battery >= 117.
- Composition: PAT2 edits children >= 7, AIM1 child 4, PDT3 child 6. If FAX p and PDT3 both pass, the combination
  (FAX _lo edit applied to the PDT3 lead) is played on fax_fp + pdt_fin2 cells and is adopted iff its dpts is >= both
  singles there; otherwise the single with the higher dpts on those cells.
- chain339 (one daemon: screens -> per-scenario stages -> asm), 4 workers; status lab/results/fax_status.txt.
  Time box: X not through FINAL by 11-27 18:00 = not adopted.
- 01:47 FAX built + launched: mk_fax.py -> fax_fa / fax_fag / fax_fgg (validator pass; diff = children 0-3, 5, 6; 17 _lo
  branches; gun twin placed before each _lo action, checked); cells drawn 01:44 (fax_cells.py, all counts as
  registered); chain339 detached 01:47.
- 02:08 PAT2 DEV (pat2_dev.txt): pat_fag D1 n 144 128-16 -> 137-7, dpts +0.188 [+0.000, +0.375], +15 / -6, deckL 11 -> 6;
  D2 n 168 164-4 -> 167-1, +0.054, +3 / -0, deckL 2 -> 0; pooled +0.115 [+0.020, +0.208], dHP +8.4 -> QUALIFY, DEV LEAD
  pat_fag; GATE started 02:08. Residual: 5 of the 6 down flips are NEW hard-deck crashes vs deck_val divers (2 seeds,
  27-44 s) = the full-g _lo branch still dives with a deck diver; recorded, not tuned (DEV cells are not for tuning).
- 02:20 PAT2 residual traced (DEV cell, diagnosis only): pat_fag vs deck_17 s3355986337 L hard_deck 27.2 s. We follow
  the diver at -64..-85 deg, 485-522 kcas through 20 s; deck_guard (1,500 ft / 5 s) fires only at 21 s (5,054 ft, -80
  deg, 514 kcas); fast_deck_guard (3,500 ft / 5 s) never fires because it needs > 520 kcas (we were 503-518). The pull
  then averages ~12 deg/s at g_burst 0.8 and we hit the deck at 27 s. Idea for a later line (FDG, not registered):
  fast_deck_guard speed gate 520 -> ~450 kcas and/or g_burst 1.0 on the steep branch, in every mode.
- 05:45 PAT2 GATE (pat2_gate.txt): (a) Ga n 294 283-8-3X -> 284-8-2X, dpts +0.010, opp-CI [-0.069, +0.081], +6 / -5,
  deckL 2 -> 5 -> FAIL (CI lower < -0.03); (b) Gb n 128 +0.203 [+0.055, +0.375], +11 / -2 PASS; (c) 240 / 240 identical;
  (d) battery 120. GATE VERDICT FAIL -> PAT2 closed by its rule; FINAL cells (pat_fin2, pat_f1) never played. 4 of the 5
  Ga down flips and both Gb down flips are new hard-deck crashes (adv_21, mx_49 x2, mx_52, deck_14, deck_20) = the
  same steep high-speed dive class traced at 02:20.

## 11-25 05:50 PAT3 - pat_fag + steep-recovery fix (registered before any PAT3 game)
- Why: PAT2 pat_fag gains on low defenders (DEV +0.115, Gb +0.203) but adds high-speed dive deck crashes (DEV 5, Ga 4,
  Gb 2 new). Traced (02:20): -80 deg / 514 kcas, plain guard fires at ~5 kft, steep branch pulls at g_burst 0.8 (too
  slow, ~12 deg/s); fast_deck_guard (3,500 ft / 5 s) never fires below 520 kcas.
- Variants (mk_pat.py, on cmb1_a5rl7; children >= 7 only; vs pat_fag only children 7-9 differ):
    pat3_g   pat_fag + the 3 steep branches (aim +4,000) g_burst 0.8 -> 1.0
    pat3_s   pat_fag + fast_deck_guard speed gate 520 -> 450 kcas
    pat3_gs  both
- Cells (lab/results/finals_scratch/pat3_cells.py, salt 11254; us blue perch_offense): SCAN3 = pat_scan 160 (design) +
  crash panel 11 (= the PAT2 DEV / GATE cells where cmb1 won and pat_fag hit the deck; design data, base rows in pat2_*);
  D3 pat3_dev.txt 190 (deck_val 24 + deck_test 24 + a13 + a15 + a17 x 2 fresh + mx13 54 x 1); G3 pat3_gate.txt 220
  (adv12_v 24 + mut12_v 16 + bf12_v 36 + r2final10 40 + gapx_test 32 + adv_test 24 x 1 + deck_dev 24 x 2; none of these
  pools was ever a perch-attack cell file); FINAL = pat_fin2 (104) + pat_f1_cells (104), both never played; ID =
  pat_id_cells (240).
- Rules (pat3score.py; base cmb1_a5rl7): PROBE on SCAN3 (n 171) up >= 3, dn <= 1, deck_c <= deck_b, dHP >= 0 (<= 2 leads);
  DEV D3 dpts > 0, up > dn, deck_c <= deck_b + 1, dHP >= 0 (lead = top dpts); GATE G3 dpts >= 0, opp-CI lower > -0.03,
  dn <= up + 1, ID 240 identical, battery >= 117; FINAL F2 dpts >= 0 and F1 dpts >= 0.
- chain340 (one daemon, 4 workers, into the slot PAT2 freed); status lab/results/pat3_status.txt. Time box: not through
  FINAL by 11-27 18:00 = not adopted. If FAX shows the same crash residual, the steep fix is also a FAX2 candidate.
- 05:55 PAT3 cells drawn (pat3_dev 190, pat3_gate 220, panel 11 = the 11 PAT2 deck down flips; first draw run aborted
  on the panel assert before writing any file: the filter also caught opponent deck crashes, fixed to our L only, same
  seed stream); variants built + checked; chain340 detached 05:55.
- 06:31 AIM1 R1 (aim1_r1_read.txt, n 80 per tree): base cmb1_a5rl7 F +17.29; 1 / 64 genomes above it (aim1_032 +17.69,
  within noise), median genome ~+5, worst -34. Factor means: gun phase MG stable +5.1 vs none -3.7 (largest), PG lead +1.6
  vs pure -1.4; R1 corr -0.20, AA +0.18, others ~0. Reading: the current pass-1 law sits near the top of this law space vs
  the lab pool; R2 (top 16 incl. 15 below base) runs by rule (R2 F must beat base R2 F).

## 11-25 07:16 FAX / PAT3 closed; PAT4 (mild-sink gate in fast dives) - registered before any PAT4 game
- 06:27 FAX PROBE (fax_probe_n/p/b.txt): all three scenarios PROBE LEADS none -> FAX closed by rule (daemon done).
  n: fax_fa 0 flips (deckL 1 -> 2, dHP -2.7), fag / fgg -3 / +0. b: fa 0 flips, fag / fgg +1 / -0 (below up >= 2).
  p: fa / fag / fgg all +20 / -6, dpts +0.263 [+0.094, +0.469], dHP +15.6, deckL 5 -> 8 -> fails dn <= 1 and deck.
  fgg rows == fag rows in all 327 games (the gun twin never fired). FAX DEV / GATE / FINAL cells never played.
- 07:05 PAT3 PROBE (pat3_probe.txt, n 171 = scan 160 + crash panel 11): pat3_g +20 / -9, pat3_s +19 / -10, pat3_gs
  +20 / -7 (dpts +0.228 [+0.054, +0.379], deckL 16 -> 11) -> all fail dn <= 1 -> PAT3 closed by rule (daemon stop).
  Panel W: pat_fag 0 / 11, pat3_g 2, pat3_s 2, pat3_gs 4 -> the steep-branch g / speed-gate edits do not fix the
  residual. PAT3 DEV / GATE / FINAL cells never played.
- 07:10 residual traced (design data, deck_01 s3355986337 perch attack): pat3_gs L hard_deck 29.5 s, base W 160 s.
  Identical to 21 s (both -88 deg, 600 kcas, 9 kft chasing a vertical diver). 22 s: base fast_deck_guard -> steep
  recover_fast_dive (aim foe +4,000); pat3_gs fast_deck_guard -> recover_fast_dive_lo, because the mild-sink test
  inverter(low_altitude 1,000 / 6 s) passes at 7.9 kft / ~1,000 fps sink, and its aim (foe +1,500 = below us) keeps the
  nose down 1 s; 23 s the new deck_stab trigger (1,500 / 5 s) pre-empts with the stable-mode steep branch while the foe
  passes behind (ATA 88-122 deg): pitch -45 -> -60, crash at 1.5 kft. Cause = the mild-sink split misclassifies a fast
  steep dive (linear 6 s lookahead << pull-out distance at 600 kcas).
- PAT4 micro (design data only: the 12 PAT3 crash cells, lab/results/pat4_micro.jsonl; picks <= 2 variants for the
  screen): mk_pat.py on pat_fag, children >= 7 only:
    pat4_nf    fast_deck_guard without the _lo branch (always steep)
    pat4_la10  mild-sink test lookahead 6 -> 10 s (children 7-9)
    pat4_sl    _lo branch also needs inverter(above_fighting_speed 520)
    pat4_nfns  pat4_nf + deck_stab steep action without mode stable
    pat4_lasl  pat4_la10 + pat4_sl
  Then SCREEN (design) on pat_scan + pat3_panel (n 171). The strict probe rule (dn <= 1) has closed PAT / PAT2 /
  PAT3 / FAX-p with net flips +11..+15 each; for PAT4 the screen only picks the lead: qualify iff up - dn >= 5,
  deck_c <= deck_b, dHP >= 0; lead = highest (up - dn, then dHP). Decisions on UNTOUCHED cells with the PAT rules:
  DEV pat3_dev (190; dpts > 0, up > dn, deck_c <= deck_b + 1, dHP >= 0), GATE pat3_gate (220; dpts >= 0, CI lower >
  -0.03, dn <= up + 1) + ID pat_id_cells (240 identical) + battery >= 117, FINAL pat_fin2 + pat_f1_cells (dpts >= 0
  each). Rows pat4_*; scorer pat4score.py (= pat3score.py on those rows).
- FAX2p (perch defence, child 6): the same mild-sink gate fix applies to pdef's 2 _lo branches. Variants fx2_pa (FAX
  fa on child 6 only; its pdef rows = fax_fa rows) and fx2_pl (fx2_pa + the PAT4 lead's gate fix on child 6), screen on
  fax_sp (design, same lead rule as PAT4), then DEV fax_dp / GATE fax_gp + fax_id / FINAL fax_fp with the FAX rules.
  Registered here; launched after the PAT4 micro picks the gate fix.
- 07:29 PAT4 MICRO (design, 12 crash cells; base W 12 by selection): W pat_fag 0, pat3_gs 5, pat4_nf 3, pat4_la10 5,
  pat4_sl 3, pat4_nfns 4, pat4_lasl 6. No variant removes the residual; deck_01 s3355986337 crashes at 30 s in all 7,
  and base itself bottoms at 1,031 ft there (31 ft margin) -> the panel W are mostly base near-misses (selection), the
  recovery is marginal for every tree in a 600 kcas vertical dive with the foe passing behind. Screen picks (by rule
  above): pat4_lasl, pat4_la10 -> chain342 (screen -> DEV / GATE / FINAL on the untouched PAT3 cells).
- FAX2p screen variants: fx2_pa (rows = fax_fa), fx2_pla, fx2_plasl (mk_fx2.py, child 6 only, validator pass) ->
  chain343 (screen -> DEV fax_dp / GATE fax_gp / FINAL fax_fp / ID fax_id + battery; scorer fx2score.py; same lead rule
  as PAT4: up - dn >= 5, deck_c <= deck_b, dHP >= 0). Both launched 07:3x. Time box as FAX (11-27 18:00).

## 11-25 12:31 restart after the 08:33 power-off (new session)
- System log: orderly power-off 08:33:54 (User32 1074 via RuntimeBroker), boot 12:21. All jobs died at 08:33. The AIM1
  daemon outlived its league child for a moment and logged "daemon stop: DEV no lead 08:33" on 118 / 800 DEV rows: FALSE
  (aim1_dev.txt empty). Fix: every daemon league call now stops on a non-zero league exit (chain333 / 334 / 338 / 342 /
  343: `if ($LASTEXITCODE -ne 0) { Log "stop: league exit ..."; exit 1 }`; league.py exits 0 only when every planned
  game is in the file). Originals in the session scratchpad. A relaunch resumes (league.py skips games already in OUT).
- 12:33 relaunched (detach.ps1 from the PowerShell tool): chain333 (PDT3 screen, 236 left) + chain334 (PDT3 daemon),
  chain342 -V pat4_lasl,pat4_la10, chain343 -V fx2_pla,fx2_plasl, chain338 (AIM1 DEV resumes 118 / 800).
- 12:39 PAT4 SCREEN (pat4_screen.txt, n 171): pat4_lasl QUALIFY, pat4_la10 QUALIFY (+16 / -9, dpts +0.123, dHP +10.5,
  deckL 16 -> 9) -> SCREEN LEAD = pat4_la10 -> DEV on pat3_dev running.
- b2b loss map (own read, all unique back_to_back rows of the current b2b tree = os1f_xp19 / cmb1_a5rl7 / rc3_b2b9,
  n 3,804, pools of mixed hardness): L % cell 0 blue 14.0 / red 21.4, cell 1 10.9 / 8.9, cell 2 4.4 / 0.4, cell 3
  4.7 / 3.1; 135 of ~260 L in cell 0, median L time 32 s, health_zero. FINAL b2b: 15 L = seed 3274232712 blue (c0) x 6
  opponents + 3763793225 red (c1) x 5 + 4 deck crashes (c2 / c3). Real 11-18 WhoAmI c0 L = pass-1 aim (foe 0.6-2.3 deg
  vs ours 3.6-4.8). Same head-on precision gap as butterfly -> any AIM1 law that passes is a b2b candidate next.
- 13:18 FX2p CLOSED at screen (fx2_screen.txt, fax_sp n 160): fx2_pa +20 / -6 dpts +0.263 dHP +15.6 but deckL 5 -> 8
  (fails deck_c <= deck_b); fx2_pla = fx2_plasl +16 / -13 dpts +0.056 deckL 5 -> 9. The PAT4 gate fix (lookahead 10)
  does not carry to pdef child 6. FX2 DEV / GATE / FINAL cells (fax_dp / gp / fp / id) never played.
- 13:45 PDT3 SCREEN (pdt3_probe.txt, n 160): PROBE LEADS none by its rule (dn <= 1). Rows: pdq_03 (def_break_lag
  floor-5000 twin) +15 / -4 dpts +0.206 [+0.056, +0.375] dHP +12.2 deckL 5 -> 1; pdq_07 (q06 with floor 3500) +8 / -3
  +0.094 dHP +8.4 deckL 1; pdq_09 +7 / -3; pdq_10 +17 / -15; q11-q13 never fire (identical rows); q02 / q04 / q05 /
  q06 / q08 clearly worse (-0.22..-0.28).

## 11-25 13:50 PDT3b - PDT3 leads by the PAT4 screen rule (registered before any PDT3b game)
- Why: the strict probe rule (dn <= 1) has now closed PAT / PAT2 / PAT3 / FAX-p / PDT3 leads with net flips +11..+15;
  PAT4 (07:16) switched to the lead-only screen rule. Same switch for PDT3 (post-hoc for the screen only; the screen
  is design data and only picks what goes to DEV).
- Leads (rule: up - dn >= 5, deck_c <= deck_b, dHP >= 0; <= 2 by (up - dn, dHP)): pdq_03 (11, +12.2), pdq_07 (5, +8.4).
- Decisions unchanged from PDT3 (pdt3score.py dev / gate / final on the UNTOUCHED cells pdt_dev_trap + pdt_dev_broad /
  pdt_gate_a + pdt_gate_b + pdt_id_cells + battery / pdt_fin2 + pdt_f1_cells). chain344 = chain334 reading
  lab/results/pdt3b_probe.txt, 4 workers; status lab/results/pdt3_status.txt.
- 13:55 AIM1 MECHANISM CHECK (own, design cells = aim1_r1 80, labwin.py 20 s, scratchpad mech/; mechsum.py): pass-1
  window (us / foe): base cmb1_a5rl7 entry ATA 4.0 / 9.7, window ATA 6.3 / 11.7, < 2 deg share 0.20 / 0.09, HPd20
  +17.3; aim1_051 3.3 / 10.2, 8.5 / 13.0, 0.14, +15.9; aim1_018 5.8, 7.5, 0.07, +17.0; aim1_042 8.1, 8.1, 0.03, +14.6.
  Mirror (vs cmb1 x 8): base 2.5 / 2.5 deg, 051 3.1 / 3.1 (+1.9 HP), 018 5.2 / 3.0 (-8.7), 042 5.1 / 2.7 (-9.6).
  -> the R2 leads do NOT improve the pass-1 aim (the underlying cause); R2 fitness edge = selection noise. Lab sa1 foes
  aim worse than us (window 10.2 vs 5.6 deg) -> lab fitness barely rewards precision. AIM1 DEV left to finish by rule.

## 11-25 13:55 HG - head-on gun-window soft law (micro-probe, design cells only)
- Source: the 11-18 4-deg plateau probe tested only small window aim offsets (100 / 200 ft) at g_burst 1 / g_full 20
  and concluded "keys at their limits". The lab adaptive stand-in (lab/reds/red_adaptive_like_v4.yaml), fitted to a
  real precise aimer, holds 0.9-2.9 deg with the OPPOSITE setting: in_gun_envelope 3500 / 12 -> pure, g_burst 0,
  aim +750, default g_full (doctrine 50). Never tested on our tree.
- Variants (lab/r2_tools/mk_hg.py, cmb1_a5rl7 + one bfly_mode node before bf_turnin: elapsed < 20, is_head_on 120,
  in_gun_envelope 3500 / 12, closing 300 -> pure, g_burst GB, aim AA): hg750 (750, 0), hg400 (400, 0), hg1200
  (1200, 0), hg750s (750, 0.5). Validator pass.
- Micro-probe on aim1_r1 (design, spent): labwin 20 s -> pass-1 window stats + HPd20 vs base rows above. Go to a
  registered DEV only if a variant cuts our window ATA AND raises HPd20 (all and mirror); otherwise HG closed.
- 14:00 AIM1 DEV FAIL (aim1_dev.txt, n 200 full games): aim1_051 -0.170 [-0.340, +0.000] +14 / -25; aim1_018 -0.220
  +15 / -30; aim1_042 -0.095 +17 / -23 (sa2 parts all < 0) -> DEV LEAD none, AIM1 CLOSED (matches the mechanism check:
  the leads aim worse). GATE / FINAL cells (aim1_ga / gb / f3 / id, sa3, fin3) never played -> still fresh.
- 14:01 PAT4 DEV PASS (pat4_dev.txt, pat3_dev n 190): pat4_la10 168-0-18-4X -> 178-0-11-1X dpts +0.158 [+0.047, +0.273]
  dHP +6.4 flips +14 / -4 deckL 11 -> 9 -> GATE (pat3_gate 220 + pat_id_cells 240 + battery) running (chain342).
- 14:20 HG hg750 probe (design aim1_r1, n 80): window ATA 6.3 -> 8.3, < 2 deg share 0.20 -> 0.11, HPd20 +17.3 -> +9.5,
  mirror -0.8 -> -4.7 -> worse; the stand-in law does not transfer. hg400 / hg1200 / hg750s still running (record only).
- 14:25 PX (precise-aimer proxy check, scratch px_cells 24 seeds, 20 s): vs px_t0 (bf_turnin aim 0) us / foe entry
  2.1 / 2.7, window 3.4 / 6.7, HPd20 +15.1; px_t500 (-500) 3.0 / 4.0, +1.0; mirror 2.1 / 2.1, -0.1. -> the -1,500 ft
  turn-in IS the better pass-1 law (nose-on turn-in aims worse); lab mirror already reaches ~2 deg. The real 4-9 deg
  entry comes from the foe's approach geometry (crossing passes), not from our turn-in. No proxy adopted.

## 11-25 14:30 DX - deck recovery with the foe behind (registered before any DX game)
- Trace (FINAL b2b, now spent for cmb1: bb_01 s3758155854 blue c2, scratch b2b/bb01.acmi): won pass 1 (dealt 73,
  took 0), pull-out from -83 deg at 4.7 kft to 2.1 kft; at 28-31 s the foe is 1 kft below and BEHIND (ATA 117-127):
  recover_deck_stab_lo / recover_hard_deck (pure, aim above the foe) turn toward the foe behind us and push the nose
  down (pitch -37 -> -58 at 2.4 kft) -> hard deck 31.8 s at 100 HP vs 26.5. Same mechanism as the PAT2 / PAT4 residual
  (deck_01: foe passes behind, ATA 88-122, pitch -45 -> -60). FINAL b2b: 4 of 15 L are such crashes after a won
  pass 1 (c2 / c3); all-history b2b / bf crash L of the current tree: 13 cells (rare there; perch pools have more).
- Variants (lab/r2_tools/mk_dx.py, cmb1_a5rl7, all 40 recover_* actions in top children 0-9): selector[ nose_far(ATA)
  -> extend aim_above_ft AIM (origin = own altitude) g_burst 0.8, original ]: dx_a3 (3000, 90), dx_a15 (1500, 90),
  dx_a3w (3000, 120). Extend cap 60 s / game: spent -> original action flies.
- MICRO (design, lab/_chk/dx_micro.txt n 30 = 13 b2b / bf crash cells + 12 PAT4 micro perch-attack cells (base W by
  selection) + 5 pdt_scan pdef crash cells): base + 3 -> lab/results/dx_micro.jsonl. Picks <= 2 for the SCREEN iff crash
  L fixed >= 4 of the 18 base crash L and no new crash in the 12 PAT4 cells.
- SCREEN (design, base rows exist for most): pat_scan 160 + pdt_scan 160 + fax_sb 87 + fax_sn 80 -> per scenario
  flips / dpts / deck; lead rule = PAT4 screen rule per scenario (up - dn >= 5 overall, deck_c <= deck_b each,
  dHP >= 0). DEV / GATE / FINAL would need fresh cells (registered at the screen read).
- 14:50 DX CLOSED at micro (dx_micro.jsonl partial 74 / 120, dxscore.py): dx_a3 b2b crash cells 0-8 -> 0-8 (deckL 8 ->
  8), bf -1 flip, perch attack +0 / -4 (deckL 5 -> 8); dx_a15 worse (bf deckL 1 -> 3, patt 0 -> 4). Trace dx_a3 bb_01:
  the extend branch fires at 18 s (pitch -83, 4.7 kft, foe behind ATA 96): extend accelerates 405 -> 514 kt and pulls
  out more slowly than pure aim +4,000 -> crash at 24.5 s (base 31.8 s). extend is not a recovery law; the base
  steep branch is the better pull-out. No screen run; DX screen / later cells never played.
- 14:55 HG CLOSED (micro, design aim1_r1 n 80, 20 s): window ATA / < 2 share / HPd20 (mirror HPd20): base 6.3 / 0.20 /
  +17.3 (-0.8); hg400 7.7 / 0.10 / +11.0 (-1.6); hg750 8.3 / 0.11 / +9.5 (-4.7); hg750s 8.3 / 0.11 / +9.7 (-7.1); hg1200
  8.9 / 0.09 / +7.2 (-15.1). Monotonic: any soft / biased gun-window law is worse than gun_track (g_burst 1, g_full 20,
  track window). Butterfly gun-window lever closed again (now from both sides: harder 11-18, softer 11-25).

## 11-25 15:35 AUDIT + H1 P1B (butterfly pass-1 azimuth, real-path bench) - registered before any P1B game
- AUDIT written: lab/AUDIT_1125.md (failed-line table, shared causes A-E, firecheck + bench verification, eval audit).
- PB bench DONE: lab/r2_tools/playback.py (our tree closed loop vs the foe's RECORDED real path) + pbbatch.py.
  os1f_xp19 vs real 11-24 GH_StR bf s3483118924 reproduces our real flight with zero divergence (20 s) and the exact
  pass-1 damage (69.8 / 54.4). Bench ID on 44 real bf games x 5 past builds: pass 1 identical in all builds (first
  divergences 18-21 s = pass 2) -> any build is valid for pass-1 bench work. Fixes: Match drives opponents via
  step_physics() at 120 Hz; server colors Grey / Orange (side from IC); server CAS m/s; 30 Hz real grid (read at 0.1 s).
- Mechanism (44 real bf games, scratchpad realp1.py): our pass-1 error is AZIMUTH (window az median 7.8 deg vs foe
  2.1); elevation small (2.5 vs 3.4). 3 s before the 3,000 ft entry we are still 17-26 deg off at ~7,000-7,600 ft
  (still in bf_turnin); ho_pure (mode stable = level-priority roll) has 6.5 -> 3 kft (~2.5 s) to null it and does
  not. Pass-1 HP lost / dealt median 61 / 57.
- Hypothesis: the stable law's level-priority roll nulls azimuth too slowly after the turn-in hand-off; a law that
  rolls freely (no stable), leads the rotating LOS, or hands off earlier enters the window closer to nose-on.
- Variants (lab/r2_tools/mk_p1.py, bfly_mode child 4 only; ho_pure is pass 1 only, ho_reg2 sits above it from 20 s):
  p1_ns (no stable), p1_ld3n / p1_ld5n (no stable + lead 0.3 / 0.5 s), p1_ld3 (stable + lead 0.3), p1_h8 (hand-off
  8,000 ft), p1_h8n (h8 + no stable). Base cmb1_a5rl7.
- Bench set: 32 unique real bf games (scratchpad pb_bf_u.txt; 44 deduplicated on identical pass 1). DESIGN = foes
  gh_str, wild_turkey, friendly_na; HOLDOUT = the_chase, whoami (never looked at per variant before the lead is fixed).
  Metrics per game (aimlib.p1, 16 s runs): our window ATA, entry ATA, pass-1 HP dealt (valid: the foe path is real);
  HP lost reported only (biased: the recorded foe nose does not re-aim at a moved us).
- SCREEN rule (design): qualify iff median our window ATA <= base - 1.0 deg AND mean dealt >= base + 2 HP AND no game
  with entry ATA worse by > 3 deg; lead = largest window-ATA cut. HOLDOUT: lead must cut median window ATA >= 0.5 deg
  and not lower mean dealt. Then closed loop (non-inferiority, the lab cannot show the gain): bf DEV on fresh cells
  (n >= 400, sa1 strong aimers + fresh generic): dpts / g >= -0.02, opp-CI lower > -0.08, dHP >= -2, deckL <= base + 2;
  identity on all non-bf cells; battery >= 117; untouched bf FINAL (n >= 300) dpts / g >= -0.02. All PASS -> reported
  as the P1B build (adoption = user's call; real scrim is the decisive check).
- Budget: bench round 1 (6 variants) + at most one refinement round (<= 4 variants around the lead), stop by 11-25
  20:00 if no design qualifier; lab closed-loop <= 6 h.
- 15:40 P1B closed-loop cells fixed (all never played by any tree, AIM1 / BFA registrations): DEV = aim1_ga (294:
  vbroad7 + pda2 + pda3) + aim1_gb (192: sa3 held-out strong aimers) = 486 bf; ID = aim1_id (216 non-bf); FINAL =
  aim1_f3 (208: fin3) + bfa_gate (332) = 540 bf. Base = cmb1_a5rl7 rows played on the same cells. league.py --fast.
- 15:44 PAT4 GATE PASS (pat4_gate.txt): (a) pat3_gate n 220 205-0-15 -> 210-0-10, dpts +0.068 opp-CI [+0.000, +0.138],
  dHP +4.6, flips +6 / -1 (u_yoyo_2 s3448006537 blue W -> L hard_deck), deckL 10 -> 5; (c) 240 / 240 identical;
  (d) battery 120. -> FINAL (pat4_f2 on pat_fin2 + pat4_f1 on pat_f1_cells) running (chain342).
- 15:45 P1B partial screen (design, 13 games, scratchpad pb_p1b.jsonl): p1_h8n window ATA 8.2 -> 5.0, entry 7.1 -> 3.7,
  dealt +15.6; az cut in 13 / 13, dealt >= base in 13 / 13; el +1.5-2 deg on the late-entry seeds. ns alone 10.6 and
  h8 alone (stable from 8 kft) 33.0 are WORSE -> the gain needs both (earlier hand-off + free roll). Refinement round
  (registered now, <= 4): p1_h7n, p1_h9n, p1_h8ng (h8n + g_full 30), run on the same 32 games after round 1.
- 15:50 P1B SCREEN (design 20 games, pbscore.py; rounds 1 + 2): base window 8.15 / entry 6.95 / dealt 50.4.
  QUALIFY: p1_h9n 2.83 (-5.32) / 2.10 / +14.6, worst entry -1.6; p1_h8n 4.83 (-3.32) / 3.65 / +14.5, worst -0.5.
  No: h7n -0.63, h8ng +0.67, ld3 +0.14, ns +2.34, ld3n +2.48, ld5n +2.55, h8 +24.9 (stable from 8 kft fails).
  LEAD (rule: largest window cut) = p1_h9n. Disclosed caveat: open-loop validity falls with path change. The foe's
  recorded window ATA to us is 4.4 (base) / 9.4 (h8n) / 15.3 (h9n) deg (~330 / ~540 ft off his real nose line at
  ~2 kft), so the bench "HP lost" drop (-13.6 / -38.4) is NOT a claim. A real foe re-aims. Our < 2 deg window share
  is 0 -> 0.25 (h8n) / 0.29 (h9n), measured against the foe's real position.
- 15:55 P1B HOLDOUT PASS (the_chase + whoami, 12 games, read after the lead was fixed): p1_h9n window 8.22 -> 3.22
  (-5.00), entry 7.20 -> 2.05, dealt 46.3 -> 66.3 (+20.0), worst entry -0.7. (h8n -4.37 / +20.4 also; record only.)
  -> chain345 -L p1_h9n -W 3 launched 15:55 (DEV aim1_ga + aim1_gb -> GATE aim1_id + battery -> FINAL aim1_f3 +
  bfa_gate; status lab/results/p1b_status.txt).
- 16:14 P1B closed-loop MECHANISM (design aim1_r1 n 80, labwin 20 s, scratchpad mech/p1_h9n.jsonl; record only, not a
  criterion): base -> p1_h9n, us / foe. sa1 48: window ATA 5.6 -> 4.2 / 10.2 -> 9.9, az 4.4 -> 2.6, < 2 deg 0.22 ->
  0.32, dealt 57.5 -> 61.6, HPd20 +17.0 -> +22.6. scan 24: window 9.2 -> 6.3, dealt 44.2 -> 55.0, HPd20 +23.8 -> +26.9.
  Mirror vs cmb1 8: entry 3.2 -> 1.4, window 2.5 -> 3.3, HPd20 -0.8 -> +1.9. All 80: HPd20 +17.3 -> +21.8, dz +365 ->
  +139 (we arrive closer to the foe's altitude). Reactive foes agree with the bench direction (smaller in size).
- 16:20 scheduling: PDT3b league workers set BelowNormal (P1B has the largest ceiling; PDT3b keeps running, only its
  order changes). The h8n closed-loop mechanism run (record only) was stopped at 8 / 80 to free CPU.
- 16:22 PAT4 FINAL PASS (pat4_final.txt): F2 pat_fin2 n 104 103-0-1 -> 103-0-1, dpts +0.000 [-0.087, +0.087], flips
  +1 / -1 (bb_07 s2170510261 blue W -> L hard_deck), deckL 0 -> 1; F1 pat_f1_cells n 104 103-0-1 -> 104-0-0, +0.029
  [+0.000, +0.087], deckL 1 -> 0. => pat4_la10 (children 7-9, perch attack deck guards: mild-sink lookahead 6 -> 10 s)
  PASSES DEV / GATE / FINAL. Points per pairing (x2 perch-attack games): DEV +0.32, GATE +0.14, FINAL +0.03 (F1+F2).
- 16:20 real b2b (300 real games 11-15..11-24, bench reproduces 9 / 10 sampled exactly with cmb1): 254-3-43. Pass 1
  is NOT a b2b weakness: window ATA us / foe c0 5.6 / 11.5, c1 5.7 / 13.1, c2 4.5 / 19.0, c3 5.2 / 13.9; pass-1 HP
  lost / dealt ~31 / 60-72 in every cell. The 43 real L come later (pass 2+). R3-era bf files (10-25..29) are not
  bench-usable (base diverges 0.3-2.4 s: other engine / build).
- 16:24 chain345 relaunched -W 5 (resume, 190 / 588 ga rows) after PAT4 freed 4 workers.

## 11-25 16:27 H2' B2C-gs real-path bench (b2b pass-2 gun law) - registered before any B2C bench game
- Real b2b losses (scratchpad bbloss.txt, 300 real games): family A = strong aimers, pass 1 an even 60-83 HP trade,
  then the foe wins pass 2 at 25-38 s (our window ATA 8-18 vs foe 6-10 deg, our node gun_track); family B = long
  low-slow fights (press_always ~210 kt, ATA 70-87 deg, foe ~2 kft below) vs war_machine / falling_is_rock / turkey.
- b2c_gs (mk_b2c.py: elapsed >= 20, head-on 150, gun envelope 3,950 / 30, closing 300 -> pure stable aim 0, before
  gun_track) changes only the last ~2 s before the pass-2 window, so the open-loop bench is roughly valid there
  (b2c_la7 / td1 change pass 1 / the first second -> not bench-valid, lab only).
- Bench set: every unique real non-W b2b game + 60 W (Random(1127)) of the 259 unique (scratchpad pb_bb_gs.txt),
  45 s runs, base cmb1_a5rl7. Metric: first pass after 20 s (aimlib.passes): our window ATA, HP dealt / lost;
  only games where base and gs diverge no earlier than that pass's entry - 3 s count.
- SCREEN rule: gs goes to a closed-loop lab DEV iff median pass-2 window ATA <= base - 1.0 deg AND mean pass-2
  dealt >= base + 2 HP on the valid games (n >= 20). Else B2C-gs closed at bench.
- 16:32 P1B lead SCOPE FIX (code review, before any DEV row was read): p1_h9n widens ho_pure to 9 kft at ALL times;
  after 20 s that pre-empts level_descend (9-7 kft, foe below; the P2 fix) in head-on approaches. Hypothesis = pass 1
  only -> p1_h9np (mk_p1.py p9): bf_turnin to 9 kft (already NOT elapsed 20) + new ho_p1 (NOT elapsed 20, head-on 150,
  9,000-3,000 ft, closing 600, pure g_full 20 aim 0) before an untouched ho_pure; after 20 s the bfly tree = base.
  Bench check: p1_h9np = p1_h9n on 32 / 32 real games (all pass-1 numbers, divergence, 16 s HP; only the node label
  differs). chain345 relaunched -L p1_h9np -W 5 (base ga rows 294 / 294 reused; the h9n DEV rows are not used).
- 16:47 B2C-gs BENCH CLOSED (bbgs.py, scratchpad pb_bb_gs.jsonl): valid 56 (skipped: 25 no pass 2 inside 45 s,
  17 base off the real path, 0 cand early). Pass-2 window ATA median 10.02 -> 9.04 (needs <= 9.02), dealt 24.0 -> 25.6
  (needs +2) -> CLOSED by rule. Per game bimodal: big gains where base pass-2 ATA was ~20 deg (gun_track not
  nulling a large error: 20.8 -> 3.5, 21.0 -> 3.7, 24.6 -> 4.5) and big losses where it was small (6.6 -> 25.4,
  6.1 -> 18.3, 1.9 -> 13.2). Post-hoc pattern only (record, not pursued now): a stable twin gated on a large ATA.
  b2c_la7 / b2c_td1 are not bench-valid (they change pass 1 / the first second); lab screens deferred behind the
  P1B and PDT3b gates (CPU).
- 16:51 REAL bf record + per-pass (scratchpad bfloss.py, 32 unique real games): 15-0-17. Pass 1 an even trade
  (~60 / 55 HP); losses are decided at pass 2 (24-35 s), our window ATA 12-21 vs foe 7-12 deg. Bench ID of the 8
  11-24 22:0x / 22:24 games: cmb1_a5rl7 reproduces them (div None), os1f_xp19 diverges at 18-33 s (= P2 at pass 2)
  -> those were real cmb1 games. Same two teams: cmb1 6-0-2 (the_chase 2-2, wild_turkey 4-0; pass-2 ATA 1.3-7.1 deg)
  vs os1f-era 4-0-8 (the_chase 11-23 0-4, wild_turkey 11-19 + 11-23 4-4; pass-2 ATA 12-21 deg in the L). Small n,
  same direction as the FINAL / FINAL2 lab gain of the P2 part.
- 16:51 REAL perch since 11-14 (127 games, scratchpad realpp.py): attack 52-2-10, defence (perch_offense red
  11-3-10 + perch_defense 30-4-5); every L is health_zero, NO real deck crash -> the deck-trap lines (PAT4 / PDT3b)
  fix a lab-pool pattern absent from the real record; their real value is small (kept: they passed untouched gates).
- 17:21 P1B DEV PASS (p1b_dev.txt; aim1_ga 294 + aim1_gb 192, never played before): p1_h9np vs cmb1_a5rl7 n 486
  374-12-100 -> 402-6-78, dpts +0.160 / g opp-CI [+0.004, +0.310] (= +0.64 points / pairing in bf), dHP +1.6, flips
  +82 / -54, deckL 0 -> 0. Parts (record only): ga (vbroad7 + pda) +0.173 [-0.020, +0.367] dHP -3.1; gb (sa3 held-out
  strong aimers) +0.141 [-0.109, +0.380] dHP +8.7. The non-inferiority gate is passed with a positive CI: the lab
  sees part of the gain too. -> GATE (aim1_id 216 both trees + battery) running.

## 11-25 17:23 MERGE fz_p1pat - registered before any fz game
- fz_p1pat = cmb1_a5rl7 + p1_h9np child 4 (bfly_mode) + pat4_la10 children 7-9 (perch-attack deck guards)
  (mk_merge.py; disjoint ownership asserted). pat4_la10 alone = cmb1 + PAT4 (no merge needed).
- Checks: (i) MERGE IDENTITY on lab/_chk/fz_merge_cells.txt (106: 30 p1b_ga bf cells, all differ from base; 40
  pat3_gate perch-attack cells, 30 where pat4_la10 != base + 10 same; 36 aim1_id non-bf): every row = its owner's row
  (mergecheck.py vs p1b_ga / pat4_g / p1b_id); (ii) battery >= 117.
- Verdict: fz_p1pat = the strongest validated build iff the P1B FINAL PASSES and (i) + (ii) pass. If the P1B FINAL
  fails: pat4_la10 (PAT4 passed DEV / GATE / FINAL). Fallback in every case: cmb1_a5rl7 (live, frozen checkpoint).
  PDT3b (pdef child 6) joins only if it passes its own DEV / GATE / FINAL; then the 2 x 2 is checked the same way.
- 17:57 MERGE spec fix (before the complete read): 5 of the 36 aim1_id cells are perch ATTACK (blue
  perch_offense = children 7-9 = pat4_la10's), but the 17:23 entry compared all 36 against cmb1 rows -> 2 of them
  "differed" (bf_03 s2856608728, bf_15 s153446182: fz W 58.3 / 105.2 s vs cmb1 W 105.3 / 144.5 s). Owner fix: pat4_la10
  played those 5 (lab/_chk/fz_merge_pa5.txt -> lab/results/fz_merge_pa5.jsonl); cmb1 is compared on the 31 non-attack
  aim1_id cells only. Partial read: p1_h9np 30 / 30, pat4_la10 45 / 45, cmb1 26 / 26 identical (5 left, p1b_id running).
- 18:22 P1B GATE PASS (p1b_gate.txt): p1_h9np ID 216 / 216 paired rows identical, battery 120 / 120 -> FINAL (aim1_f3 +
  bfa_gate, base + lead) running in chain345.
- 18:26 MERGE IDENTITY PASS, fz_p1pat 106 / 106 cells = owner rows (p1_h9np 30 bf, pat4_la10 45 perch attack,
  cmb1_a5rl7 31 other incl. 5 neutral). mergecheck.py bug found + fixed on the way: neutral league rows carry no
  "scenario" key and load() skipped them silently (first read showed 26 / 31); now defaults to neutral_duel and FAILs
  when any merged row has no owner row. rc3score / gate scorers key r.get('scenario') -> unaffected.
  fz_p1pat battery queued after batt_p1_h9np (done) -> batt_fz_p1pat.
- 18:34 fz_p1pat battery 120 / 120 (40-0-0, mean HP diff +88.44 = cmb1's; batt_fz_p1pat.json) -> merge checks
  (i) + (ii) PASS. fz_p1pat verdict now waits only on the P1B FINAL (aim1_f3 + bfa_gate, running).

## 11-25 19:10 REAL SCRIMS 3 (D:/새 폴더/acmi_scrim_agent_3, 40 games 17:02-18:45) - own study, no gate change
- Build: cmb1_a5rl7 (bench div None on 20 / 23 bf / b2b / neutral files; os1f_xp19 diverges at 17-27 s in bf).
- Record 30-0-8-2X: b2b 4-0, bf 12-4, neutral 10-0-0-2X, perch attack 3-1, perch defence 1-3. With scrims 2
  (11-23 / 24, 100 games, mostly os1f): perch defence 3-9 (5 unique games: scrims reuse 2 seeds), bf 22-22, neutral
  44-5-7X, perch attack 9-3, b2b 16-0. GH_StR = 6 of the 9 cmb1-era non-wins.
- bf L: GH_StR x 3 at 108-110 s, lost by 2.4 / 8.4 / 3.6 HP after an even pass 1 (we take 55-70, deal 54-58, our
  window 6.3-9.1 deg vs his 0.2-2.4); WT s225096538 18:07 pass 2 (ours 10.3 vs 5.8 deg). WT changed 17:21 -> 18:07
  (same seeds, our cmb1 pass-1 window 6-9 -> 1.7-4.9 deg; cmb1 reproduces both).
- P1B REAL-PATH HOLDOUT (bench, files that did not exist at P1B design; 16 bf, 4 teams incl. Friendly_NAVER never
  used): pass-1 dealt cmb1 51.1 -> p1_h9np 64.9 HP / game (mean), window median ~6.6 -> ~3.2 deg; vs GH_StR window
  6.3-9.1 -> 1.4-3.9, dealt 54-62 -> 58-79. Bench HP lost not claimed (recorded foe nose does not re-aim). Supports the
  P1B mechanism; the decision stays with the closed-loop P1B FINAL (running).
- Neutral GH_StR s1917832445 red: os1f W 146 s (11-23, 11-24 13:17) -> cmb1 X 300 s (11-24 22:08, 11-25 x 2). Real
  paths identical to 45.0 s; ours diverges first at 45-46 s in recover_hard_deck (the lo_a5 node), foe at 65.9 s ->
  a lo_a5 effect on this cell. Other GH_StR neutral cells: s3983 W 90 -> W 213, s3683 W 300 (HP) -> W 241 kill,
  s3824 identical. Late geometry of the X: we are the closer (in-band ATA < 40 for 20.9 s in 60-180 s, min 21.3; after
  180 s min 32.6, foe min 69) but never < 30 in band. The os1f-era X (The_Chase x 3, LOVEATTACK) are level low turns,
  both 41-70 deg (the lo_a5 target). One real cell only: no neutral change from this alone.
- 19:17 PDT3b DEV FAIL (pdt3_dev.txt, complete: d1 432 = 144 x 3, d2 504 = 168 x 3): pdq_03 pooled n 312 +0.010
  [-0.077, +0.092] flips +8 / -7 (d1 trap -0.0x, d2 +0.071); pdq_07 +0.010 [-0.067, +0.081] +7 / -6 (deckL 4 -> 1) ->
  DEV LEAD none, PDT3 closed, cmb1 pdef stays. 2 x 2 (PAT4 x PDT3b) not needed: only PAT4 passed; the combination is
  fz_p1pat (P1B + PAT4), merge-verified, waiting on the P1B FINAL.

## 11-25 19:22 H2'' P2H - bf pass-2 hand-off range (real-path bench screen; registered before any P2H game)
- Why: cmb1-era real bf L = pass 2+ vs strong aimers (The_Chase 11-24 22:02 x 2, WT 18:07) and GH_StR long fights
  decided by small margins; P1B showed the head-on hand-off RANGE is the live lever (pass 1: bf_turnin -> ho at 9 kft).
  Pass-2 analogue: ho_reg2 (elapsed >= 20, HCA >= 120, closing >= 600) starts at 6.5 kft; head-on at 9-7 kft
  level_descend (aim 2,000 ft under the foe) flies first.
- Variants (mk_p1.py r8 / r9, cmb1_a5rl7 child 4 only, one value each): p2h8 (ho_reg2 outer 6,500 -> 8,000), p2h9 (-> 9,000).
- Bench files: every cmb1-flown real bf replay = acmi_scrim_agent_3 bf 16 + acmi_scrim_agent_2 bf from 11-24 22:00
  (10) -> scratchpad pb_p2h.txt (26). pbbatch dur 45, trees cmb1 + p2h8 + p2h9.
- Rule (bbgs.py, pass 2 = first lab pass after 20 s): valid iff base reproduces the real path through its pass-2 entry
  and the cand diverges no earlier than that entry - 3 s; SCREEN -> DEV iff valid >= 20, median pass-2 window ATA <=
  base - 1.0 deg, mean pass-2 dealt >= base + 2. <= 1 lead (larger window cut). DEV (closed loop, fresh cells, on the
  then-incumbent: fz_p1pat child 4 = p9 + rX if P1B passes, else cmb1 + rX) registered at the screen read.
- Note P1B mechanism (found 19:4x): p9 also changes 0-3 s (bf starts 6.3 kft apart; bf_turnin waits until 9 kft).
- 19:35 P2H SCREEN CLOSED (pb_p2h.jsonl, 28 files x 3 trees): 20 / 28 games identical to base for both
  variants; valid 18 / 17: pass-2 window median 7.04 -> 7.05 / 7.16 -> 7.16, dealt 27.5 -> 27.5 / 26.7 -> 26.7. At
  6.5-9 kft the pass-2 approach is not head-on / closing (pass-2 entry node = gun_track in 20 / 20). Trace (The_Chase
  11-24 22:02 s255236846, cmb1 exact): after the pass-1 merge at 13 s we pull pure vertical (pitch +53..+81 deg,
  18 -> 22.6 kft, 366 -> 185 kt, stall_guard 23-26 s) while the foe split-S's to 13 kft; we come down at -84 deg and
  enter pass 2 at 16.2 vs 2.1 deg -> L. = known weakness 1(b), the P4 mechanism.

## 11-25 19:35 P4c - P4b split_down re-opened (registered before any P4c game)
- Why: P4b p4h_sd (11-24 20:16) = best strong-aimer effect of any bf line (BFX 43: +10 / -0 flips, dEnd +17.16, pass-2
  our ATA 13.4 -> 5.7) and broad 47 points-neutral (+1 / -1), closed only by the broad dEnd bar (-2.35 < -1.0 HP / game
  on n 47, SE ~ 5). The 15:35 audit (cause B / D) found such bars close points-positive lines on noise; PAT4 / PDT3b
  switched to the lead-only screen rule (up - dn >= 5, dHP >= 0) for that reason. Under it p4h_sd qualifies (up 11,
  dn 1, pooled dEnd +6.97). Real support: both cmb1-era real bf L vs The_Chase (11-24 22:02) are this split (trace above).
- Candidate (mk_p1.py s4 = p4h_sd's node, child 4 only; p4c_s4 child 4 == p4h_sd child 4 verified):
  p4c_p9s4 (= p1_h9np + s4) if the P1B FINAL passes (base p1_h9np), else p4c_s4 (= cmb1 + s4, base cmb1).
- DEV: aim1_ga 294 + aim1_gb 192 (sa3 strong aimers) = 486, base rows exist (p1b_ga / p1b_gb). QUALIFY iff dpts > 0,
  CI lower > -0.08, gb part dpts >= 0, dHP >= -2, deckL <= base + 2.
- GATE: aim1_f3 208 + bfa_gate 332 = 540 (base rows p1b_f3 / p1b_fb) dpts >= 0 AND CI lower > -0.05; battery >= 117.
  Identity of non-bf scenarios is structural (mk_p1 asserts only child 4 differs; 4 child-4-only builds already
  showed 216 / 216 and 106 / 106 identical) -> no identity games.
- FINAL (untouched): NEW pool fin4 = FINAL2's 8 generator commands reseeded 26112561-68 (recipe re-verified 19:5x by
  regenerating fin3: params identical, only agent_name differs) x 2 bf cells (n 208), newseeds rule salt 11253, drawn
  now -> lab/_chk/p4c_f4.txt; base + cand both played. PASS iff fin4 dpts >= 0 AND pooled GATE + FINAL dpts >= 0.
- Time box: not through FINAL by 11-28 12:00 = not adopted. Scorer: p1bscore.py logic on the P4c rows (p4cscore.py).
- 19:38 P4c cells + tools fixed: fin4 pool generated 19:35 (lab/archetypes/fin4.txt, 104; fin4_<fam>),
  lab/_chk/p4c_f4.txt drawn (208, p4c_cells.py salt 11253), scorer p4cscore.py (reproduces the P1B DEV numbers on the
  p1b rows), daemon chain346 (-B base -C cand). Launched SPECULATIVELY with base p1_h9np / cand p4c_p9s4 (P1B FINAL
  still running; if it fails, the adoptable P4c run is base cmb1_a5rl7 / cand p4c_s4 on the same cells).
- 19:49 P1B FINAL PASS (p1b_final.txt; rule pooled dpts >= -0.02): all 540 452-17-71 -> 484-5-51, dpts +0.156
  [+0.037, +0.269], dHP +2.8, flips +70 / -38, deckL 3 -> 0. Parts (record only): f3 (fin3, new pool) -0.101
  [-0.284, +0.072] +17 / -25; fb (bfa_gate) +0.316 [+0.178, +0.461] +53 / -13. -> by the 17:23 registration
  fz_p1pat (P1B + PAT4, merge + battery PASS) = strongest validated build.
- 19:51 CAVEAT (own read, all P1B rows DEV + FINAL, n 1,026): the gain is concentrated. mx10 / mx11 / mx12
  (162 g, sibling families in bfa_gate) +0.67 / +1.13 / +1.15 per game (+63 / -2 flips) = ~all of the pooled +0.158;
  the other 864 g ~ +0.00. Real-style families are negative: rf -0.224 (n 156; fin3_rf -0.50 [-1.06, 0.00] +4 / -13,
  rf9_v -0.47, rf10_v +0.33, rf11_v -0.17), rlf -0.25 (24), vreact -0.38 (16); sa3 strong aimers +0.141 (192).
  Down-flips mostly end at 24-36 s (pass 2). Closed-loop pass-1 / pass-2 study running (labwin 45 s, fin3_rf + rf9_v
  84 cells + mx10 30, both trees -> scratchpad p1fam/) to find the mechanism before the report.
- 19:56 P1B CAVEAT READ (scratchpad p1fam/, labwin 45 s, fin3_rf 48 cells, both trees): pass 1 barely moves
  vs lab rf (our window 4.9 -> 4.4, foe 11.6 -> 9.7, dealt 58.2 -> 59.4, taken 36.8 -> 38.0); pass 2 is slightly worse
  (our ATA 13.7 -> 15.3, foe 21.5 -> 20.0) -> HP at 45 s 53.6 / 17.2 -> 45.7 / 23.1. mx10-12 (the gain) = doctrine-
  mutated children of our own older trees (mutate.py, parents c23_dl2dn ...). Reading: in the lab, P1B ~ neutral
  outside own-tree families; lab foes aim far worse in pass 1 than real ones (lab rf foe window 11.6 vs real
  0.2-2.4 deg) and our lab pass-1 window is already tight (4.9 vs real 6.6-9), so the lab cannot show the real pass-1
  gain the real-path bench measures (+13.8 dealt / game on 16 new real replays). Decision unchanged (registered PASS):
  fz_p1pat recommended, cmb1_a5rl7 fallback; the concentration + rf -0.22 / g go into the report as the main risk.

## 11-25 19:57 P1B-CONF - P1B on the untouched fin4 pool (registered before any fin4 game)
- Why: the P1B FINAL f3 part (fin3, same 8 generators) was -0.101 and the gain is concentrated in own-tree families.
- Cells: lab/_chk/p4c_f4.txt (fin4 104 x 2 bf, 208, drawn 19:3x for P4c, never played). cmb1_a5rl7 + p1_h9np ->
  lab/results/p4c_f4.jsonl (the P4c FINAL then reuses the p1_h9np rows as its base; P4c's candidate is fixed, so the
  base rows seen early do not bias it).
- Decision (played once): P1B stays in the recommendation (fz_p1pat) iff the pooled FINAL + CONF (540 + 208 = 748)
  dpts >= 0. Else the recommendation becomes pat4_la10 (cmb1_a5rl7 + PAT4 only) and P1B is reported as not
  confirmed. Report the CONF part and the per-family split either way.
- 20:21 P4c DEV PASS (p4c_dev.txt, base p1_h9np, cand p4c_p9s4): all n 486 402-6-78 -> 419-6-61, dpts +0.105
  [+0.027, +0.192], dHP +4.3, flips +27 / -10, deckL 0 -> 0; ga +0.163 [+0.078, +0.255] +18 / -3; gb (sa3 strong
  aimers) +0.016 [-0.125, +0.188] +9 / -7 (>= 0, the registered gb bar) -> GATE (aim1_f3 + bfa_gate cand rows +
  battery) running in chain346.
- 20:34 P1B-CONF READ (bro6uz8ul): CONF f4 n 208 197-1-10 -> 192-3-13, dpts -0.062 [-0.216, +0.096], dHP -5.7,
  flips +9 / -14. FINAL + CONF pooled n 748 649-18-81 -> 676-8-64, dpts +0.095 [-0.001, +0.187], dHP +0.4,
  flips +79 / -52, deckL 3 -> 0 -> by the rule (pooled >= 0) P1B STAYS (fz_p1pat). Per family on fin4: rf -0.479
  (48, +1 / -9, dHP -11.8), vreact -0.19, bfadv -0.09, rl +0.375, abt +0.19, b2b +0.09, tt / roll ~0.
  rf is now negative on 3 pools (fin3_rf -0.50, rf9_v -0.47, fin4_rf -0.48): a REPLICATED P1B weakness vs the
  real-style family, and the P1B gain outside own-tree families is <= 0. The CI lower bound is -0.001: P1B is kept
  on the registered rule only, not on strength.

## 11-25 20:36 S4X - the s4 x p9 2x2 (registered before any p4c_s4 game, before reading any P4c GATE / FINAL row)
- Why: s4 (P4c) gained most vs rf9_v (+0.50), exactly where p9 loses. Is s4 a fix on its own, or only a repair of
  p9's damage? "Combine only after the individual effects and the interaction are measured."
- Arms (bf child 4 only; all else = cmb1_a5rl7): A cmb1_a5rl7, B p1_h9np (p9), C p4c_s4 (s4), D p4c_p9s4 (p9 + s4).
  C rows: p4c_s4 on aim1_ga / aim1_gb (record only) and aim1_f3 / bfa_gate / p4c_f4 (decision) -> s4x_{ga,gb,f3,fb,f4},
  + battery batt_p4c_s4. A / B / D rows come from the P1B / P1B-CONF / P4c files on the same cells.
- Decision pool E = aim1_f3 + bfa_gate + p4c_f4 (748, paired). Rules, applied once all rows are in:
  1. P4c PASS (its own rule) AND D - C on E dpts >= 0 -> bf child = D (fz_p1pat + s4).
  2. P4c PASS and D - C < 0 -> bf child = C iff C - B on E >= 0 AND C - A on E dpts > 0 with CI lower > -0.05
     AND battery(C) >= 117; else D.
  3. P4c FAIL -> bf child = C iff C - B on E dpts > 0 AND C - A on E CI lower > -0.05 AND battery(C) >= 117; else B
     (current fz_p1pat).
  The chosen child is merged with pat4_la10 children 7-9 (mk_merge), then mergecheck + battery before it is called
  the recommendation. Report: s4 | A (C - A), s4 | B (D - B), p9 | A (B - A), interaction (D - B) - (C - A), per family.
- Daemon chain347 (W 4, beside chain346 W 3), scorer s4xscore.py.

## 11-25 21:05 NX - neutral late low-stalemate X (design probe registered before any NX game)
- Evidence: real cmb1 neutral non-wins = GH_StR s1917832445 red X x 3 (bench: we press at 1.5-4.5 kft, deck guard
  fires every 10-15 s, our ATA 33-75 after 180 s, foe 73-122 -> nobody shoots). Lab: lo_a5 (= cmb1 neutral) left 26
  non-W in lod_low + lodg_low (20 X 100 / 100). Closed-loop trace a15_lvl_1550_lead12 s1823438502 red (scratchpad
  cltl.py): after 180 s recover_hard_deck_lo 56 % / press_always 44 %, level at 1.45-1.9 kft, our ATA 33-95.
  Mechanism: the mild-sink _lo deck guard (pure, aim +500 ft over the foe = ~10-14 deg at 2-3 kft, g_burst 0.8,
  commit 3 s) holds us most of the late fight; the nose never gets inside the 30 deg cone.
- Variants (lab/r2_tools/mk_nx.py, cmb1_a5rl7 child 5 only, steep branch never weakened): nx_a0 (_lo aim 0), nx_a0g
  (+ _lo g 1.0), nx_l60 / nx_l180 (late_lo node before the guards from 60 / 180 s: mild sink only, alt >= 1,250 now,
  pure aim 0 g 1.0).
- DESIGN PROBE (design data only, never a criterion): lab/_chk/nx_probe.txt = the 26 lo_a5 non-W + 26 random W
  controls (Random 11251) of lod_low / lodg_low (both spent pools), base cmb1_a5rl7 + 4 variants -> nx_probe.jsonl.
  QUALIFY for DEV iff non-W cells flipped to W >= 6 AND W controls lost <= 1 AND deckL <= base + 1. <= 2 picks
  (net flips, then deckL). DEV / GATE (fresh low-band family + seeds, broad neutral regression, identity, battery)
  registered at the probe read, before any DEV game.
- 21:35 P4c GATE FAIL (p4c_gate.txt): aim1_f3 + bfa_gate n 540, p1_h9np 484-5-51 -> p4c_p9s4 470-11-59, dpts -0.067
  opp-CI [-0.130, -0.007], dHP -0.4, flips +11 / -25 (down-flips end 25.6-29.3 s = pass 2; s4 fires 10-20 s),
  deckL 0 -> 1; battery 120. DEV +0.105 did not replicate (selection on dev). P4c CLOSED; no FINAL (fin4 stays
  untouched for D). S4X: rule 3 applies (P4c FAIL) -> bf child = C (cmb1 + s4) iff C - B on E > 0 AND C - A CI lower
  > -0.05 AND battery(C) >= 117, else B (fz_p1pat stays).
- 22:00 S4X READ (s4xscore.py, E = aim1_f3 + bfa_gate + p4c_f4; D has no fin4 rows: P4c stopped at its GATE):
  s4 | A (C - A) n 748 649-18-81 -> 658-21-69 dpts +0.040 [-0.005, +0.088] flips +24 / -15 deckL 3 -> 1;
  s4 | B (D - B) n 540 -0.067 [-0.130, -0.007]; p9 | A (B - A) n 748 +0.095 [-0.001, +0.187];
  D - C n 540 +0.035; C - B n 748 -0.055 [-0.142, +0.040]; D - A n 540 +0.089; interaction (D-B)-(C-A) -0.120 (540).
  -> RULE 3: C - B <= 0 -> bf child stays B; fz_p1pat stays the recommendation. s4 alone is small and not established;
  s4 and p9 interfere (negative interaction) -> never combined. S4X CLOSED; chain347 stopped before the record-only dev
  rows / battery. fz_s4pat / fz_p9s4pat (combo/) built, never adopted.
- 22:20 NX DESIGN PROBE READ (nx_probe.jsonl, 52 cells): base cmb1 26-0-5-21X deckL 2. nx_a0 48-0-3-1X (non-W -> W
  22 / 26, W controls lost 0, deckL 2, dpts +1.269); nx_a0g 47-0-2-3X (21, 0, 2, +1.212); nx_l60 47-0-3-2X (21, 0,
  2); nx_l180 46-0-2-4X (20, 0, 2). All qualify. PICKS: nx_a0 (net 22), nx_a0g (21; ties nx_l60 on net + deckL ->
  the smaller edit). Real-path bench (pb_nx, 12 cmb1-era neutral files x 5 trees; foe recorded = optimistic):
  GH_StR s1917832445 X x 2 -> nx_a0 W 100 / 82, nx_a0g W 100 / 69, nx_l60 W 100 / 92 (but nx_l60 L 0 / 88 on the
  3rd copy of that seed), nx_l180 X (no effect); every other file W for all 5 trees.

## 11-25 22:20 NX DEV / GATE / FINAL (registered before any NX DEV game)
- Families (lab/r2_tools/mk_nxfam.py, generic level turners / deck-huggers at heights + params unused by a13-a17,
  NOT replay-fitted, generated 22:1x): a18 DEV, a19 GATE, a20 FINAL. Cells (finals_scratch/nx_cells.py, newseeds
  rule salt 11254, sides alternate): nx_d1 (a18 + a16 x 8 seeds, 128), nx_d2 (vbroad7 x 1, 166), nx_ga (fin3 + fin4
  x 1 neutral, 208), nx_gb (a19 + a17 x 8, 128), nx_id (fin4 members x bf 15 / b2b 15 / perch att 15 / perch def
  15, 60), nx_f1 (a20 x 16, 128), nx_f2 (fin2 x 1 neutral, 104). a16 / a17 were played only in perch scenarios.
- DEV (base cmb1_a5rl7, cands nx_a0 / nx_a0g): QUALIFY iff d1 dpts > 0, flips + > -, dHP >= 0, deckL <= base + 1
  AND d2 dpts >= -0.03, flips - <= + + 2, deckL <= base + 1, X <= base + 2. LEAD = higher d1 dpts (tie nx_a0).
- GATE (LEAD vs base): (a) ga dpts >= 0, opp-CI lower > -0.03, deckL <= base + 2, X <= base + 3; (b) gb dpts > 0
  with opp-CI lower > 0, deckL <= base + 2; (c) id 60 / 60 identical (tag, end time, HPs); (d) battery >= 117.
- FINAL (untouched, after GATE PASS): f1 dpts > 0 AND f2 dpts >= -0.02, deckL <= base + 1.
- PASS -> new candidate = fz_p1pat with child 5 = LEAD (mk_merge cmb1 + p1_h9np + pat4_la10 + LEAD), mergecheck +
  battery before it is the recommendation. Scorer nxscore.py, daemon chain348 (W 7).
- 22:38 note: salt 11254 was also PAT3's cell salt; harmless (the newseeds rule skips every seed already in lab/_chk
  or lab/results, so the NX draws are fresh; checked: nx_cells.py asserts via os1.used_seeds before writing).

## 11-25 23:05 P9E - p9's post-merge side effect (registered before any P9E game)
- Mechanism (design data: 8 fin3_rf cells p9 lost or flipped, scratchpad pmerge.py / cltl.py): p9 raised bf_turnin's
  gate (NOT merged) 6,000 -> 9,000 ft for the pass-1 hand-off; the same node is the POST-merge turn-back (t < 20 s,
  range > gate). cmb1 turns back nose-low at ~16-19 s (bf_turnin 0.7-3.5 s in 7 / 8 cells); under p9 separation
  reaches 9 kft only after 20 s -> bf_turnin 0.0 s in 8 / 8, press_always pulls vertical (rf_05: 21.6 kft, 232 kt
  vs 20.5 kft, 259 kt), the foe points first in pass 2 (= the replicated rf down-flips at 27-36 s).
- Variants (mk_p1.py e10 / e12 after p9; child 4 only): bf_turnin gate 9,000 ft only before 10 / 12 s, cmb1's 6,000 ft
  from then to 20 s. Design check p9e12: pass-1 hand-off time identical to p9 (7.2-9.3 s), post-merge bf_turnin
  restored (1.1-3.3 s). p9 rebuild by mk_p1.py == p1_h9np (checked).
- Pools: NEW fin5 / fin6 / fin7 (FINAL2's 8 generators reseeded 26112571-78 / 81-88 / 91-98, 104 each, generated
  22:5x, never played); cells (finals_scratch/p9e_cells.py, x 2 bf, newseeds salt 11255): p9e_d1 fin5 208, p9e_d2
  sa3 strong aimers 96 (fresh seeds), p9e_g fin6 208, p9e_f fin7 208. Record arm cmb1_a5rl7 on every pool.
- DEV (base p1_h9np; cands p9e12 / p9e10): QUALIFY iff d1 + d2 (304) dpts > 0, opp-CI lower > -0.08, d2 (sa3) dpts
  >= -0.05, dHP >= -2, deckL <= base + 2. LEAD = higher dpts (tie p9e12).
- GATE (fin6): dpts >= 0, opp-CI lower > -0.05; battery >= 117. FINAL (fin7, untouched): dpts >= 0 AND pooled
  GATE + FINAL (416) dpts > 0. PASS -> bf child = LEAD in the merged build (mergecheck + battery).
- Scorer p9escore.py, daemon chain349 (W 2 beside NX W 7).

## 11-26 00:0x REAL SCRIMS fz_p1pat (acmi_scrim_agent_3, 8 files 23:25-23:43, user: fz_p1pat agent) - own study
- Build check (pbbatch 30 s): fz_p1pat reproduces 2 / 4 bf files exactly (div None; s225096538 15.9 s, s3483118924
  0.3 s for both trees), cmb1 diverges at 0.3-0.4 s on all 4 (p9 changes the opening) -> flown by fz_p1pat.
- Same opponent + seeds as the cmb1 batch 22:36-22:49 (GH_StR unchanged: perch att s4103905860 and both pdef games
  tick-identical across the two batches):
  bf        cmb1 1-3 -> fz 2-2: s225096538 L 191 s (0 / 26.6) -> W 171 s (45.3 / 0); s777037865 W 22.8 -> W 4.9;
            s3483118924 L 110 s -> L 247 s; s255236846 L 279 s -> L 194 s. Pass 1 (4 g): our window min 6.6 ->
            3.6 deg, dealt 57.8 -> 59.9, taken 63.9 -> 60.0 (bench predicted dealt +13.8; closed loop +2.1 / -3.9).
  perch att s3138421709 W 98 s 15.1 HP left -> W 79 s 81.9 HP (PAT4); s4103905860 identical W 41 s.
  perch def identical L x 2 (pdef child unchanged, as built).
- Reading: first real closed-loop P1B data vs a strong aimer: +1 W of 4 bf, better pass-1 trade, perch attack HP up.
  n is tiny (4 bf cells, one opponent) -> supports the lab decision, decides nothing alone.
- 00:1x bench (pb_s4, cmb1-flown 22:20-22:49 bf + neutral files x cmb1 / fz_p1pat / nx_a0 / nx_a0g; foe recorded =
  optimistic): NEW LOVEATTACK neutral X s3683890511 -> nx_a0 W 100 / 57, nx_a0g W 100 / 79 (cmb1 / fz X); GH_StR
  neutral cells W for all, nx HP >= base; bf: nx = cmb1 (neutral-only edit, as built); fz_p1pat bench W 4 / 4 vs
  real closed-loop 2-2 (bench over-predicts p9, as noted).
- 01:12 NX DEV: NO LEAD (nx_dev.txt) -> NX CLOSED by its rule. d1 (a18 + a16, n 128) base 120-0-0-8X: nx_a0
  121-0-4-3X +0.023 [-0.070, +0.117] flips +4 / -3 deckL 0 -> 2 (fails deckL <= base + 1); nx_a0g 124-0-3-1X +0.094
  [-0.023, +0.234] flips +6 / -2 dHP +2.9 deckL 0 -> 2 (fails deckL). d2 broad (vbroad7, 166): nx_a0 +0.018 flips
  +1 / -0; nx_a0g -0.018 flips +1 / -2, X 0 -> 1. Gate / final cells nx_ga / gb / id / f1 / f2 NEVER PLAYED.
- 01:20 crash read (design data now): both deck L = a18_lvl_1450_lead09 s774993981 / s1920424158 red, X -> L 92-94 s
  (0 pts -> 0 pts). Trace (cltl.py, nx_a0g s774993981): at 79.5 s / 88.5 s the _lo guard fires with the foe 600-750 ft
  BELOW us; aim 0 points the nose at it (pitch -25 deg), the steep branch takes over only at 1.6 kft / -35 deg, g 0.8
  cannot pull out -> deck 92 s. nx_a0 also changed deck_stab_lo (the foe >= 1,000 ft below branch).

## 11-26 01:25 NX2 - foe-level-only aim 0 (registered before any NX2 game)
- Variants (mk_nx.py split(): ONLY deck_guard's recover_hard_deck_lo; deck_stab_lo and every steep branch unchanged):
  nx2_b300 / nx2_b100 = NOT foe_below 300 / 100 ft -> pure aim 0 g 1.0 (recover_hard_deck_lo0), else the old aim
  +500 g 0.8.
- DESIGN PROBE (design data): lab/_chk/nx2_probe.txt = nx_probe 52 + the 13 nx_d1 cells nx_a0 / nx_a0g changed or
  crashed; base rows = cmb1 rows already in nx_probe / nx_d1 (deterministic). QUALIFY iff probe non-W -> W >= 15 / 26,
  W controls lost <= 1, deckL <= base on all 65 cells (both d1 crash cells not hard_deck). <= 1 pick (net, tie b300).
- DEV (untouched NX cells): low nx_gb (a19 + a17 x 8, 128): dpts > 0, flips + > -, dHP >= 0, deckL <= base + 1;
  broad nx_ga (fin3 + fin4 x 1 neutral, 208): dpts >= -0.03, flips - <= + + 2, deckL <= base + 1, X <= base + 2.
- GATE: low nx_f1 (a20 x 16, 128): dpts > 0, flips + >= 2 x flips -, deckL <= base + 1; broad nx_f2 (fin2 x 1, 104):
  dpts >= -0.02, deckL <= base + 1; identity nx_id 60 / 60; battery >= 117.
- FINAL (untouched): NEW a21 (mk_a21.py, generic, heights unused by a13-a20) x 16 seeds = nx2_f1 128: dpts > 0, deckL
  <= base + 1; nx2_f2 fin5 x 1 neutral (104): dpts >= -0.02, deckL <= base + 1 (cells drawn 01:2x, salt 11256).
- PASS -> child 5 = the pick in the merged build (mergecheck + battery).
- 01:41 NX2 PROBE READ (nx2score.py probe; 65 cells, base cmb1 31-0-5-29X): nx2_b300 59-0-2-4X, nx_probe non-W -> W
  24 / 26, W lost 2 (a15_hug_1700 s1882560687 blue, a18_hug_1600_a1100_g8 s774993981 red: timeout HP-lead W -> X),
  deckL 2 -> 2 -> NO (W lost > 1). nx2_b100 59-0-5-1X, dpts +1.292 [+0.938, +1.672], non-W -> W 21 / 26, W lost 1
  (a18_hug_1600_a1100_g8 s3439123490 red W 244.1 -> L timeout), deckL 2 -> 2, both d1 crash cells not hard_deck ->
  QUALIFY. PICK nx2_b100 -> chain350 -L nx2_b100 (DEV nx_gb + nx_ga -> GATE nx_f1 + nx_f2 + nx_id + battery -> FINAL
  nx2_f1 + nx2_f2; rows lab/results/nx2r_<cells>.jsonl, status lab/results/nx2_status.txt).
- 02:22 NX2 DEV low read (nx2r_nx_gb, 128): cmb1 128-0-0-0X = nx2_b100 128-0-0-0X, dpts +0.000, flips 0 / 0, dHP
  -0.5, deckL 0 -> 0 -> DEV FAILS by its rule (dpts > 0 impossible). REGISTRATION ERROR (mine): the low DEV set has no
  base non-W. Base X rate by family: a17 / a19 0 / 128, a16 2 / 64, a18 6 / 64, probe families (a13 / a15 / lod) 21 / 52.
  The lab's generic X rate is ~3 %; real cmb1 neutral 11-25 = 9-0-0-3X (GH_StR s1917832445 x 2, LOVEATTACK
  s3683890511), real-path bench 20 W / 4 X on 24 real neutral files. Each X -> W = +3 pts. The lever's value lives in
  real foes; generic lab sets can only check harm. chain350 keeps playing nx_ga, then stops at DEV FAIL.

## 11-26 02:27 NX2R - nx2_b100 as a non-inferiority + real-bench lever (registered before any nx_ga row is read)
- Same design as P1B (lab cannot show the gain -> lab non-inferiority + real-path bench). Tree fixed: nx2_b100.
- LAB (all must hold; base cmb1_a5rl7 on the same cells; nx2score.py "rgate"):
  (a) broad nx_ga (fin3 + fin4 x 1 neutral, 208; registered DEV broad rule unchanged): dpts >= -0.03, flips - <=
      flips + + 2, deckL <= base + 1, X <= base + 2.
  (b) low generic nx_f1 + nx2_f1 pooled (a20 + a21 x 16, 256, untouched): dpts >= -0.02, flips - <= flips + + 1,
      deckL <= base + 1.
  (c) broad nx_f2 + nx2_f2 pooled (fin2 + fin5 x 1 neutral, 208, untouched): dpts >= -0.02, deckL <= base + 1.
  (d) identity nx_id 60 / 60; battery >= 117.
- REAL BENCH (scratchpad pb_nx2.txt = the 24 real neutral files of pb_nx + pb_s4, fixed now; dur 300; nx2_b100 vs
  the cmb1 rows already in pb_nx / pb_s4): >= 2 of the 4 base X files -> W AND 0 of the 20 base W files -> non-W.
  Bench is optimistic (recorded foe), so this is necessary, not proof.
- ALL PASS -> nx2_b100's child 5 joins the recommended build (mk_merge + mergecheck + battery). Any FAIL -> NX2 closed.
  Disclosure: lab gain not shown; value rests on the real X rate and the bench.
  chain350 stopped 02:27 (in nx_ga, 151 / 416 rows kept); chain351 -L nx2_b100 -W 5 launched 02:28 (nx_ga resumes).
- 02:5x NX2R REAL BENCH READ (scratchpad pb_nx2.jsonl, 24 files, 0 errors): base cmb1 = 19 W + 5 X (count fix: the
  02:27 entry said 4 X / 20 W; pb_nx holds 2 + pb_s4 3 no_contact rows). nx2_b100: X -> W 5 / 5 (GH_StR s1917832445
  red x 4 files -> W 100 / 69 timeout; LOVEATTACK s3683890511 red -> W 100 / 79 timeout), W lost 0 / 19 -> BENCH PASS.
  Caveat: only 2 unique situations (the 4 GH_StR files share seed + side); timeout wins on HP (we take 21-31 HP off
  the foe in the late low turn); recorded foe = optimistic. Lab part (a)-(d) running (chain351).
- 03:27 P9E DEV: NO LEAD (p9e_dev.txt) -> P9E CLOSED by its rule. Base p1_h9np, n 304 (fin5 208 + sa3 96): p9e12
  -0.056 [-0.138, +0.016] flips +4 / -9; p9e10 -0.059 [-0.171, +0.056] flips +13 / -18. Restoring the post-merge
  bf_turnin does not repair p9's generic-family weakness (rf: p9e12 -0.02, p9e10 -0.33 vs p9). GATE / FINAL cells
  p9e_g / p9e_f NEVER PLAYED. 2 workers -> chain351 (relaunched -W 8, resumes).
- 03:3x P1B RECORD (cmb1 vs p1_h9np, all bf rows, own study; the registered P1B decision is unchanged):
  FINAL f3 + fb 540 +0.156 [+0.037, +0.269]; CONF fin4 208 -0.062; fin5 (p9e_d1) 208 -0.106 [-0.231, +0.014]; sa3
  fresh seeds (p9e_d2) 96 +0.083. ALL untouched post-fix 1,052: +0.054 / bf game [-0.023, +0.129] (= +0.22 pts /
  pairing), flips +99 / -78, deckL 3 -> 0. Split: generic fresh pools fin3 / fin4 / fin5 all negative (~ -0.09 /
  game); bfa_gate (bf-advantage families) and strong aimers positive. Real bench (pass-1 window 8.2 -> 2.8 deg vs 5
  real foes) and fz_p1pat real scrim bf 2-2 (cmb1 1-3, same GH_StR seeds) favour P1B; n small.

## 11-26 03:4x MERGE2 fz_p1patnx - registered before any fz_p1patnx game (runs only if NX2R passes)
- fz_p1patnx = mk_merge cmb1_a5rl7 + p1_h9np [4] + pat4_la10 [7-9] + nx2_b100 [5] (built 03:4x; differs from
  fz_p1pat only in child 5 = nx2_b100's, checked).
- Checks: (i) identity on lab/_chk/nxm_cells.txt (166 = fz_merge_cells non-neutral 101 vs the fz_p1pat rows of
  fz_merge.jsonl + nx2_probe 65 vs the nx2_b100 rows of nx2_probe.jsonl; mergecheck.py), every row = owner row;
  (ii) battery >= 117. Both pass -> fz_p1patnx = recommended build (fz_p1pat = fallback 1, cmb1_a5rl7 = fallback 2).
- 04:52 NX2R RGATE PASS (lab/results/nx2_rgate.txt): (a) nx_ga 208 206-0-2 = 206-0-2, dHP -0.5, deckL 0 -> 0, X 0 -> 0;
  (b) low a20 + a21 256 226-0-14-16X -> 239-0-13-4X, dpts +0.152 [+0.047, +0.270], dHP +6.2, flips +16 / -3
  (a20_lvl_2400_lead08 s2329480517 red W -> X, a21_hug_1750_a1300_g9 s2673720926 red W -> X, a21_lvl_2250_pure
  s4108617177 blue W -> L timeout), deckL 0 -> 0; (c) broad fin2 + fin5 208 identical tags, dHP -0.2; (d) nx_id 60 / 60,
  battery 120 / 120. With the real bench PASS -> NX2R PASSES; nx2_b100 child 5 joins -> MERGE2 (fz_p1patnx) running.
- 05:1x MERGE2 PASS: (i) identity nxm 166 / 166 = owner rows (fz_p1pat 101 / 101 non-neutral, nx2_b100 65 / 65
  neutral; mergecheck.py MERGE IDENTITY PASS); (ii) battery 120 / 120 (40-0-0, mean HP diff +88.44; battery is
  saturated, every build scores 120). -> fz_p1patnx = RECOMMENDED BUILD (sha256 7f82f035...). Fallback 1 fz_p1pat
  (5c633206...), fallback 2 cmb1_a5rl7 (live, 8564601e...). Frozen copies in my_agents/_checkpoints/.

## 11-26 05:15 FINAL3 - whole-build held-out check fz_p1patnx vs cmb1_a5rl7 (registered before any cell is drawn)
- Why: fz_p1patnx joins 3 lines validated one at a time; no single untouched test has checked the whole build across
  the scenarios it changes, both sides, on fresh opponents. fin6 + fin7 (208 opponents, 8 generators reseeded) have
  never been played (p9e_g / p9e_f were drawn, never played; not reused).
- Cells (lab/results/finals_scratch/fin3_cells.py, newseeds rule, salt 11260, drawn right after this entry): per
  opponent neutral x 2 (blue + red), butterfly x 2 (blue + red), perch attack x 1 (blue). 1,040 cells
  (lab/_chk/f3_neu.txt 416, f3_bf.txt 416, f3_pa.txt 208), both trees, league.py --fast. Perch defence and
  back_to_back are not played: identical by construction (children 6, 0-3 unchanged; merge identity 166 / 166).
- Estimate: points / 16-game pairing = 4 x dpts(neutral) + 4 x dpts(bf) + 2 x dpts(perch attack), opponent bootstrap
  over the 208 opponents (all 5 cells of an opponent resampled together).
- VERDICT (played once): CONFIRMS iff estimate >= 0 AND no scenario part < -0.25 pts / pairing. Read either way:
  per scenario W-D-L-X, flips, deckL, per family.
- P1B sub-rule (the main risk): if the bf part is < 0 here AND the pooled P1B record (1,052 untouched + these 416)
  is < 0, the recommendation becomes fz_patnx = cmb1_a5rl7 + pat4_la10 [7-9] + nx2_b100 [5] (bf child = cmb1's; its rows
  here = cmb1 bf rows + fz_p1patnx neutral / perch-attack rows, by construction). Otherwise fz_p1patnx stays.
  05:18 chain352 -W 8 launched (FINAL3; status lab/results/f3_status.txt).
- 06:0x FINAL3 bf part (f3_bf 416, read when it finished; rule fixed at 05:15): cmb1 381-2-33-0X -> fz_p1patnx
  360-4-51-1X, dpts -0.147 / g [-0.274, -0.031], dHP -4.7, flips +23 / -44, deckL 0 -> 0 -> part -0.587 pts / pairing
  < -0.25 -> FINAL3 FAILS for fz_p1patnx whatever neutral / perch attack show. Per family: fin6_abt -1.25, roll -0.56,
  bfadv -0.38, b2b -0.34; rf +0.10 / +0.12 (rf no longer the weak family here). P1B pooled record (1,052 + 416 =
  1,468 untouched): -0.003 [-0.068, +0.064], flips +122 / -122 -> both sub-rule conditions hold -> RECOMMENDATION
  BECOMES fz_patnx = mk_merge cmb1_a5rl7 + pat4_la10 [7-9] + nx2_b100 [5] (built 06:0x, sha256 3ba05dcf..., differs
  from fz_p1patnx only in child 4 = cmb1's; validate_agent OK). P1B is reported as NOT confirmed: real-path bench
  and 4 real GH_StR games positive, lab generic pools negative (fin3 / fin4 / fin5 / fin6+7).
- MERGE3 fz_patnx (registered now, before any fz_patnx game): identity cells lab/_chk/f3m_cells.txt drawn after
  f3_pa + f3_neu finish = f3_bf cells where fz_p1patnx != cmb1 (all flips + up to 20 same) [owner cmb1 rows of
  f3_bf], f3_pa + f3_neu cells where fz_p1patnx != cmb1 (up to 30 each + 10 same each) [owner fz_p1patnx rows: same
  children 5, 7-9], + 20 p1b_id b2b / pdef cells [owner cmb1 rows]; every row = owner row; battery >= 117. Pass ->
  fz_patnx = recommended; FINAL3's neutral + perch-attack parts are its held-out measure (bf part 0 by construction).
- 06:2x FINAL3 perch-attack part (f3_pa 208): cmb1 206-0-2 -> 205-0-3, dpts -0.014 [-0.043, +0.000], flips +0 / -1
  (fin7 tt_05 s384072155 blue W 123.6 -> L 51.1 hard_deck), deckL 0 -> 1 -> part -0.029 pts / pairing.
- LINE RULE for fz_patnx (the P1B sub-rule's form, applied to each remaining line). DISCLOSED: set at 06:2x, AFTER
  the f3_pa part was read, BEFORE any f3_neu row is read. A line is dropped iff its FINAL3 part < 0 AND its pooled
  untouched record < 0.
  - PAT4: part -0.029; pooled untouched = FINAL F2 104 (+0.000, +1 / -1) + F1 104 (+0.029, +1 / -0) + f3_pa 208
    (-0.014, +0 / -1) = 416, net 0 points (+2 / -2 flips), deckL 1 -> 2 -> dpts 0.000, not < 0 -> PAT4 KEPT, on the
    rule only (net zero on fresh broad pools; gains were on the trap families: DEV +0.158, GATE +0.068).
  - NX2 (before reading f3_neu): pooled untouched = nx_ga 208 + (b) 256 + (c) 208 + f3_neu 416.
  - fz_patnx CONFIRMS iff 4 x dpts(f3_neu) + 2 x dpts(f3_pa) >= 0 with the kept lines; the MERGE3 identity check and
    the battery must also pass. If every line is dropped: cmb1_a5rl7 stays.
- 07:18 FINAL3 COMPLETE (lab/results/f3_read.txt): fz_p1patnx -0.529 pts / pairing [-1.067, -0.058] -> FAILS
  (parts: neutral +0.087, bf -0.587, perch attack -0.029). Neutral part f3_neu 416: cmb1 411-0-5 -> 414-0-2, dpts
  +0.022 [+0.000, +0.050], dHP +1.2, flips +3 / -0, deckL 0 -> 0 -> NX2 part > 0 -> NX2 KEPT (line rule). NX2 pooled
  untouched (nx_ga + a20/a21 low + fin2/fin5 + f3_neu = 1,088): +0.044 / g [+0.014, +0.077], flips +19 / -3, X 16 -> 4,
  deckL 0 -> 0 (= +0.18 pts / pairing).
- fz_patnx (cmb1 + PAT4 + NX2) FINAL3 estimate = 4 x neutral + 2 x perch attack = +0.058 pts / pairing, opp-CI
  [-0.058, +0.173] >= 0 -> CONFIRMS by the 06:2x rule, pending MERGE3 (lab/_chk/f3m_cells.txt 177 cells = 68 bf flips
  + 20 bf, 19 + 10 perch attack (only 19 differ), 30 + 10 neutral, 13 b2b + 7 pdef; Random(11261)) + battery (running).
- 07:4x MERGE3 read: cmb1 owner 108 / 108 identical; fz_p1patnx "owner" 69 common, 7 DIFFER (all neutral). Leak
  probe (scratchpad leak7.jsonl; cmb1 / p1_h9np / pat4_la10 / nx2_b100 on the 7 cells): on all 7, p1_h9np != cmb1 and
  fz_patnx = nx2_b100 = pat4_la10 = cmb1 -> P1B's child 4 (bfly_mode) CHANGES SOME NEUTRAL GAMES (e.g. fin7 bb_02
  s811890550 red: cmb1 L 27.9 s, p1_h9np W 30.1 s). My MERGE3 owner choice was wrong: "same children 5, 7-9" does
  not make fz_p1patnx a valid neutral owner. fz_patnx matches its TRUE owners on these 7 (identity holds there).
  CONSEQUENCE: the FINAL3 neutral part (+0.087) measured NX2 + the P1B neutral leak, not NX2. The earlier "P1B
  identity 216 / 216" and the fz_p1pat merge check missed this; the leak is seed-dependent.
- FINAL3-N correction (registered before any of these games): play fz_patnx on f3_neu 416 + f3_pa 208 and nx2_b100
  on f3_neu 416 (lab/results/f3n_neu.jsonl, f3n_pa.jsonl). Reads: (1) neutral identity fz_patnx vs nx2_b100 on all 416
  (tests a PAT4 children 7-9 leak into neutral); (2) the pure NX2 FINAL3 part = nx2_b100 vs cmb1 (f3_neu rows); (3) the
  fz_patnx FINAL3 estimate = 4 x neutral(fz_patnx vs cmb1) + 2 x perch attack(fz_patnx vs cmb1), with the 06:2x rule
  (CONFIRMS iff >= 0; line drop iff the line's part < 0 AND its pooled untouched record < 0) on these corrected rows.
  The +0.087 / +0.058 figures above are withdrawn. MERGE3 passes iff (1) is 416 / 416 and the f3_pa rows of fz_patnx
  match pat4 behaviour (fz_patnx vs fz_p1patnx on f3_pa reported; a diff = a P1B leak into perch attack, recorded).
- 08:4x FINAL3-N READ (lab/results/f3n_read.txt, f3nscore.py; rule above): (1) identity fz_patnx vs nx2_b100 on f3_neu
  416 / 416 -> MERGE3 PASS (PAT4 does not leak into neutral). (2) pure NX2 FINAL3 part: nx2_b100 vs cmb1 411-0-5 ->
  411-0-5, dpts 0.000, dHP +0.4, flips 0 / 0 -> part 0.000 (not < 0 -> NX2 KEPT). The withdrawn +0.087 was ALL the
  P1B leak. (3) fz_patnx estimate = 4 x 0.000 + 2 x (-0.014) = -0.029 [-0.087, +0.000] -> FINAL3-N FAILS (< 0). The only
  non-identical row: fin7 tt_05 s384072155 blue perch attack W 123.6 -> L 51.1 hard_deck, owned by PAT4 (scratchpad
  tt05.jsonl: pat4_la10 L 51.1 deck, nx2_b100 W 123.6 = cmb1). fz_patnx = fz_p1patnx on all 208 f3_pa (P1B no leak
  into perch attack). PAT4 line rule: part -0.029 < 0, pooled untouched 0.000 not < 0 -> kept by the line rule, but the
  combination fails its own rule -> fz_patnx NOT recommended.
- 08:58 DECISION (own judgment, disclosed): RECOMMENDED = nx2_b100 (cmb1_a5rl7 + NX2 neutral child 5 only; sha
  b710aaff; frozen my_agents/_checkpoints/nx2_b100.yaml; validator PASS; battery 120). Basis: its own registered
  gate NX2R PASS (broad identical, low families +0.152 / g, identity 60 / 60, battery 120), real-path bench 5 / 5 real
  stalemates -> W and 0 / 19 W lost, FINAL3-N part 0.000 (non-inferior on 416 fresh neutral cells). PAT4 dropped
  (net zero on fresh pools, owns a fresh deck crash). P1B dropped (FINAL3 bf -0.587). Fallback = cmb1_a5rl7 (live).
  Upload = the user's call.
- 08:5x LEAGUE 11-26 (round 3, user screenshot): BlackMamba 4th 2561 (852-5-103); 1 horse_power 2645 (879-8-73),
  2 The_Chase 2627, 3 LOVEATTACK 2585. Gap to 1st 84 pts = 1.4 pts / pairing (30 more losses / 960). Only the 11-29
  ranking counts.
- 08:5x REAL PASS-1 MECHANISM (scratchpad h9/: hand9.py, dec.py, real_bf.jsonl, lab_cmb1 / lab_p1b.jsonl; own study):
  * Real bf GH_StR (cmb1, 11-25 18:40 / 22:49): games are decided by pass 1 (t 12 s; our window ATA 5.1-8.1 vs his
    0.1-2.3 -> he deals at the 1.00 factor, we at 0.75; we lose 3-15 HP net), then ~80 s apart, pass 2 at ~93 s (we
    usually win it), death at 108-110 s by 2-8 HP.
  * Body-frame decomposition (real GH_StR s3483118924 22:49): bf_turnin (aim 1,500 below) to 5.7 kft; ho_pure
    (mode stable) rolls wings level (roll -58 -> 0) and nulls the VERTICAL error (up +15 -> +1.5) but the LATERAL error
    grows -1.3 -> -8.6 deg from 4.6 to 3.0 kft with wings level; gun_track banks only inside 2.7 kft (ATA 9.2 -> 8.1).
  * Lab: our ATA at 3 kft (cmb1) median 1.75 (6 / 44 > 5 deg) on the P1B-down cells, 3.8 on the others; real median
    6.45 (26 / 40 > 5 deg). In the P1B-down cells cmb1 window ATA 1.5 (28 / 44 <= 2 deg) vs P1B 3.6 (6 / 44): P1B's
    early free roll is worse when stable already converges -> P1B's generic loss is an aim loss.
  * Foe nose at 7 kft does not separate the P1B-down cells (5.2 deg median) from real strong aimers (1-16) -> no
    "foe aims at us" gate for P1B.

## 11-26 09:0x P1L - butterfly pass-1 lateral fix (registered before any P1L game)
- Why: the real bf loss mechanism above (stable ho_pure lets the lateral error grow to 8-9 deg at window entry vs
  strong aimers; they shoot at the 1.00 factor, we at 0.75). Differs from BFHS (any pass, any ATA, full pull ->
  overshoot vs generics) and P1B (free roll from 9 kft always -> worse aim where stable converges): P1L acts only in
  pass 1 (elapsed < 20 s), only 3.0 kft .. R, only when ATA > X (stable is visibly failing).
- Candidates (lab/r2_tools/mk_p1l.py on nx2_b100; only top child 4 changes, asserted; validator PASS): node p1_lat
  right after gun_track: NOT elapsed 20, is_head_on 150, merged R, NOT merged 3000, closing 600, nose_far X ->
  pursuit P (g_burst 1.0, g_full_ata_deg GF, aim 0, track 3000 / 30). Names p1l_x{X}r{R/100}{g GF | l lead}:
  x4r45g20, x4r45g35, x4r45g50, x6r45g35, x3r45g35, x4r55g35, x4r45l05 (lead 0.5), x4r35g35.
- SCREEN (real-path bench, pbbatch.py 20 s, real bf scrim files scratchpad h9/real_bf.txt = 68; pbscore.py rules as
  P1B: DESIGN = all teams but the_chase / whoami; QUALIFY iff window median <= base - 1.0 AND pass-1 dealt >= base + 2
  AND worst entry change <= +3; HOLDOUT reported). Up to 3 qualifiers -> DEV, ranked by design window gain.
  Also reported (not a rule): the 107 lab cells of scratchpad h9/lab_cells.txt (cmb1 already converges there).
- DEV (full games, league.py --fast; base nx2_b100 on the same cells): sa2 48 x 2 fresh seeds (sides alternate) =
  96 strong-aimer + fin4 104 x 1 fresh seed = 104 generic (butterfly). Seeds: newseeds.py salt 11262 (os1.used_seeds
  rule). QUALIFY iff sa2 part dpts > 0 AND fin4 part dpts >= -0.03 AND deckL <= base + 1. LEAD = highest pooled dpts.
- GATE (LEAD only): sa3 48 x 4 fresh seeds (192) + fin5 104 x 2 fresh seeds (208), salt 11263. PASS iff pooled
  dpts >= 0 AND sa3 part > 0 AND fin5 part >= -0.03 AND deckL <= base + 1.
- FINAL (LEAD only, after GATE PASS): a NEW pool fin8 (FINAL2's 8 generator commands, fresh generator seeds, generated
  only after the GATE read) x 4 butterfly seeds (416) -> part dpts >= -0.03 per bf game; plus a neutral identity check
  (bfly_mode can latch in some neutral starts: the P1B leak) on f3_neu 416 vs the nx2_b100 rows (f3n_neu.jsonl):
  any neutral difference is scored as a part and must be >= 0. Estimate = 4 x bf part + 4 x neutral part >= 0 ->
  CONFIRMS. Adoption / upload = the user's call; fallback nx2_b100.
- 09:1x P1L SCREEN READ (scratchpad h9/pb_p1l.jsonl, 68 files x 9 trees, 0 errors): DESIGN 56 games, base window 8.08 /
  dealt 52.6: x3r45 window -2.09 dealt +3.0 worst entry +4.6; x4r45 (g20 / g35 / g50 identical within 0.3) window
  -1.87..-1.93, dealt +2.4..+2.7, worst +4.4; x6r45 -1.09 / +2.0 / +4.2; lead x4r45l05 -1.63 / +2.0 / +6.2; x4r35 -1.16 /
  +0.3 / +0.0; x4r55 BROKEN (window +4.7, dealt 4.3: a free roll from 5.5 kft misses the window). HOLDOUT 12: every r45 /
  r35 candidate qualifies (dealt +7.7..+9.9). DESIGN: NONE QUALIFIES (worst entry > +3 for all r45; x4r35 dealt +0.3)
  -> P1L as registered stops at the screen; no DEV.
- Diagnosis of the worst entry: all four worst games are wild_turkey 11-25 18:07 (s225096538 / 255236846 / 777037865 /
  3483118924), where cmb1 already converges (window 0.8-1.8). Trace (dec.py) WT s225096538: ho_pure starts at 5.8 kft
  with ATA 16 (up +9.8, right -13.0) and stable nulls BOTH by 3.6 kft (lateral -13 -> -1.5 while rolling out); at 4.4 kft
  ATA is still 6.5 (vertical +5.5) so x4r45 fires and the free roll breaks a converging solution. In GH_StR the error
  only diverges below 4.1 kft (ATA 5.0 min at 4.1 kft, then 5.7 / 6.7 / 7.5 / 8.3 down to 3.1 kft).
- P1L-R (refinement registered 09:13 before any of its games): same node, R 4,000 / 4,250 ft only: p1l_x3r40g35,
  p1l_x4r40g35, p1l_x5r40g35, p1l_x4r42g35, p1l_x5r42g35. Same SCREEN rule (design: window <= base - 1.0, dealt >=
  base + 2, worst entry <= +3; up to 3 qualifiers by window gain) -> same DEV / GATE / FINAL as registered above.
- 09:20 P1L-R SCREEN READ (pb_p1l.jsonl, +340 rows, 0 errors): DESIGN 56: x3r40 window -1.83 dealt +4.2 worst +1.4
  QUALIFIES; x4r40 -1.38 / +4.1 / +0.0 QUALIFIES; x4r42 -1.43 / +3.7 / +2.6 QUALIFIES; x5r40 / x5r42 -0.98 (window
  short of -1.0); HOLDOUT 12: all qualify (dealt +9.4..+10.5). Bench "lost" is biased (recorded foe nose).
  -> DEV candidates (ranked by window gain): p1l_x3r40g35, p1l_x4r42g35, p1l_x4r40g35. chain353 (DEV -> GATE).
- 10:01 P1L DEV READ (lab/results/p1l_dev.txt; chain353; rule 09:00): base nx2_b100.
    x3r40g35  sa2 96: 84-0-12 -> 85-0-11 +0.031 [-0.125, +0.188] dHP +0.8 flips +5/-4 | fin4 104: 98-0-6 -> 100-0-4
              +0.058 [-0.058, +0.173] dHP +2.7 flips +3/-1 | pooled +0.045 [-0.056, +0.147] deck 0 -> QUALIFIES (LEAD)
    x4r40g35  sa2 +0.031 | fin4 -0.058 (flips +0/-2) | pooled -0.015 -> no (gen < -0.03)
    x4r42g35  sa2 +0.000 | fin4 -0.029 | pooled -0.015 -> no (sa2 not > 0)
  GATE (sa3 192 + fin5 208, LEAD vs nx2_b100) started by chain353 at 10:01. Caveat (known, 11-25 AIM1 mechanism check):
  lab sa foes aim worse than real strong aimers (sa1 window 10.2 deg vs real 0.1-2.3), so lab parts understate a pass-1
  aim gain; the real-path bench is the direct evidence (x3r40: window -1.83 deg, pass-1 dealt +4.2 / +10.5 holdout).
- 10:0x P1L MIRROR-X (REPORTED, not a criterion; registered before any of its games): P1L LEAD and nx2_b100 vs our own
  head-on aimers in butterfly (closer to real strong-aimer precision than the sa pools: cmb1 mirror window 2.5 deg):
  opponents cmb1_a5rl7, os1f_xp19, p1_h9np, p1_h8n, aim1_051, aim1_018; 16 fresh seeds each (newseeds salt 11265,
  sides alternate) = 96 cells (lab/_chk/p1l_mx.txt) -> lab/results/p1l_mx.jsonl; run after the GATE.

## 11-26 BLO BUTTERFLY LOW FIGHT (deck guard) - registered 10:32, before any BLO DEV / GATE game
- Real evidence (scratchpad h9/allsum2.py + lowf.py on acmi_scrim_agent_3; live cmb1 bf = nx2_b100 bf): GH_StR bf
  11-25 22:49 / 23:43 = we lose 4 of 6 (191, 194, 247, 279 s), all the same script: merge ~15 s, foe runs,
  rd_chase 20-75 s, 2nd pass ~90 s low, ext_escape 100-130 s, reversal, then a LOW TURN FIGHT at 2-5 kft from ~140 s.
  In it our yaw = theirs (19.4-20.3 vs 19.0-19.4 deg/s), they are 22-50 kt faster, their ATA 58-65 vs our 74-89, and we
  spend 16-18 % of the fight in recover_hard_deck (bfly_mode guard). Our win 171 s fought at 5.9 kft: 0 % deck guard.
- Cause: bfly_mode still has the pre-DK guard: low_altitude(2,500 ft, 2.5 s) -> 3 s commit, aim 4,000 ft over the foe
  (the R2 "fires anywhere below 2,500 ft" exploit, fixed in neutral by DK 1,500 ft / 5 s split and LO lo_a5 aim 500).
- Lab gap: cmb1 bf games >= 140 s are 39-1 (f3_bf) / 20-1 (fin2_bf): no lab pool reproduces this fight -> new families.
- Variants lab/r2_tools/mk_blo.py on nx2_b100 -> my_agents/_sweep/finals/blo/ (only top child 4 = bfly_mode, its
  three guards; asserted): blo_n (neutral_mode guards copied exactly: NX2 _lo0 + _lo 500), blo_a5 (no _lo0), blo_15
  (_lo aim 1,500, no _lo0 = DK-era neutral guard).
- New GENERIC families lab/r2_tools/mk_blofam.py (descender = merge with press + gun, after T s drag the fight to a
  band at h and turn level there, own guard h - margin; + descending deck-hug), NOT replay-fitted: a22 = BLO DEV (8),
  a23 = BLO GATE (8, never in design / dev).
- DESIGN PROBE (design data only, never a criterion; lab/_chk/blo_probe.txt -> lab/results/blo_probe.jsonl): a14 +
  a15 + a8 + a6 low turners (18) x the 4 real GH_StR bf seeds, sides alternate, base + 3 variants. After the probe
  read, <= 3 candidates go to DEV (a variant that crashes or regresses there is dropped, none added).
- Cells lab/results/finals_scratch/blo_cells.py (newseeds rule): DEV salt 11266 blo_dlow (a22 x 8 = 64) + blo_dgen
  (fin6 x 1 = 104); GATE salt 11267 blo_glow (a23 x 16 = 128) + blo_ggen (fin7 x 2 = 208). --fast, sides alternate.
- DEV (scorer lab/results/finals_scratch/bloscore.py dev): QUALIFY iff low dpts > 0 AND low dHP >= 0 AND gen dpts
  >= -0.03 AND deckL (both parts) <= base + 1. LEAD = highest low dpts (tie low dHP, then blo_15, blo_a5, blo_n).
- GATE (LEAD vs nx2_b100; bloscore.py gate): PASS iff held-out low (a23) dpts > 0 AND gen (fin7) dpts >= -0.03 AND
  pooled bf dpts >= 0 AND deckL <= base + 1 AND neutral part (LEAD on f3_neu 416 vs the nx2_b100 rows of f3n_neu: the
  bfly latch leak) dpts >= 0 AND every non-butterfly nx_id cell identical; then battery >= 117.
- FINAL (after GATE PASS, registered now): NEW pools generated only after the GATE read: fin9 (FINAL2's 8 generator
  commands, fresh generator seeds) x 4 bf seeds (416) -> bf part dpts >= -0.03; a24 (8 new descenders, new params) x
  16 bf seeds (128) -> low part dpts > 0. Estimate = 4 x bf part >= 0 -> CONFIRMS. If P1L also confirms, the combo
  (P1L node + BLO guards, disjoint nodes of child 4) is built and must pass the same FINAL (fin9 + a24) vs nx2_b100
  with estimate >= the better single one's - 0.05 to replace it. Adoption / upload = the user's call.
- 11-26 10:45 P1L GATE READ (lab/results/p1l_gate.txt): FAIL. p1l_x3r40g35 vs nx2_b100: sa3 n 192 168-1-23 -> 155-1-36,
  dpts -0.203 opp-CI [-0.380, -0.036], dHP -5.6, flips +5 / -18; fin5 n 208 198-0-9-1X -> 197-0-10-1X, -0.014; pooled
  -0.105 [-0.196, -0.015], deckL 0 -> 0. DEV sa2 +0.031 did not hold on the held-out strong aimers. P1L CLOSED (no
  FINAL; fin8 not generated). Bench lesson: the open-loop real-path bench (+4.2 dealt) is blind to the closed-loop
  reaction of strong aimers to our free-roll pass-1 (they win more pass-1 trades when we leave stable mode).
  nx2_b100 stays RECOMMENDED.
- 11-26 10:57 BLO DESIGN PROBE READ (lab/results/blo_probe.jsonl, 72 cells / tree; design data only):
    nx2_b100 52-0-19-1X deckL 14 | blo_n 54-0-18 deckL 18 (+0.083) | blo_a5 57-0-15 deckL 15 (+0.208) |
    blo_15 63-0-9 deckL 9 (+0.458, dHP +26.2, flips +11 / -0).
  Without seed 3483118924: base 45-0-9 (deckL 6), all three variants 54-0-0 (+0.500, dHP +31..+36): the low fight
  after 60 s is won (base 60-140 s: 9 L). Seed 3483118924 (all press-type low turners): descending scissors, each
  head-on pass ~3.5 kft lower (12 / 24 / 34 / 44 s), press_always nose-low reversal at 3.5 kft (pitch -40 -> -62),
  guard fires at 2.6-3.2 kft, crash 51-53 s. Base crashes there as blue (8), blo_15 the same 9 blue cells, blo_n
  both sides (18), blo_a5 15. Rule -> blo_n and blo_a5 DROPPED (crash more than base); DEV = blo_15 only.
  Pre-existing hole noted (not in BLO): bf nose-low press reversal below ~4 kft vs deck-diving pressers.
- 11-26 11:14 BLO DEV READ (lab/results/blo_dev.txt): blo_15 QUALIFIES -> LEAD. a22 low n 64 61-0-3 -> 62-0-2, +0.047
  [+0.000, +0.141], dHP +2.7, flips +1 / -0; fin6 n 104 identical (+0.000); deckL 0 -> 0. Lab low pools are weak
  (base already 95 % W), so the lab signal is small; the real mechanism (gh_str 4 L) is the reason for the line.
- 11-26 11:56 chain355 stopped at blo_gneu: PowerShell names are case-insensitive, the GATE loop variable $c
  overwrote the candidate path $C -> 416 games "blo_ggen" not found, none scored (rows moved to
  blo_gneu_bogus_cand.errors.jsonl). Loop variable renamed; relaunched 18:26 (done parts resume from rows).
  GATE parts already played: a23 held-out low n 128 119-0-9 -> 120-0-7-1X, +0.023 [-0.047, +0.094], dHP +3.8, flips
  +2 / -1, deckL 1 -> 1; fin7 n 208 identical; nx_id b2b / perch 45 / 45 identical.
- 11-26 18:28 BDK DESIGN PROBE (design data only; lab/results/bdk_probe.jsonl on the BLO probe cells, base blo_15):
  lab/r2_tools/mk_bdk.py on blo_15, one node before bfly press_always: below F ft, foe not > 1,500 ft below, ATA > 90
  -> pure pursuit aiming A ft above the foe (nose-high reversal): bdk_f45a20, bdk_f45a10, bdk_f35a20. Purpose: the
  pre-existing seed-3483118924 nose-low reversal crash. Any BDK DEV / GATE needs new pools (registered before play).
- 11-26 19:04 BLO GATE READ (lab/results/blo_gate.txt): PASS. blo_15 vs nx2_b100: a23 held-out low n 128 +0.023
  [-0.047, +0.094] dHP +3.8 flips +2 / -1 deckL 1 -> 1; fin7 n 208 identical; pooled bf n 336 +0.009 [-0.019, +0.039];
  neutral f3_neu n 416 411-0-5 both, dpts +0.000, dHP +0.1 (2 cells differ by the bfly latch: rlf_12 s1918573006 blue,
  abt_01 s999768458 red, same tags); nx_id b2b / perch 45 / 45 identical. Battery running (chain355). FINAL pools
  fin9 + a24 generated now (after the read), cells blo_fcells.py, daemon chain356.
- 11-26 19:40 BDK PROBE READ (lab/results/bdk_probe.jsonl, base blo_15, design data): bdk_f45a20 69-0-3 deckL 0
  (blo_15 63-0-9 deckL 9; crash seed 16 / 18 W) but on the 54 low-fight cells 54-0-0 -> 53-0-1, dHP -3.0 (nose-high
  reversal bleeds speed in the level low fight = the real GH_StR mechanism BLO targets); bdk_f45a10 ex-crash 50-0-4
  (-0.222); bdk_f35a20 only +1 cell. Hole has 0 real occurrences (0 deck losses in 54 real bf). BDK CLOSED at probe.
- 11-26 19:41 BLO FINAL part a24 (untouched low family, 128): nx2_b100 120-0-8 -> blo_15 127-0-1, +0.164
  [+0.000, +0.398], dHP +8.0, flips +7 / -0, deckL 2 -> 0. fin9 bf part running.
- 11-26 20:24 BLO FINAL READ (lab/results/blo_final.txt): CONFIRMS. fin9 (untouched) bf n 416 399-1-16 both trees,
  identical (+0.000); a24 (untouched low family) n 128 120-0-8 -> 127-0-1, +0.164, dHP +8.0, flips +7 / -0, deckL
  2 -> 0. Estimate +0.000 pts / pairing on the generic pool (the guard rarely fires there), gains on low fights only.
  Battery 120 / 120. NEW RECOMMENDED blo_15 (my_agents/_sweep/finals/blo/blo_15.yaml, sha b07b70d7, frozen
  my_agents/_checkpoints/blo_15.yaml); fallback nx2_b100. Upload = the user's call. Real check: the 7 pending
  butterfly scrims (lab/SCRIMS_1126.md) on the same 4 bf seeds as the 11-24 / 11-25 cmb1 replays.

## 11-26 21:05 REAL SCRIMS 11-26 evening (64 files = 16 scrims, acmi_scrim_agent_3 19:47-20:52; own study only)
- Count check vs lab/SCRIMS_1126.md: 15 manifest scrims present, each 4 files with the fixed seeds (perch 2 seeds x
  2 roles) OK; +1 scrim not in the manifest (WhoAmI back_to_back 20:51); missing 5 (The_Chase bf 11-25 23:24,
  GH_StR b2b x 2, The_Chase neutral, horse_power neutral) = 20 files not delivered.
- Build: neutral nodes recover_hard_deck_lo0 = NX2 neutral (nx2_b100 or blo_15); every bf game stayed > 9.9 kft so
  the bf deck guard never fired -> these games are the same for nx2_b100 and blo_15.
- Record 32-5-27: neutral 8-4-8 (Latex 4-0; LOVEATTACK 0-4 twice, tick-identical; Wild_Turkey 4-4D-0 over 2 scrims),
  bf 13-1-10 (JUJU 4-0, CITYHUNTER 3-1, WhoAmI 0-4, Latex 2-1-1, WT 2-2 x 2), b2b 6-6 (WhoAmI 4-0, JUJU 2-2,
  WT 0-4), perch 5-3 (WhoAmI 2-2, WT 3-1).
- NEW: LOVEATTACK neutral agent (was a low turner 11-22 / 11-23): pulls straight up at the start (pitch +81 at 6 s,
  over the top inverted ~15 s at 168 kt, dives back at 300 kt); we follow with press_always to pitch +61 and sit in
  stall_guard 18-30 s at 157-185 kt; then the rolling fight goes its way (foe ATA 10-25 deg better each cycle) and it
  kills at 70-105 s, taking 0 HP in 3 / 4. Same pattern on all 4 seeds.
- WT neutral draws (4, seeds 3683890511 / 3983940447, both scrims): symmetric Lufbery at 1.1-1.8 kft, both 275-300 kt
  19-22 deg/s, we in recover_hard_deck_lo0 or press; our ATA closes 66 -> 40 by 300 s (< 30 never reached). Wins on
  the other 2 seeds came at 200-290 s.

## 11-26 21:05 LP0 - own-tree vertical opener probe (DISCOVERY / design data; registered before any LP game)
- Trees: lab/r2_tools/mk_lp.py -> lab/archetypes/lp0/ = blo_15 + one neutral_mode node after stall_guard: elapsed <
  T -> pure, g 1.0, g_full 20, aim_above A (T 8 / 12 s x A 3,000 / 5,000 ft) + lp_mirror (= blo_15).
- Cells lab/_chk/lp0_probe.txt: blo_15 vs the 5 x 16 fresh seeds (newseeds 11270) x both sides, neutral (160).
- Read (design only): PROXY iff some LP member beats blo_15 >= 60 % of its 32 games (blo_15 W <= 40 %), with the
  mirror as control. If PROXY: (a) that opener is itself a candidate for our tree (needs its own registered DEV /
  GATE / FINAL vs broad neutral pools), (b) responses to it are designed vs the LP family.

## 11-26 21:3x XB - neutral deck-stalemate breaker (design probe registered before any XB game)
- Why: real WT neutral 4 / 8 no_contact = 0 pts (level Lufbery at the deck, we in recover_hard_deck_lo0); LP0 so far
  blo_15 vs its own tree + opener = 0-0-2-30X (both locked at ~1,020 ft, ATA ~70 each, 300 s). X = 0 pts; ONE hit
  turns it into a timeout win (rulebook 5 #6 / #7).
- Variants (lab/r2_tools/mk_xb.py, blo_15 + ONE change: neutral deck_guard lo0 branch flies ACTION once elapsed >= T,
  else the old lo0): xb_a15 (T 150, pure aim +1,500 = yo-yo up out of the deck plane), xb_a30 (T 150, aim +3,000),
  xb_ld10 (T 150, lead 1.0 aim 0), xb_a15t90 (T 90, aim +1,500). Steep branch / deck_stab unchanged.
- DESIGN PROBE lab/_chk/xb_probe.txt (123): lp_t8_a3k x 16 LP0 seeds x 2 sides (X proxy, 32) + the 91 nx2r_nx2_f1
  cells (a21 low family, spent NX2 gate pool) where nx2_b100 played > 90 s. blo_15 + 4 variants.
- QUALIFY (design): X proxy X -> W/timeout-W >= 8 / 32 AND on the 91 low cells points >= base, deckL <= base + 1.
  Pick <= 2 by points. A qualifier goes to a registered DEV / GATE / FINAL on NEW generic pools (written before use).
- 21:3x XB VALIDATION RULES (registered before any XB game; base = blo_15 on the same cells; LEAD = the probe pick):
  New generic pools (lab/r2_tools/mk_mir.py: blo_15 neutral re-tuned - deck floor, lo0 aim, press aim / lead,
  one_circle_slow aim, climb opener; values differ per pool): m25 = DEV, m26 = GATE, m27 = FINAL (built only after the
  GATE read). Seeds: DEV lab/_chk/xb_dmir.txt (m25 x newseeds 11271 8 x 2 sides, 128), GATE lab/_chk/xb_gmir.txt
  (m26 x newseeds 11272 8 x 2, 128). Games ending before T are identical by construction; "long cells" below = cells
  whose nx2_b100 row lasted > T - 5 s.
  DEV  : (a) xb_dmir dpts > 0, flips + > flips -, deckL <= base + 1; (b) long cells of f3n_neu (fin6 + fin7 neutral):
         dpts / game >= -0.02, deckL <= base + 1.
  GATE : (a) xb_gmir dpts > 0, flips + >= 2 x flips -, deckL <= base + 1; (b) long cells of nx2r_nx_f1 (a20 low family,
         not in the XB design probe) dpts / game >= -0.02, deckL <= base + 1; (c) long cells of nx2r_nx_ga + nx_f2 +
         nx2_f2 dpts / game >= -0.02; (d) nx_id identity 60 / 60; (e) battery >= 117.
  FINAL: (a) m27 x newseeds 11273 8 x 2 (128) dpts > 0, deckL <= base + 1; (b) long cells of fin9 x 1 neutral seed set
         (drawn after the GATE read) dpts / game >= -0.02, deckL <= base + 1.
  REAL BENCH (necessary, optimistic): playback on the 4 real WT X files + all 11-26 neutral files: >= 1 X -> W and
  0 real W -> non-W.
- 21:36 LP0 READ (lp0_probe, 160 - 24 mirror rows still running): blo_15 vs lp_t8_a3k / t8_a5k / t12_a3k 0-0-2-30X each,
  vs lp_t12_a5k 6-0-0-26X, vs lp_mirror (= itself) 8 / 8 X so far. PROXY rule (some LP member >= 60 % wins vs blo_15)
  NOT met -> the LOVEATTACK loss is NOT reproduced by our own tree + a climb opener (its later rolling fight is better
  than ours); the opener is no candidate for us (X vs our tree). NEW FACT: our tree vs near-copies of itself locks
  into deck stalemates ~94 % X -> XB has a lab proxy.
- 21:30 SV bench (design data; lab/r2_tools/mk_sv.py: foe_above H + below_fighting_speed V -> pure aim A below the foe,
  before one_circle_slow; scratchpad s1126/svbench.py vs the 4 LOVEATTACK recorded paths, open loop, 45 s): blo_15
  reproduces the real path (div None, stall 11.6-14.0 s); sv_h20v25a25 stall 0-7.4 s, 25 s speed 184-199 vs 153-160 kt
  but Es 0.5-1.5 kft lower at 30-40 s and no better angles vs the recorded (non-reacting) foe. No closed-loop proxy ->
  SV parked (not built further).
- 21:4x LP0 FINAL READ (160): blo_15 vs lp_mirror 0-0-0-32X; vs lp_t8_a3k / t8_a5k / t12_a3k 0-0-2-30X; vs lp_t12_a5k
  6-0-0-26X. Proxy rule not met (see 21:36).
- 21:4x XB PROBE AMENDED before any probe game (one design trace only: xb_a15 vs lp_t8_a3k s661499118 red stays X and
  our ATA worsens 70 -> 82-92 vs foe 58-67 after the climb = leaving the turn plane costs angle): drop xb_a30 /
  xb_a15t90 (same direction); add xb_s0 (T 150, pure aim 0, g_burst 0 = sustained envelope: keep / build speed, turn
  rate rises with speed below corner), xb_lvl12 (T 150, pure aim_alt 1,200 ft = all lift into the level turn),
  xb_lag15 (T 150, lag 1,500 ft). Probe trees: blo_15, xb_a15 (control), xb_ld10, xb_s0, xb_lvl12, xb_lag15. Rules
  unchanged.
- 21:5x DATA NOTE (no build): real perch over all scrims 11-23..11-26 (40 files): attack 17-5, DEFENCE 4-14 (GH_StR
  x 10, WT x 3, ...); defence kill times 60 / 60 / 60 / 64 / 64 / 64 / 79 / 79 / 80 / 206 s = the 20 deg cone step at
  60 s (attacker parks at ATA 16-33 deg, 1.7-2.5 kft, then fires once the cone widens; our deck recovery at 60 s is the
  steady moment). Lab agrees: 125 / 163 lab pdef losses of the recent builds fall at 60-90 s. Already attacked by PDT /
  PDT2 / PDT3 / PDT3b / OS1 / DX (all closed) -> no new line opened here now.

## 11-26 22:0x PLN - neutral press law, own-tree lead pursuit (DISCOVERY probe; registered before any PLN game)
- Why: real LOVEATTACK neutral 0-4 with equal turn rates but its nose 10-25 deg closer each rolling-fight cycle; our
  neutral press_always (pure aim 0) has never been searched (LP0: our tree + opener only stalemates us).
- Variants (lab/r2_tools/mk_pln.py, blo_15, neutral_mode only): pln_ld3 / ld6 / ld10 = press_always lead 0.3 / 0.6 /
  1.0 s; pln_ld6oc = ld6 + one_circle_slow lead 0.6.
- Probe lab/_chk/pln_probe.txt (168): h2h vs lp_mirror (= blo_15) x newseeds 11274 16 x 2 (32); lp_t12_a5k x same (32);
  fin3 half of nx_ga (104, broad; spent NX pool = design data here). Base blo_15 on the lp_t12_a5k + broad cells (the
  mirror base is X by symmetry, LP0 32 / 32).
- Read (design): h2h W share, broad dpts vs blo_15, deckL. LEAD iff h2h W >= 8 / 32 AND broad dpts / game >= -0.02
  AND deckL <= base + 1; a lead then needs its own registered DEV / GATE / FINAL (new pools + fresh seeds).
- Runs after the XB probe + XB bench (CPU queue).
- 23:20 XB PROBE (partial, 580 / 738; design data): no variant meets the registered rule (X proxy X -> W >= 8 / 32):
  the mirror Lufbery is untouched by every variant. xb_a15 low 86-0-2-3X -> 56-0-6-29X (-0.989 / g: climbing out
  of a won level fight = X); xb_s0 (g_burst 0) X proxy 30 L, low -1.50 / g (instantaneous G is what wins the low
  turn); xb_lvl12 low -0.058, deckL 0 -> 2; xb_ld10 X proxy unchanged BUT low 86-0-2-3X -> 89-0-2-0X (all 3 base X
  -> W, flips +3 / -0, dHP +7.0 / g, deckL 0 -> 0). XB as registered = CLOSED (xb_lag15 still finishing, reported
  only).

## 11-26 23:20 XB2 - lead pursuit in the late low level fight (xb_ld10) - registered before any XB2 game
- Hypothesis from the XB probe (post hoc, so only untouched data decides): after 150 s, the neutral lo0 branch flying
  LEAD pursuit (lead 1.0 s, g 1, g_full 20, aim 0) instead of pure converts late low-level stalemates (real WT X
  type, foe level / above us) into wins and costs nothing. Tree fixed: my_agents/_sweep/finals/xb/xb_ld10.yaml.
- New generic low families (lab/r2_tools/mk_lopool.py, heights / params unused by a13-a21): a25 DEV, a26 GATE, a27
  FINAL (built only after the GATE read). Cells: lab/_chk/xb2_dlow.txt (a25 x newseeds 11275 8 x 2, 128),
  xb2_glow.txt (a26 x newseeds 11276 8 x 2, 128); mirror pools m25 (xb_dmir) / m26 (xb_gmir) / m27 as harm checks;
  long cells (> 145 s) as in XB. Scorer lab/results/finals_scratch/xb2score.py, daemon lab/r2_tools/chain358.ps1.
- DEV  : a25 dpts >= 0, flips - <= flips +, deckL <= base + 1; m25 and f3n long dpts / game >= -0.02, deckL <= base + 1.
- GATE : a26 flips + >= 2 x flips -, deckL <= base + 1; POOLED a25 + a26 dpts > 0; m26, nx2r_nx_f1 long, broad long
         each >= -0.02 / game with deckL <= base + 1; nx_id 60 / 60 identical; battery >= 117.
- FINAL: a27 x newseeds 11277 8 x 2 dpts >= 0; POOLED a25 + a26 + a27 dpts > 0; m27 x newseeds 11278 8 x 2 and fin9
         long cells each >= -0.02 / game with deckL <= base + 1.
- REAL BENCH (necessary): xb_bench (20 real 11-26 neutral files incl. the 4 WT X): 0 real W -> non-W; X conversions
  reported.

## 11-27 00:05 REAL SCRIMS 11-26 late (15 new files, 23:03-23:30; build = same as 20:33 = nx2_b100 / blo_15 neutral + b2b)
- WhoAmI neutral 4-0 (W 182 / 84 / timeout 300 (100 v 22.8) / 64 s). The_Chase neutral 2-1, 3 of 4 files (seed
  3683890511 missing). Wild_Turkey neutral 2-0-0-2X = tick-identical repeat of the 20:33 scrim (same seeds, same
  builds: W 223.4 / 287.9 s, X on 3983940447 + 3683890511). The_Chase b2b 3-1 (L s1852206098 0 v 17.2 at 28.7 s).
- The_Chase neutral L s3824149955 (0 v 82.9, 191.6 s): low head-on pass at 60-68 s, both ~1.6-2.1 kft, foe 200-300 ft
  BELOW us. 65.5 s deck_guard fires (alt 1940, pitch -9) -> recover_hard_deck (aim 4000 above) during the firing
  pass: our ATA 19 -> 39, foe ATA 7-8 -> we take 93.5 in 2.6 s, deal 17 (at ATA 19). Same shape on s3983940447 (W
  24 HP left, took 76 at 65 s ATA 11). Hypothesis "deck guard steals the low firing pass" -> scanning all real
  neutral files for damage taken by our node (scratchpad dgscan) before any design.
- 11-27 07:46 machine reboot killed every job (XB2 DEV xb2_dlow 164 / 256, XB probe 703 / 738, XB bench, PLN probe,
  dgscan). Power overlay still Best performance (AC). 07:58 XB probe finished; 07:59 chain358 relaunched (resumes).
- XB PROBE FINAL (738, design data): xb_lag15 X proxy deckL 2 -> 10, low -0.297 / g (flips +3 / -12) -> no. Pick
  none (registered rule). Only xb_ld10 low +0.099 / g (+3 / -0) stands = XB2 (running).

## 11-27 08:20 DGF - neutral deck-guard firing window (design; registered before any DGF game)
- Evidence (scratchpad dgscan, 144 real neutral files 11-19..11-26, our callsign): damage taken by our node
  press_always 1,727 (44 %), gun_track 1,449 (37 %), recover_hard_deck_lo 471 (12 %, 160 of it "outaimed" = foe ATA
  < 12, ours > 15), one_circle_slow 153, recover_hard_deck 87, lo0 13. 9 games lost >= 20 HP inside recover* nodes
  (8 L, all top teams: maechuri_6, secret_juju x2, loveattack x3, the_chase x2 + 1 W). Two shapes: (A) LOW HEAD-ON
  FIRING PASS, foe below us, deck_guard lo branch lifts the nose (The_Chase 11-26 x2 at 65 s: 94 + 76 HP, our ATA
  19-28 vs foe 8-13, HCA 162-165) - current build; (B) late (> 180 s) foe abeam / behind at the 30 deg cone edge
  while we recover (our ATA 63-118) - defensive, not addressed here.
- Variants (lab/r2_tools/mk_dgf.py, blo_15, only neutral deck_guard's recover_hard_deck_lo action changes): inside
  that branch, GATE -> dg_fire (pure, g 1, g_full 20, aim 0, track 3000 / 30 = gun_track) else old action.
  dgf_r30 GATE in_gun_envelope(3,000 ft, 30 deg); dgf_r40 (4,000, 30); dgf_ho40 is_head_on(120) + (4,000, 30);
  dgf_r40a20 built, not probed. The steep branch (6 s to 1,000 ft) still owns the deck.
- PROBE (design, lab/_chk/dgf_probe.txt 224 = a20-a23 spent low families x newseeds 11280 2 x 2 + sa1 strong aimers x
  newseeds 11281 1 x 2), daemon lab/r2_tools/chain359.ps1 (4 workers beside XB2). Read: dpts, flips, dHP, deckL vs
  blo_15. LEAD = best dpts with dpts / game >= 0, flips- <= flips+, deckL <= base + 1. Real bench (27 real 11-26
  neutral files): necessary, 0 real W -> non-W. A lead then gets registered DEV / GATE / FINAL on fresh pools.
- 11-27 08:45 XB REAL BENCH (27 real 11-26 neutral files, recorded foe = open loop): xb_ld10 vs blo_15: 0 real W ->
  non-W (WT 203300 W 100/0 -> 87/0), WhoAmI 230304 timeout W 100/22 -> kill W; the 4 WT X stay X (0 / 4) -> the
  motivating real case is NOT converted; XB2 continues as registered (lab low-family gain only), expectation low.
- 11-27 08:50 XB2 DEV = FAIL (decided before the remaining pools): xb2_dlow (a25, complete 128) base 110-0-16-2X ->
  110-0-18-0X, dpts 0, flips +2 / -2, dHP +2.4 / g, deckL 0 -> 2 > base + 1 (registered deck rule). The 2 X -> W are
  paid by 2 new deck crashes. chain358 stopped (xb2_dmir 105 / 256 partial, not read for the verdict). XB / XB2
  line CLOSED; xb_ld10 not adopted. CPU moved to DGF (probe relaunched 6 workers, resumes).
- 11-27 09:15 PLN REAL BENCH (4 unique real LOVEATTACK 11-26 files, recorded foe path): blo_15 0-4 (lab L, = real)
  vs pln_ld3 2-2, pln_ld6 4-0, pln_ld10 4-0, pln_ld6oc 4-0. CAVEAT: every PLN run diverges at 3.7-6.2 s, so the foe
  flies its recorded path blind for ~290 s -> heavily optimistic, NOT evidence of a closed-loop gain. Real shape (trace
  201259 s3983940447): each merge the foe enters with 15-20 deg better ATA (36 / 54 / 66 / 78 / 90 s: ours 45-51 vs
  its 17-30), it dives for speed and pulls up into us while we pure-pursue high and slow. 09:14 PLN probe launched
  as registered (chain360.ps1, 2 workers until DGF probe ends).
- 11-27 09:30 DGF CLOSED at probe. Real bench (27 files): all 3 variants identical to blo_15 on 25 files; The_Chase
  231600 L stays L (0 / 73 -> 0 / 38), The_Chase 231600 W gets worse (32 / 0 -> 5-8 / 0: firing through the low pass
  also exposes us longer). Lab probe partial (333 / 896): dgf_r30 = blo_15 on all 109 paired low cells. No lever.
  DGF probe stopped; CPU -> PLN probe (8 workers, resumed 09:30).

## 11-27 09:50 PLN DEV / GATE / FINAL (registered before any PLN probe row is read; cells drawn 09:45)
- PROBE LEAD (adds a tie rule to the 11-26 rule, written before the read): among qualifiers (h2h W >= 8 / 32 vs
  lp_mirror, broad + lp_t12 dpts / game >= -0.02, deckL <= base + 1) the highest broad dpts; tie -> smaller lead.
- Untouched-in-neutral pools (one-pass scan of every result row): fin9, sa2, sa3, m26, a26, unseen10, p2val. Cells
  (lab/r2_tools/mk_newcells.py, newseeds rule = os1.used_seeds, every member x N fresh seeds x both sides):
  DEV   pln_d_p2 (p2val x 1, 208) + pln_d_sa2 (sa2 strong aimers x 1, 96)                                 = 304
  GATE  pln_g_f9 (fin9 x 1, 208) + pln_g_sa3 (sa3 x 1, 96) + pln_g_m26 (m26 own-tree variants x 4, 64)
        + pln_g_un (unseen10 x 2, 72) + pln_g_id (= nx_id: bf / b2b / perch att / perch def identity, 60)    = 500
  FINAL pln_f_f10 (NEW fin10 = FINAL2's 8 generator commands with fresh generator seeds, generated only after the
        GATE read, x 1 x 2 = 208) + pln_f_a26 (a26 low family x 4, 64)                                     = 272
- DEV PASS: pooled dpts > 0, flips + > -, dHP >= 0, sa2 part dpts / game >= -0.03, deckL <= base + 1, X <= base + 2.
- GATE PASS: pooled (f9 + sa3 + m26 + un) dpts > 0, EACH part dpts / game >= -0.03, deckL <= base + 2, X <= base + 3,
  identity 60 / 60, battery >= 117.
- FINAL CONFIRMS: fin10 dpts >= 0 AND pooled DEV + GATE + FINAL dpts > 0, deckL (FINAL) <= base + 1.
- Scorer lab/results/finals_scratch/plnscore.py. CONFIRMS -> PLN LEAD = new recommendation (blo_15 + neutral press
  lead); real bench (27 files) must keep every real W.
- 11-27 09:50 chain361 bug: its wait loop used Select-String on a missing status file = statement-terminating error
  inside a script -> the while statement aborted, the daemon scored the PARTIAL probe (206 / 840 rows: base + part of
  pln_ld3) and logged "no lead". Seen by me before any action: pln_ld3 h2h vs lp_mirror 0 W / 24 (partial). Nothing
  acted on; outputs deleted, guard fixed (Test-Path first), daemon relaunched 09:56, waits for chain360's exit line.
  Same trap exists in any daemon that Select-Strings a file before it exists.

## 11-27 10:00 SPD - neutral speed floor above the foe (design; registered before any SPD game)
- Evidence (scratchpad merge.py, 4 unique real LOVEATTACK 11-26 games, state at 5,000 ft before each merge < 2,500 ft):
  from the 2nd merge (~40 s) on we enter 3-5 kft ABOVE it and 50-90 kcas SLOWER (217-252 vs 283-317); it trades
  height for corner speed, we keep full-g pure pursuit high and slow -> its ATA at merge entry 15-25 deg better, kills
  70-105 s. Energy deficit, not aim precision (agent design rule: speed / energy first).
- Variants (lab/r2_tools/mk_spd.py, blo_15, one node in neutral_mode before one_circle_slow): below_fighting_speed V,
  foe_below 1,500 ft, not merged 3,000 -> spd_floor (pure, g_burst 0 = sustained, aim A). spd_v260 (V 260, A 0),
  spd_v260d (V 260, A -1,000), spd_v280 (V 280, A 0); spd_v260g5 (g 0.5) built, not probed.
- PROBE (design) lab/_chk/spd_probe.txt 232 = dgf_p_sa (sa1 strong aimers x 1 x 2, 96) + pln_probe non-mirror part
  (lp_t12_a5k 32 + nx_ga half 104); blo_15 rows reused from dgf_probe / pln_probe (same tree hash, same cells).
  LEAD = best dpts with dpts / game >= 0, flips - <= flips +, deckL <= base + 1, X <= base + 2. Real bench on the 4
  LOVEATTACK files: merge-entry kcas / altitude (mechanism check only, outcome open loop = optimistic).
  A lead gets its own DEV / GATE / FINAL on pools still untouched after PLN.
- 10:10 SPD REAL BENCH (4 unique LOVEATTACK files): blo_15 0-4 -> spd_v260 4-0 (100/0, 18/0, 36/0, 63/0), spd_v260d
  4-0 (100, 48, 51, 70 HP left), spd_v280 4-0 (100, 7, 31, 64). Divergence 35.0-48.0 s = when spd_floor first fires
  (real game: 33-36 s at 21 kft, 214-265 kcas, foe 3.8 kft below) -> the loop opener + 2nd merge are replayed
  faithfully; the deciding merges (55-90 s) are after divergence = still optimistic. 10:11 SPD probe launched
  (chain362, 3 workers beside PLN probe; 696 cand games, base rows reused).
- 11-27 11:19 PLN PROBE READ (840, registered rule): NO LEAD -> PLN CLOSED. h2h vs lp_mirror W: ld3 0 / 32, ld6 0,
  ld6oc 0, ld10 6 / 32 (< 8). broad + lp_t12 (136, base 107-0-3-26X): ld10 113-0-21-2X +0.132 / g but L 3 -> 21,
  dHP -13.3 / g, deckL 2 -> 5; ld6 110-0-22-4X +0.066 deckL 2 -> 8; ld6oc 110-0-24-2X +0.066 dHP -14.4; ld3 +0.044.
  Every gain is X -> W on the X-heavy lp_t12 cells; lead pursuit loses won fights (W -> L). Real bench 4-0 was the
  open-loop artefact (divergence 4-6 s). CPU -> SPD probe (7 workers, resumed 11:20).

## 11-27 11:35 SPD DEV / GATE / FINAL (registered before any SPD probe row is read)
- PLN had no lead, so its DEV / GATE / FINAL cells were NEVER played -> still untouched; SPD reuses them with the
  SAME rules (11-27 09:50 PLN DEV / GATE / FINAL block): DEV pln_d_p2 + pln_d_sa2; GATE pln_g_f9 + pln_g_sa3 +
  pln_g_m26 + pln_g_un + nx_id identity + battery >= 117; FINAL fin10 (pln_final_prep.sh, generated only after the
  GATE read) + pln_f_a26. Outputs lab/results/spd_*.jsonl; scorer finals_scratch/spdscore.py; daemon chain363.ps1.
- SPD probe LEAD rule as registered 10:00 (best dpts with dpts / g >= 0, flips - <= +, deckL <= base + 1, X <= base +
  2). Real bench (27 files) must keep every real W before any recommendation.
- 11:58 SPD REAL BENCH (all 27 files, read before the probe verdict): spd_v260 keeps every real W (WhoAmI 230303 W
  100 -> 77 HP; WhoAmI 230304 s3983940447 timeout W 100 / 22 -> 100 / 94, thin); spd_v260d and spd_v280 turn that
  real timeout W into X (no_contact) -> both FAIL the real-bench necessity whatever the probe says. The_Chase L stays
  L (spd_floor never fires there), WT X stay X. LOVEATTACK 0-4 -> 4-0 for all three (optimistic after 35-48 s).
- 12:15 SPD PROBE READ (928, design): LEAD spd_v260 (registered rule): 203-0-3-26X -> 204-0-2-26X, +0.013 / g, flips
  +1 / -0, dHP +0.9, deckL 2 -> 0. spd_v260d -0.013 (+1 / -2); spd_v280 -0.039 (+1 / -4, deckL 2 -> 4). The floor
  fires rarely in lab pools (high-slow-above-foe geometry is LOVEATTACK-specific); lab = harmless, real bench = the
  only gain signal. chain363 DEV started 12:15 (pln_d_p2 + pln_d_sa2 cells, outputs spd_d_*).
- 12:25 SPD SIDE TEST (info, does not gate; registered before any game): lab pools barely trigger spd_floor, so a
  closed-loop check of the mechanism needs opponents that fight that way. NEW generic archetype family bz1
  (lab/r2_tools/mk_bzfam.py: vertical opener, dives below the foe at sustained g whenever slow, lead-turns head-on
  merges; 8 fixed-param members, NOT replay-fitted) x newseeds 11298 4 x 2 (lab/_chk/spd_bz1.txt, 64). blo_15 vs
  spd_v260, chain364 (2 workers beside DEV). Read: dpts, flips, dHP; plus how often spd_floor changes the result.
- 13:00 SPD SIDE TEST READ (bz1, 64): blo_15 64-0-0 (dHP +99.4 / g) = spd_v260 64-0-0 (+100) -> UNINFORMATIVE: the
  hand-built energy fighters are far weaker than LOVEATTACK; no closed-loop proxy for the real 0-8 exists in the lab.
- 13:03 SPD DEV READ (registered gain rule): FAIL. pln_d_p2 (p2val, 208) 206-0-2 = 206-0-2, flips 0 / 0, dHP +0.1 /
  g; pln_d_sa2 (sa2, 96) 92-2-2 = 92-2-2, dHP -0.4 / g; pooled dpts 0 / 304, dHP -32 total. spd_floor does not change
  one lab result in 304 untouched cells (+1 / -0 in the 232 probe cells). GATE / FINAL cells still NEVER PLAYED.

## 11-27 13:10 SPDR - spd_v260 as a non-inferiority + real-bench lever (registered before any GATE / FINAL cell plays)
- Same design as NX2R (11-26 02:27, adopted): the lab cannot show the gain (no lab opponent flies the real
  LOVEATTACK energy fight; bz1 side test 64-0 for both), so lab = non-inferiority, real bench = the lever.
- Disclosure: SPD failed its DEV GAIN rule (flat, 0 / 304). SPDR is a new, weaker claim ("does no harm, fixes a real
  weakness"); DEV data are context only. Tree fixed: my_agents/_sweep/finals/spd/spd_v260.yaml.
- LAB (all must hold, base blo_15, finals_scratch/spdrscore.py):
  (a) GATE untouched pln_g_f9 + pln_g_sa3 + pln_g_m26 + pln_g_un (440) pooled: dpts / g >= -0.02, flips - <= flips +
      + 1, deckL <= base + 1, X <= base + 1; (b) nx_id identity 60 / 60; battery >= 117;
  (c) FINAL fin10 (generated only after the GATE read) + a26 (272) pooled: dpts / g >= -0.02, flips - <= flips + + 1,
      deckL <= base + 1.
- REAL BENCH (read 10:10 / 11:58, fixed): LOVEATTACK 4 unique L -> >= 2 W (got 4 / 4) AND 0 real W -> non-W (0 / 19
  lost; WhoAmI s3983940447 timeout W thinner, 100 / 22 -> 100 / 94). Open loop after 35-48 s = optimistic.
- ALL PASS -> spd_v260 = new recommendation (blo_15 + one neutral node). Any FAIL -> SPD closed, blo_15 stays.
  Daemon lab/r2_tools/chain365.ps1 (8 workers).

## 11-27 14:05 GSB - b2b pass-2 stable gun law only at LARGE aim error (registered before any bench / lab game)
- Origin (post hoc, disclosed): 11-25 B2C-gs bench (closed) was bimodal - the stable twin before gun_track gained big
  where base pass-2 window ATA was ~20 deg (20.8 -> 3.5, 21.0 -> 3.7, 24.6 -> 4.5) and lost big where it was small
  (6.6 -> 25.4, 1.9 -> 13.2). GSB = blo_15 + mk_b2c "gs" node in every b2b cell (top children 0-3 only) + gate
  inverter(in_gun_envelope 3,950 ft / A deg) = fire the stable law only while our ATA > A. Trees gsb12, gsb15
  (lab/r2_tools/mk_gsb.py -> my_agents/_sweep/finals/gsb/). Neutral / bf / pdef / perch untouched (asserted).
- SCREEN on the 24 real b2b files in acmi_scrim_agent_3 (11-25 GH_StR x 8, 11-26 secret_juju / WT / WhoAmI /
  The_Chase x 16; never benched with any gs variant; the 11-25 GH_StR files were read at result level only).
  pbbatch 300 s, base blo_15 (same b2b children as the live builds -> div None expected). Valid game = bbgs rules
  (base reproduces real through pass 2, cand diverges no earlier than pass-2 entry - 3 s). Per variant:
  median pass-2 window ATA <= base - 1.0 deg AND mean pass-2 dealt >= base + 2 HP AND valid >= 12 AND no game where
  base (div None) wins and cand does not. Pass -> registered lab DEV / GATE / FINAL on fresh b2b cells; fail -> closed.
- 14:18 GSB SCREEN READ (24 real b2b files, gsbscore.py): CLOSED both. Valid 13 / 24 (10 base off real - the 11-25
  GH_StR files do not reproduce, 1 no pass 2). gsb12: median pass-2 ATA 7.97 -> 7.97 (rule needs <= 6.97), mean
  pass-2 dealt 24.5 -> 29.9 (+5.4, rule +2 met), real W lost 0, open-loop non-W -> W 2 (WT s?, The_Chase). gsb15:
  ATA 7.97 -> 7.97, dealt +3.6. ATA leg fails -> closed as registered (gain sits in 3-4 games, not the aim error).
- 14:33 SPDR GATE READ (spdrscore.py gate, lab/results/spdr_gate.txt): FAIL. Pooled 440: 380-0-2-58X -> 380-0-0-60X,
  dpts 0.000, flips +2 / -2, dHP +0.5 / g, deckL 0 -> 0; identity 60 / 60; battery 120. Failing leg: X <= base + 1
  (60 > 59) - the 2 fin9 base losses become no-contact X under spd_v260 (0 points both ways). Registered rule -> SPD /
  SPDR CLOSED; spd_v260 not adopted; FINAL cells (fin10 / a26) never played. blo_15 stays.

## 11-27 14:48 HH - b2b slow-cell opener: hold height instead of the split-S (design probe; registered before any game)
- Real b2b is the biggest real points sink: 16-11 (59 % W) on unique 11-18..11-26 files vs 96 % in lab b2b pools.
  Slow cells (seed % 4 = 1 / 3, 280-320 KCAS start): after the 2 s extend our press_always opener is a split-S
  (inverted, pitch to -88 deg, -3.5 to -5 kft, 365 KCAS); real foes make a knife-edge level turn, stay 1.3-2.4 kft
  above and dive late; at pass 1 our elevation error is 5-6 deg vs their 1-2 (cell 1 P1 trade -6.6 HP / game); after
  the merge we bleed to 210-280 KCAS while the foe splits low and fast.
- Lab proxy: hand-built hh1 / hh2 (mk_hhfam.py) could not aim in the dive (design bug / no stable tracking) - unused.
  hh3 (mk_hh3.py fam) = blo_15 + ONE hold_high node in the slow-cell subtrees (8 fixed params) = mirror mutants
  (style class like the mx pools, NOT replay-fitted). Smoke (design data): hold-high members that arrive 1.3-2.3 kft
  above win pass 1 (we take 82-86, deal 50-62; el 4.2-4.7 vs 0.2-1.3) = the real signature.
- Candidates (mk_hh3.py cand, top children 1 + 3 only, asserted): hhc_a0_g05 (aim 0, 9 s, g 0.5), hhc_a3_g05 (300 ft,
  8 s, 0.5), hhc_a5_g06 (500, 9, 0.6), hhc_a10_g04 (1,000, 8, 0.4).
- DESIGN PROBE (design data only): lab/_chk/hh_probe2.txt = hh3 x newseeds 11300 4 + fin9_b2b x 11301 2 + mx13 x
  11302 1 (cell 3) + mx13 x 11303 1 (cell 1), slow cells only, both sides (344). Read: dpts, flips, dHP, P1 trade.
  A candidate goes to a registered DEV only if it gains on hh3 AND is not worse on fin9_b2b + mx13 (dpts >= 0).
- 15:42 HH PROBE READ 1 (design data, hhscore.py): hhc_a0_g05 (344) hh3 +0.156 / g (46-0-18 -> 48-4-12), generic
  (fin9_b2b + mx13, 280) +0.179 (flips +32 / -14), by cell c1 +0.302 (L 28 -> 12) / c3 +0.047; dHP ~0. hhc_a3_g05
  (aim +300, 259 of 344 played) hh3 -0.844, c3 -0.733 (climbing variants lose) -> a5 / a10 STOPPED unplayed
  (dominated direction). The g limit (0.5 vs press_always 1.0) is the working part, not the aim offset.
- PROBE ROUND 2 (same cells, design data; selection bias disclosed - DEV on fresh cells decides): hhc_a0_g03 (g 0.3),
  hhc_a0_g07 (g 0.7), hhc_a0_g05c1 (cell 1 only). The best of {a0_g05, round 2} by pooled dpts (ties -> fewer flips -)
  goes to a registered DEV.
- 15:5x HH DEV / GATE / FINAL REGISTERED (before any of these games; lead = probe pick, named in the next entry).
  Held-out real-like families hh4 / hh5 / hh6 (mk_hh3.py fam; own fixed param tables, never in the probe). Cells
  (lab/results/finals_scratch/hh_cells.sh, mk_newcells balanced: seeds alternate cell 1 / 3, both sides; first draw
  15:48 was cell-unbalanced, deleted before any game / registration and redrawn with new salts 11330-11343):
    DEV   hh_d_hh4 (64) + hh_d_mx12 (216) + hh_d_mut11 (64) + hh_d_adv11 (96) = 440
    GATE  hh_g_hh5 (64) + hh_g_mx11 (216) + hh_g_rf11 (144) + hh_g_sa3 (192) = 616; identity hh_g_fast (b2b cells
          0 / 2, 48) + nx_id (60, other scenarios); battery
    FINAL hh_f_hh6 (64) + hh_f_mx9 (216, never used) + hh_f_mut12 (64) + hh_f_adv12 (96) + hh_f_rf12 (144) = 584
  Rules (finals_scratch/hhvscore.py, paired vs blo_15):
    DEV   pooled dpts / g >= +0.05 AND flips + >= flips - + 3 AND hh4 part >= 0 AND generic part >= -0.02 AND deckL <=
          base + 1.
    GATE  pooled dpts / g > 0 AND flips - <= flips + + 1 AND hh5 part >= 0 AND deckL <= base + 1 AND X <= base + 1 AND
          fast cells identical AND nx_id 60 / 60 identical AND battery >= 117.
    FINAL pooled dpts / g >= 0 AND flips - <= flips + + 1 AND hh6 part >= 0 AND deckL <= base + 1.
  ALL PASS -> lead = new recommendation (blo_15 + slow-cell b2b opener node). Daemon lab/r2_tools/chain366.ps1 -Lead X.
- 16:42 HH PROBE ROUND 2 READ (design data, 344 cells; a0_g05c1 328 of 344): pooled dpts / g a0_g05 +0.175 (flips +48 /
  -26) | a0_g05c1 +0.137 (+27 / -10; hh3 +0.438, c3 identical) | a0_g07 +0.081 (deckL 0 -> 2) | a0_g03 -0.047 (c3
  -0.267, deckL 0 -> 2). Pick rule (best pooled) -> LEAD = hhc_a0_g05 (blo_15 + slow-cell b2b node: elapsed < 9 s ->
  pure pursuit aim 0, g_burst 0.5, g_full 20, after the 2 s extend). chain366 -Lead hhc_a0_g05 launched.
- 17:26 HH DEV READ (hhvscore.py dev, 440 / 440): FAIL. pooled -0.032 / g (360-12-68 -> 358-4-78, flips +48 / -50),
  deckL 2 -> 4. hh4 +0.125 (+22 / -18), mx12 +0.093, mut11 -0.562 (58-0-6 -> 46-0-18, +4 / -16), adv11 -0.062.
  The probe gain (hh3 + mx13 + fin9_b2b) did not replicate: family-specific. HH CLOSED; GATE / FINAL cells never
  played (stay untouched). Physics note: hhc_a0_g05 flies the same split-S at half pull (+10-15 kt), not a height hold.
  By-product: hh3-hh6 hold-high mirror mutants are the first lab b2b opponents as hard as the real field in slow cells
  (blo_15 vs hh4 26-4-34, vs hh3 c1 18-14).
- 17:29 HH DEV by cell (post hoc, info): c1 +0.073 (flips +28 / -20, dHP -3.1), c3 -0.136 (mut11 c3 -0.938). A cell-1-only
  variant would be worth <= ~+0.07 pts / pairing with dHP negative -> not pursued. HH line fully closed.

## 11-27 20:58 UPA - b2b head-on approach when the foe is ABOVE (registered before any bench / lab game)
- Evidence (real b2b pass 1, 11-18..11-26 unique files, scratchpad s1127/elsign.py, signed errors): with the foe 1.0-2.4
  kft above at window entry, plain-pure ho_pure leaves OUR nose 5-10 deg BELOW the foe from 6 kft, wings near level;
  ho_skip never latches (needs ATA <= 3.5 at 4,800-4,520 ft); the doctrine 7 G initial pull (4,500-4,000 ft) leaves
  +3-5 deg and the gun window error then GROWS to +6-9 deg (WT c1 73/60, gh_str c1 75/61, secret_juju c1 72/61 and c3
  78/69, The_Chase c3 61/68: our el 3.6-6.5 vs foe 0.5-2.6, az equal). Foe level / below (c2): our el 1.7-2.4 = fine.
  Lab check (5 blo_15 losses vs hh4 from hh_dev, design data, disclosed): same +5 deg approach sag from 6 kft; the pull
  then nulls it and c3 rolls through the window (R4 cycle 52 mechanism). Reading: proportional pure-pursuit sag
  (gravity + rising LOS) when pitched up at a higher foe. R4 c52_hos (stable approach in ALL head-ons) failed because
  stable cannot null a LARGE (azimuth) error; here az is 1-2 deg and the error is elevation only.
- Candidates (lab/r2_tools/mk_upa.py -> my_agents/_sweep/finals/upa/; asserted: top children 0-3 only, one node per
  b2b cell right AFTER ho_skip_latch, before gun_track): is_head_on 150 + closing 600 + foe_above H + range R..6,500 ft
  -> pure, g_burst 1.0, law L, aim_above A. Fixed table: upa_st45 (H 1,000, R 4,520, stable, 0), upa_st39 (1,000,
  3,950, stable, 0), upa_a5 (1,000, 4,520, pure g_full 20, +500), upa_a8 (+800), upa_st45h5 (H 500, else = st45).
- BENCH (design screen, picks the LEAD only): pbbatch 300 s on every real b2b file 11-18..11-27 (scratchpad
  s1126/bb_recent.txt + gsb_files.txt + 11-27 The_Chase x 4, deduped by path) x blo_15 + 5 candidates. Valid file =
  base div None (reproduces the real game). Fired = cand div <= pass-1 entry time. Per candidate over valid fired
  files: QUALIFY iff fired >= 8 AND mean P1 window |el| <= base - 1.5 deg AND mean P1 net (dealt - lost) >= base + 3 HP
  AND mean P1 HP lost <= base + 2 AND real-W files turned non-W (open loop) <= 1. LEAD = qualifier with the largest
  P1 net gain (tie -> |el|). No qualifier -> UPA closed at the bench.
- Lab cells (new fast-cell sets, mk_newcells SCEN@02, salts 11350-11355, lab/results/finals_scratch/upa_cells.sh;
  slow sets = the HH sets):
    DEV   hh_dev 440 (slow, HH DEV cells: base rows exist; 5 of its hh4 games were traced for the design, disclosed)
          + upa_d_mx12f (mx12, 1 seed, 108) + upa_d_adv11f (adv11, 2 seeds, 96)
    GATE  hh_g_* 616 (slow, never played) + hh_g_fast 48 + upa_g_mx11f (108) + upa_g_sa3f (96); nx_id 60 identity
          (other scenarios); battery
    FINAL hh_f_* 584 (slow, never played) + upa_f_mx9f (108) + upa_f_rf12f (72)
- Rules (paired vs blo_15, finals_scratch/upascore.py):
    DEV   pooled dpts / g >= +0.03 AND flips + >= flips - + 3 AND hh4 part >= 0 AND generic slow part >= -0.02 AND fast
          part >= -0.02 AND deckL <= base + 1.
    GATE  pooled dpts / g > 0 AND flips - <= flips + + 1 AND hh5 part >= 0 AND fast part >= -0.02 AND deckL <= base + 1
          AND X <= base + 1 AND nx_id 60 / 60 identical AND battery >= 117.
    FINAL pooled dpts / g >= 0 AND flips - <= flips + + 1 AND hh6 part >= 0 AND deckL <= base + 1.
  ALL PASS -> LEAD = new recommendation. Any fail -> blo_15 stays.
- 21:13 UPA BENCH READ (upabench.py, lab/results/upa_bench_score.txt; 56 files, 30 valid = base div None): NO
  QUALIFIER -> UPA closed at the bench as registered.
    upa_a8   fired 23  |el| 3.64 -> 1.89  lost 64.5 -> 61.7  dealt 63.6 -> 71.0  net -0.9 -> +9.3  real W -> non-W 3 (> 1)
    upa_st45 fired 24  |el| 3.54 -> 2.93  lost 64.2 -> 48.2  dealt 63.6 -> 56.2  net -0.7 -> +8.0  W -> non-W 5
    upa_st45h5 = st45 on every file | upa_st39 net -5.9, W -> non-W 5 | upa_a5 fired 5 only (net -3.3 -> -1.0)
  Design flaw disclosed: "deduped by path" keeps identical repeat games (11-25 GH_StR seeds x 6-8 files, 11-26 = 11-27
  The_Chase c3); deduped by game, a8 W -> non-W is 2 (whoami c0, The_Chase c3), still > 1. Open-loop note: the W leg
  is scored after divergence against a recorded foe that cannot react.
- 21:14 UPA2 (NEW LINE, disclosed override of the bench close; registered before any UPA2 game): upa_a8 goes to the
  lab DEV / GATE / FINAL exactly as registered at 20:58 (cells, rules, scorer upascore.py, daemon chain367.ps1 -Lead
  upa_a8). Why: the bench's P1 legs passed by wide margins (|el| -1.75 deg, net +10.2 HP, lost -2.8) on the measured
  root cause; the only failing leg is the open-loop W leg. Bias: the lead was picked from 5 variants on real files;
  the lab cells are independent of that pick (GATE / FINAL never played). No other variant goes to the lab.
- 21:2x 11-27 SCRIMS READ (16 files, acmi_scrim_agent_3/20261127_*; python -I, own study): b2b vs The_Chase 3-1 (the
  c1 / c2 / c3 games repeat the 11-26 files; c2 L = even P1 68/68, pass 2 lost), neutral vs WhoAmI 4-0, butterfly vs
  Wild_Turkey 2-2 (both L by 4-6 HP; P1 az error ours 5.3-9.2 vs theirs 0.5-3.0 = the known bf weakness), perch vs
  WT 3-1 (offense 2-0; defence s3138421709 L: one hit at 22.5 s, -44 HP on a crossing pass with our ATA 41-51 vs 10-15,
  then no-hit passes until the 20 deg tier at 60 s). Playback blo_15 (lab/results/pb1127.jsonl): div None on 11 / 16
  (all bf, 3 / 4 neutral, 3 / 4 b2b) = the scrim build flies blo_15's tree there; perch-offense attacker rows diverge at
  4.8-5.3 s (lab W anyway). No new mechanism; nothing changes the UPA2 plan.
- 22:02 UPA2 DEV READ (upascore.py dev, 644 / 644): FAIL. pooled -0.161 / g (498-14-132 -> 466-6-172, flips +18 / -60),
  hh4 -0.531 (26-4-34 -> 16-0-48), mx12 -0.250, mut11 -0.375, adv11 0, fast +0.039 (mx12f +0.111). deckL 2 -> 2.
  Why (6 lost flips traced, scratchpad s1127/flip/): upa_a8 does null the approach elevation sag (el ~0 by 4.7 kft), but
  then the doctrine initial pull no longer fires, and in base that pull is what also nulls the AZIMUTH error (lift
  vector tilted): a8 enters the window with az -5 to -8 deg vs base +2. UPA / UPA2 CLOSED; GATE / FINAL cells unplayed.
- 22:2x UPW - b2b gun-window gravity-sag bias (registered before any bench / lab game). Window drift (real + lab):
  our nose sags below the foe at ~2.2-3 deg/s inside gun_track = g cos(pitch) / V. UPW = blo_15 + one gun_track twin
  per b2b cell, right before gun_track: in_gun_envelope 3,000 / 30 + foe_above H + NOT merged R -> gun_track action with
  aim_above X (lab/r2_tools/mk_upw.py, top children 0-3 only asserted). Table: upw_x1 (X 100, H 500, R 1,200), upw_x2
  (200, 500, 1,200), upw_x3 (300, 500, 1,500), upw_x2a (200, no foe_above gate, 1,200). Approach / initial pull
  untouched (the UPA failure mode). Mechanism check (design data, same 6 hh4 games): mixed - el sag changes but
  inconsistently, the lab window error there is mostly azimuth drift.
- UPW BENCH: same files and rule as the UPA bench, with one fix registered now: repeat games (same opponent / seed / side
  and the same base pass-1 damage pair) count once. Base rows reused from upa_bench.jsonl. QUALIFY iff fired >= 8 AND
  |el| <= base - 1.5 AND net >= base + 3 AND lost <= base + 2 AND W -> non-W <= 1. LEAD -> DEV / GATE / FINAL exactly
  as the UPA rules (upascore.py, chain367 with the upw path); DEV cells are reused dev cells (disclosed), GATE / FINAL
  never played.
- 22:18 UPW BENCH READ (upw_bench_score.txt, 16 unique valid games): NO QUALIFIER -> UPW CLOSED. Rule bug fixed and
  disclosed: the UPA "fired = div <= entry" cannot count a change that acts AT window entry -> fired = div <= entry +
  2.5 s (--window). Result: the window aim-above bias makes pass-1 aim WORSE wherever it fires (upw_x2a fired 6: |el|
  1.96 -> 4.51, net 0 -> -9.3; upw_x3 fired 3: 0.99 -> 3.72, W -> non-W 2). The gun-window law is not gravity-limited;
  the real window drift comes from the foe's own maneuver. Pass-1 aim lines (UPA, UPA2, UPW) all closed tonight.

## 11-27 22:2x PMS - b2b cell-1 post-pass-1 nose-low turn-around (registered before any PMS probe game)
- Evidence: lab blo_15 losses vs hh4 after WINNING pass 1 (s1127/lab/: we 23-25 HP, foe 2-5): press_always pulls over
  the top after the merge (16.7 -> 18.8 kft, 277 -> 211 kcas) while the foe splits low (-3 to -5 kft, 320-340 kcas);
  pass 2 opens at our ATA 12.7-14.7 vs foe 4.7-10.6 with the 10 deg cone -> foe hits first, we lose. Real slow-cell L
  timelines (s1126/bbp2.txt): same zoom (369 -> 212 kcas, foe 4-8 kft below). R4 c0 turn_down: the post-merge
  nose-low turn wins when we leave the pass slower than the foe (slow cells do: 350-370 vs 375-395 kcas). Cell 1
  is high (15-20 kft) = deck margin for a 3-4 kft split; cell 3 (low) excluded.
- Candidates (lab/r2_tools/mk_pms.py -> my_agents/_sweep/finals/pms/, cell 1 subtree only, asserted; one node before
  overshoot_control): elapsed 12-40 s AND nose_far N AND gate AND NOT low_altitude 9,000 -> pure, g_burst 1, g_full
  20, aim A below the foe. pms_a30 (A 3,000, N 100, gate foe_below 300), pms_a30n60 (N 60), pms_a30op (gate = range
  opening), pms_a15op (A 1,500, opening). Design data disclosed: 5 traced hh4 games (foe_below fires late -> the
  opening gate was added before any probe game); pms_a15 / pms_a30c3 built, not played.
- PROBE (design, picks the LEAD): the 172 cell-1 cells of lab/_chk/hh_probe2.txt (HH probe set; base rows exist).
  QUALIFY iff dpts / g >= +0.05 AND flips + >= flips - + 3 AND deckL <= base + 1. LEAD = best dpts / g (tie -> fewer
  flips -). No qualifier -> PMS closed.
- DEV / GATE / FINAL = the UPA cell sets (DEV reused, GATE / FINAL never played), scored on CELL-1 cells only, all other
  cells must be IDENTICAL to blo_15 (points and time) (finals_scratch/pmsscore.py, daemon chain368.ps1):
    DEV   c1 dpts / g >= +0.05 AND flips + >= flips - + 3 AND hh4 c1 part >= 0 AND generic c1 part >= -0.02 AND deckL
          <= base + 1 AND non-c1 identical.
    GATE  c1 dpts / g > 0 AND flips - <= flips + + 1 AND hh5 c1 part >= 0 AND deckL <= base + 1 AND X <= base + 1 AND
          non-c1 identical AND nx_id 60 / 60 identical AND battery >= 117.
    FINAL c1 dpts / g >= 0 AND flips - <= flips + + 1 AND hh6 c1 part >= 0 AND deckL <= base + 1 AND non-c1 identical.
  ALL PASS -> LEAD = new recommendation.
- 23:00 PMS PROBE READ (pmsscore.py probe, lab/results/pms_probe_score.txt; 172 cell-1 cells of hh_probe2, base
  138-6-28): NO QUALIFIER -> PMS CLOSED (DEV / GATE / FINAL not run). pms_a30 -0.302 / g (+12 / -26, dHP -2.5),
  pms_a30n60 -0.302 (+8 / -28), pms_a30op -0.407 (+16 / -36), pms_a15op -0.442 (+12 / -34); deckL 0 -> 0 all; draws
  6 -> 8-20 (mutual kills). The nose-low turn-around after the pass-1 merge costs more than the 3 traced zoom losses it
  fixes. blo_15 stays. UPA GATE / FINAL cells (hh_g_*, hh_f_*, upa_g_*, upa_f_*) remain unplayed.
- 11-27 EVENING SUMMARY (b2b): 4 more lines closed on their registered rules - UPA (approach aim when the foe is
  above; real bench P1 gain but W leg), UPA2 (upa_a8 lab DEV -0.161 / g: removes the initial pull that nulls azimuth),
  UPW (gun-window aim-above makes real P1 aim worse), PMS (post-merge split -0.30..-0.44 / g). Pass-1 / pass-2 levers
  that help on recorded real paths do not survive closed-loop lab fights; the lab b2b tree sits at a local optimum
  against every proxy family we have.
- 23:4x 11-27 SCRIMS 2 (12 files, 23:37-23:42; own study): neutral vs LOVEATTACK 0-4 = EXACT repeats of the 11-26
  20:12 / 20:30 LA games (same end times 89.9 / 91.3 / 97.7 / 105.5 s and HP) -> LA's 11-26 climbing opener beats our
  build deterministically; unique real LA record since 11-26 0-4 (0-12 files). Perch vs WhoAmI 3-1 (L s3138421709 us
  first, 190 s, no hit dealt), perch vs Wild_Turkey 3-1 = repeat of the 21:02 set.
- 23:5x SPDR-INFO (disclosed; NOT a passing rule): SPDR is CLOSED (GATE X leg 60 > 59; points identical over 440).
  For the user's adoption call on spd_v260 (the only lever that targets the LA loss), its never-played FINAL cells are
  played now as information: chain369.ps1 = the SPDR FINAL part unchanged (fin10 generated now via pln_final_prep.sh,
  pln_f_f10 + pln_f_a26, spdrscore.py final: pooled dpts / g >= -0.02, flips - <= flips + + 1, deckL <= base + 1).
  Plus playback blo_15 / spd_v260 on the 28 new 11-27 files (lab/results/pb1127b.jsonl). Whatever the outcome,
  adoption stays the user's decision; the report states the GATE fail.
- 00:40 (11-28) SPDR-INFO READ (information only; SPDR stays CLOSED on its GATE X leg). spdrscore.py final
  (lab/results/spdr_final.txt): FINAL CONFIRMS spd_v260 on the never-played cells. f10 208: 206-2-0 -> 208-0-0
  (+0.019 / g, flips +2 / -0, 2 draws -> W); a26 64: 52-0-12 -> 52-0-12 identical; pooled 272 +0.015 / g, flips +2 / -0,
  dHP -0.1 / g, deckL 0 -> 0, X 0 -> 0. Playback on the 28 11-27 files (lab/results/pb1127b.jsonl, 56 rows): 20 / 20
  non-neutral rows identical blo_15 vs spd_v260 (node is neutral-only); neutral LOVEATTACK 0-4 -> 4-0 (div 36-48 s,
  open loop after; same 4 games as 11-26, no new evidence), WhoAmI keeps 4 / 4 W (s1917832445 100-0 -> 77-0,
  s3983940447 timeout 100-22 -> 100-94 = thinner). Lab tally spd_v260 vs blo_15 over GATE + FINAL 712 cells: points
  +4 (FINAL 2 D -> W), GATE 2 L -> X (0 pts both ways); no W lost in either. Adoption
  = user's call as a disclosed override of the GATE X leg; recommendation unchanged until the user says so.

## 11-28 01:05 PX - perch-ATTACK low-fight trap: PAT4 guards on blo_15, re-tested on fresh pools (registered before any PX game)
- New real evidence since PAT4 was dropped (11-26 08:58, FINAL3-N part -0.029 = one fin7 crash cell): real perch attack
  11-22..11-27 unique 17-0-4, all 4 L are the PAT trap: GH_StR 11-24 227 s, WhoAmI 11-26 120 s / 209 s, WhoAmI 11-27
  190 s (ALTRECOVER share 0.42 / 0.50 / 0.59 / 0.67). Traced WhoAmI 11-27 s3138421709 (scratchpad s1128/ptrace.py): foe
  split-S from 13 kft to 2-3 kft; our gun_track follows at 1-2 kft range but ATA 13-19 > 10 deg cone (no hit); the
  default-tree deck_guard (2,500 ft / 2.5 s, single aim +4,000) fires at 30 s and then every 15-20 s, climbing us to
  4-5.3 kft at 193-243 kt while the foe holds 2.5-3 kft at ~280 kt; killed at 170-190 s after the 20 deg tier.
  blo_15 children 7-9 (perch attack only) still carry this pre-DK guard; PAT4 (pat4_la10) is the validated fix
  (DK 1,500 ft / 5 s triggers, _lo branch aim 500 when the foe is within 90 deg, mild-sink lookahead 10 s).
- Prior PAT4 record vs cmb1 (children 7+ = blo_15's, so it transfers exactly): DEV +0.158 / g (190), GATE +0.068 (220),
  FINAL +0.015 (208), FINAL3-N -0.014 (208, 1 crash cell) -> pooled about +0.05 / g over 826 games.
- Candidate (one, no tuning): px_p4 = mk_merge base cmb1_a5rl7 + blo_15 (children 4-5) + pat4_la10 (children 7-9)
  = blo_15 with children 7-9 from pat4_la10. Structural assert: children 0-6 equal to blo_15, so every butterfly /
  b2b / neutral / perch-defence game is identical to blo_15 (checked again on the 45 non-perch-attack cells of
  nx_id; its 15 blue perch-attack cells change by design and are reported as info).
- Cells (fresh seeds, newseeds rule, us = blue = perch attack; mk_newcells draws both sides, red rows dropped before
  play): LOW = a16 + a18..a26 (10 generic low-fight families, 80 opponents, never played in perch attack) x 2 seeds
  (salt 11360) = 160; BROAD = fin9 + fin10 (208, never played in perch attack) + sa3 48 + mx12 54 x 1 seed (salt 11361)
  = 310. Total 470 cells x {blo_15, px_p4} (counts corrected at the draw: 80 opponents, not 81).
- Rule (fixed now; scorer lab/results/finals_scratch/pxscore.py, paired vs blo_15): PASS iff (1) pooled dpts / g >= 0,
  (2) LOW dpts / g > 0, (3) flips - <= flips +, (4) deckL cand <= base + 2 pooled, (5) nx_id 45 / 45 non-perch-attack
  cells identical and battery >= 117 (corrected before any game: nx_id holds 15 perch-attack cells). PASS -> px_p4 replaces blo_15 as the recommendation (spd_v260's neutral node, if the user adopts it,
  merges onto px_p4 by disjoint children). FAIL -> PX closed, blo_15 stays. Daemon chain370, 8 workers.

## 11-28 01:15 BS4 - butterfly post-merge split-down (s4) re-screened on blo_15 with the full real bf record (registered before any BS4 game)
- Real evidence (scratchpad s1128/p12.py, unique real bf 11-22..11-27, 55 games with pass 2 < 45 s): pass 1 is a
  ~60 / 60 HP trade; pass 2 decides (our P2 ATA W 4.4 vs L 10.2). After the pass-1 merge our press_always pure pull
  goes vertical toward a foe 300 ft above (pitch max W 29 / L 35, up to 84 deg) while real foes split-S (pitch -65 to
  -88, -4.8 kft). Post-merge climb > 1,400 ft: 10 W / 13 L; <= 1,100 ft: 19 W / 9 L (7 of those 9 = WhoAmI, lost on
  aim at both passes). Traced WT 11-26 s777037865: we zoom to 18.6 kft / 203 kt, foe dives to 11.3 kft / 400 kt,
  foe nose on at 28-29 s (ATA 10-14) while ours is 42-50 -> killed 33 s.
- Lever = P4b / P4c s4 split_down (mk_p1.py s4, bfly_mode only: 10-20 s, nose > 100 off, foe >= 300 ft below,
  HCA >= 150 -> pure aim 3,000 ft below the foe). Prior lab: cmb1 + s4 vs cmb1 (S4X C - A, n 748) +0.040 / g
  [-0.005, +0.088], flips +24 / -15, deckL 3 -> 1 = small, not established; it was never benched on the full real
  record. blo_15's bf child = cmb1's + the DK deck guards (no p9, so the s4 x p9 interference does not apply).
- Candidate (one): bs4 = blo_15 + s4 in child 4 (built with mk_p1.edit on blo_15; only child 4 differs, asserted).
- SCREEN (real-path bench, lab/r2_tools/pbbatch.py 300 s, blo_15 + bs4, every real bf file 11-22..11-27 in the scrim
  folders where blo_15 reproduces the real game (div None for blo_15); deduped by foe / seed / side / real result /
  real end time). Open loop after divergence = optimistic for any change, so the bar is high: QUALIFY iff fired
  (bs4 diverges from blo_15 before 30 s) >= 10 AND real L -> bench W >= 4 AND real W -> bench non-W <= 1.
- If it qualifies: LAB CONFIRM on fresh bf cells (fresh seeds, newseeds rule salt 11362, both sides): sa3 48 + a22 8 +
  a23 8 + a24 8 (BLO families, new seeds) + fin10 104 + mx12 54 = 230 x 1 seed x 2 sides = 460. PASS iff pooled
  dpts / g >= 0 AND sa3 part >= 0 AND flips - <= flips + + 2 AND deckL <= base + 2 AND battery >= 117 (non-bf identity
  is structural). PASS -> bs4's child 4 joins the build (disjoint from PX children 7-9 / SPD child 5). Else closed.
- 01:40 BS4 BENCH READ (lab/results/bs4_bench_score.txt; 70 unique real bf files, 37 valid = blo_15 reproduces the
  real game, 31 older-build files diverge, 2 engine errors): fired 29 / 37, real L -> bench W 3 (WhoAmI x 2, WT x 1),
  real W -> bench non-W 4 (CITYHUNTER x 3 of 4, WT x 1). Rule (L -> W >= 4 AND W -> non-W <= 1) fails -> NO QUALIFIER,
  BS4 CLOSED (lab confirm cells never drawn). Even open loop (optimistic) the split-down trades as many wins as it
  gains: the post-merge climb is a symptom, following the split-S down is not the fix.

## 11-28 02:3x PX2 - PX + an early pull-out when chasing a foe BELOW (registered before any PX2 game; PX verdict pending id / battery)
- PX read (before its id / battery legs; rule leg 4 already decided): LOW 160 +0.206 / g (119-0-41 -> 130-0-28-2X,
  flips +23 / -12, dHP +6.8) but deckL 10 -> 14; BROAD 310 +0.000 (+2 / -2, deckL 0 -> 1); pooled +0.070 / g, flips
  +25 / -14, deckL 10 -> 15 > base + 2 -> PX FAILS leg (4) whatever id / battery show. 9 of the 14 px crashes = one
  geometry (seed 3663014379, 92.4-93.6 s, a18-a26 levelers). Traced (design data, scratchpad s1128): (i) a21_lvl_1650
  s3663014379: at 86-88 s press_always pulls nose-down from 2.8 kft at a foe 560-760 ft below and behind (ATA 112-127);
  the DK trigger (1,500 ft / 5 s) fires only at 88 s at pitch -42, the steep branch (pure foe +4,000, g 0.8) cannot
  stop it: crash 92.5 s. The old blo_15 trigger (2,500 ft / 2.5 s) would have fired ~1 s earlier at pitch ~-25.
  (ii) a20_lvl_2400 s1890941027: press over the top from 3.7 kft at a foe 1.2-1.5 kft below, pitch -49 -> -58 at
  3.0-3.4 kft; recover_deck_stab (stable, g 0.8) only reaches -44 deg: crash 185.4 s.
  Common factor: the foe is BELOW us and we dive at it; in the real trap (WhoAmI) most guard firings had the foe level
  or above (that is where the DK trigger + _lo branch pays).
- Candidates (built on px_p4; ONE new commit node inserted before child 7 = first perch-attack guard; children 0-6
  unchanged and asserted; lab/results/finals_scratch/mk_px2.py):
    px2_b5    commit 3 s: low_altitude(2,500 ft, 2.5 s) AND foe_below(500) -> pure aim +4,000 g_burst 1.0 g_full 20
              ("recover_below")
    px2_b5l4  same, lookahead 4.0 s (earlier in steep dives)
    px2_b10l4 foe_below(1,000), low_altitude(2,500 ft, 4.0 s), same action
- DESIGN PROBE (design data; the PX LOW cells, px_p4 / blo_15 rows exist): 160 x 3. Lead = best LOW dpts among those
  with deckL <= blo_15's (10) AND dpts >= +0.15 AND flips - <= flips + / 2; none -> PX2 closed.
- CONFIRM (fresh, both never played anywhere): LOW2 = a27 (mk_lopool, params fixed 11-26) + NEW a28 + a29 (added to
  mk_lopool now, heights 1,400-3,100 ft, nearer the real 2.5-3 kft defenders) = 24 opponents x 3 seeds (salt 11363);
  BROAD2 = NEW pool fin11 (FINAL2's 8 generators reseeded 26112801-08, generated now) 104 + rf12_v 36 + adv11_v 24 +
  mut11_v 16 = 180 x 1 seed (salt 11364); us = blue (perch attack). PASS iff pooled dpts / g >= 0, LOW2 dpts / g > 0,
  flips - <= flips +, deckL lead <= base + 2 pooled, nx_id 45 / 45 non-perch-attack identical, battery >= 117.
  PASS -> lead replaces blo_15 as the recommendation; FAIL -> PX2 closed. Daemon chain371.
- 02:25 PX VERDICT (lab/results/px_score.txt): FAIL on leg (4) only: pooled 470 426-0-44 -> 437-0-31-2X, +0.070 / g,
  flips +25 / -14, dHP +2.5, deckL 10 -> 15 (> base + 2); nx_id non-perch-attack 45 / 45 identical, its 15
  perch-attack cells 15-0 -> 15-0; battery 120. PX CLOSED; blo_15 stays. PX2 (above) carries the crash fix.

## 11-28 02:40 OSB - own-tree parameter search of the back_to_back subtrees (user "Keep pushing b2b" / "use all available resources"; DISCOVERY + held-out VAL + gate; registered before any OSB game)
- Why: b2b is the largest real points sink (real unique b2b 18-10; scrim seeds are fixed, c2 seed 1852206098 is lost
  to 3 of 5 unique opponents) while lab b2b pools sit at ~96 % W. Single-hypothesis b2b lines (UPA, UPW, PMS, GSB, HH,
  SL, P1A) all closed; OS1 searched only the butterfly and perch-defence subtrees, never b2b. Real node_dmg: almost all
  b2b damage both ways is dealt / taken in gun_track (dealt 2,348 / taken 2,137 HP over 28 unique real games).
- Tool lab/r2_tools/osb.py (OS1 helpers). Base blo_15 (read only). 12 one-at-a-time variants of top children 0-3
  (applied to every b2b cell that has the node; children 4-23 asserted identical; my_agents/_sweep/finals/osb/MANIFEST.txt):
  v01 gun_track track ATA 30 -> 20 | v02 gun_track envelope ATA 30 -> 40 | v03 gun_track g_full_ata 20 -> 30 |
  v04 ho_pure window 6,500 -> 8,000 ft | v05 approach lead 0.5 -> 1.0 s | v06 head-on exit 3,000 -> 2,500 ft (3 nodes) |
  v07 press_always g_full_ata 20 -> 35 | v08 press_always aim 0 -> -1,000 ft | v09 one_circle_slow min 230 -> 260 kcas |
  v10 b2b_delay (c1-c3) 2 -> 3 s | v11 b2b_turn_down (c0) aim -2,500 -> -1,500 ft | v12 def_break_lag aim -500 -> -2,000.
  (v02 first drafted as track range 3,000 -> 4,000: refused by the DSL range [1,000, 3,000] at build, replaced before
  any game.)
- Cells (osb.py cells, newseeds rule salt 11365, drawn now): each opponent x 4 fresh seeds, one per energy cell
  (seed % 4), side alternating; G = generic, H = hh hold-high mirror families (the only lab b2b proxies as hard as the
  real field).
    r1   G mx12 + mut11_v + adv11_v x 16 opps, H hh3 + hh4 x 16 = 128 cells (13 trees)
    r2   G same pools, 16 opps disjoint from r1, H hh3 + hh4 x 16 (new seeds) = 128
    r3   G mx13 + scan1_b2b + fin9_b2b x 24, H hh3 + hh4 x 16 = 160
    val  G mx9 + mut12_v + adv12_v x 32, H hh5 + hh6 x 16 (held out: never in r1-r3) = 192
    gate G mx11 + sa3 + fin11_b2b + rf11_v x 56 = 224 (blo_15 vs winner only)
- Rules (= OS1): F = (dG + dH) / 2 paired vs blo_15 (cumulative over rounds). r1 keep top 4 with F > 0; r2 keep top 2
  with F > 0 and dG > -0.05; r3 VAL-qualify F >= +0.05, dG >= -0.02, dHP >= 0, deckL <= base + 1, flips- <= flips+.
  VAL PASS: F > 0, dG >= -0.02, dHP >= 0, deckL <= base, flips- <= flips+ + 2, miss <= 1 %; winner = best F.
  GATE PASS iff (a) broad 224: no missing cell, dpts / g >= 0, dHP >= 0, deckL <= base + 1, flips- <= flips+ + 1;
  (b) identity: nx_id's 45 non-b2b cells identical to blo_15 (tag, points, HP, condition, time); (c) battery >= 117.
  PASS -> candidate b2b subtree for the recommendation (composable with any child 4-23 build: children 0-3 of
  blo_15 / px_p4 / pxs_260 / spd_v260 are identical); adoption = the user's call. No winner -> b2b subtree params at a
  lab optimum (reported).
- Daemon lab/r2_tools/chain372.ps1: waits for PX2 (chain371) "daemon done", then osb.py run, then osb.py gate.

## 11-28 03:20 PX2 VERDICT: PROBE LEAD none -> PX2 CLOSED (rule 02:3x; lab/results/px2_probe_score.txt)
- px_low 160 (blo_15 119-0-41): px_p4 (ref) +0.206 / g deckL 10 -> 14 | px2_b5 111-0-48-1X -0.150 (flips +20 / -28,
  dHP -8.2, deckL 4) | px2_b5l4 98-0-60-2X -0.394 (+12 / -33, deckL 2) | px2_b10l4 113-0-47 -0.113 (+18 / -24, deckL 1).
- Reading: the early pull-out removes the crashes but also px_p4's whole fight gain and more. Pressing a foe below us
  is what wins the low fight; any guard that stops that press hands the fight back. The perch-attack low trap is a
  crash-vs-press trade-off inside this DSL; px_p4 (+0.206 LOW, +0.070 pooled, deckL +5) stays a disclosed option only
  (it failed its registered deck leg). Perch-attack low-trap lines closed. OSB (chain372) started 03:20.

## 11-28 03:25 OSP - own-tree parameter search of the perch-ATTACK tree (DISCOVERY + held-out VAL + gate; registered before any OSP game)
- Why: real perch attack since 11-22 is 17-4, all 4 L the low-fight trap; the lab low pools reproduce it (blo_15
  119-0-41 on px_low). PAT / PX / PX2 tried guard REDESIGNS (DK guard, pull-out node); none searched the existing
  default-tree parameters. PX2 showed the trade-off: stopping the press costs fights, pressing low costs crashes.
- Tool lab/r2_tools/osp.py (OS1 helpers). Base blo_15 (read only). 8 one-at-a-time variants of top children 7-23
  (children 0-6 asserted identical, so every other scenario plays blo_15 exactly; my_agents/_sweep/finals/osp/MANIFEST.txt):
  p01 rd_chase aim +1,000 -> 0 | p02 rd_chase aim +1,000 -> +500 | p03 deck guards 7, 8 aim +4,000 -> +2,000 |
  p04 deck guards 7-9 g_burst 0.8 -> 1.0 | p05 level_descend aim -2,000 -> -1,000 | p06 one_circle_slow aim +700 -> 0 |
  p07 press_always aim 0 -> +500 | p08 deck guards 7, 8 floor 2,500 -> 2,000 ft. (agent names ospp01..ospp08)
- Cells: r1 = 120 of the 160 px_low cells (Random(11366) shuffle; blo_15 rows exist in px_low.jsonl = design data,
  disclosed), r2 = the other 40. VAL = px2_low2 (72: a27-a29 x 3 seeds) + px2_broad2 (180: fin11 104 + rf12_v 36 +
  adv11_v 24 + mut11_v 16), drawn 11-28 for the PX2 confirm, NEVER played (PX2 closed at probe) = untouched.
  All cells blue (us = perch attacker).
- Rules: r1 keep top 3 with dpts > 0 AND deckL <= base + 1. r2 (r1 + r2 = all 160): VAL-qualify dpts >= +0.05, dHP >= 0,
  deckL <= base + 1, flips- <= flips+; top 2. VAL PASS: no missing cell, pooled dpts >= 0, LOW2 dpts > 0, dHP >= 0,
  deckL <= base + 1, flips- <= flips+; winner = best F (= mean of LOW2 and BROAD2 dpts).
  GATE PASS iff nx_id's 45 non-perch-attack cells identical to blo_15 AND battery >= 117.
  PASS -> candidate perch-attack tree (composable with OSB / spd_v260: disjoint children); adoption = the user's call.
- Daemon lab/r2_tools/chain373.ps1: waits for OSB (chain372) "daemon done", then osp.py run, then osp.py gate.

## 11-28 03:38 OSN - own-tree parameter search of the neutral subtree (DISCOVERY + held-out VAL + gate; registered before any OSN game)
- Why: neutral_mode (top child 5) was changed only by single-hypothesis lines (LO / DK / NX / NX2 / PLN / DGF / SPD / XB)
  and never searched. Real neutral since 11-25 29-0-5-2X; lab neutral pools hold many no-contact X (SPDR GATE 58 / 440).
- Tool lab/r2_tools/osn.py (OSB method on child 5; children != 5 asserted identical). 10 one-at-a-time variants
  (my_agents/_sweep/finals/osn/MANIFEST.txt; agent names osnn01..osnn10):
  n01 gun_track track ATA 30 -> 20 | n02 gun_track envelope ATA 30 -> 40 | n03 approach lead 0.5 -> 1.0 s |
  n04 one_circle_slow aim +700 -> 0 | n05 one_circle_slow aim +700 -> +1,500 | n06 one_circle_slow min 230 -> 260 kcas |
  n07 one_circle_slow range 6,000 -> 9,000 | n08 press_always g_full_ata 20 -> 35 | n09 press_always aim 0 -> +500 |
  n10 overshoot_control lag 1,500 -> 2,500 ft.
- Cells (osn.py cells, newseeds salt 11367, drawn now; neutral is side-symmetric, so 2 seeds / opponent, side
  alternating): r1 G p2val x 24 + H a16-a22 low fighters x 24 = 96; r2 = 24 + 24 other opponents (disjoint) = 96;
  VAL G fin11 x 40 + H a27-a29 x 24 = 128 (never played in neutral).
- Rules: r1 keep top 3 with F > 0 and deckL <= base + 1; r2 (cumulative) VAL-qualify F >= +0.05, dG >= -0.02,
  dHP >= 0, deckL <= base + 1, flips- <= flips+, top 2. VAL PASS: no missing cell, F > 0, dG >= -0.02, dHP >= 0,
  deckL <= base, flips- <= flips+ + 1; winner = best F. GATE PASS iff nx_id 60 / 60 identical (no neutral cells
  there) AND battery >= 117. PASS -> candidate neutral subtree (composable: disjoint children); adoption = the user's.
- Daemon lab/r2_tools/chain374.ps1: waits for OSP (chain373) "daemon done", then osn.py run + gate.

## 11-28 04:43 OSB r1 READ (rule: keep top 4 with F > 0) + combo rule registered before any r2 row is read
- r1 (128, base blo_15 72 W): osbv11 (c0 b2b_turn_down aim -2,500 -> -1,500) F +0.156 (dG +0.047, dH +0.266, flips
  +14 / -2, deckL 2 -> 1); osbv02 (gun_track envelope ATA 30 -> 40) +0.109 (+0.141 / +0.078, +7 / -0, deckL 2 -> 1).
  Only 2 with F > 0 -> survivors v11, v02. Identical on all cells (never fire): v04, v09, v12 (v06 126 / 128). Negative:
  v01 -0.031, v05 -0.086, v10 -0.141, v03 -0.172, v07 -0.250, v08 -0.500 (deckL 2 -> 17).
- COMBO RULE (fixed now): v02 and v11 change disjoint nodes (gun_track in c0-c3 vs the c0 opener). If BOTH pass the OSB
  VAL rule, osbc = blo_15 + v02 + v11 is built and played on the VAL cells; the gate then runs on osbc instead of the
  single winner IFF osbc passes the VAL rule with F >= the best single winner's F; otherwise the gate runs on the single
  winner as registered. Disclosure: the combo choice uses VAL rows (selection on VAL), so the gate cells (untouched)
  decide.
- 05:04 OSB r2 READ (cumulative 256): osbv11 F +0.086 (dG -0.023, dH +0.195, flips +22 / -4, dHP +0.1, deckL 2 -> 1);
  osbv02 F +0.062 (dG +0.070, dH +0.055, flips +9 / -0, dHP +0.9, deckL 2 -> 1) -> both kept, r3 running. Real-path
  bench (INFO, no rule; 28 unique real b2b files, blo_15 reproduces 15): v02 fires in 2 (real W -> W both); v11 diverges
  at 2.8 s in all 6 valid c0 games (open loop from the opener = uninformative), 3 real W -> L there (2 = one GH_StR seed
  repeated, + WhoAmI) - a caution flag, not a rule.
- 05:30 OSB r3 READ (cumulative 416): osbv02 F +0.053 (dG +0.054, dH +0.052, flips +12 / -0, dHP +0.6, deckL 2 -> 1)
  VAL-QUALIFIES; osbv11 F +0.083 (dH +0.188, flips +33 / -6) FAILS on dG -0.022 < -0.02 (by 0.002; out as registered).
  VAL (192 held-out cells) running with v02 only -> the combo rule cannot trigger (needs both in VAL).
- 05:49 OSB VAL PASS (192 held-out): osbv02 F +0.012 (dG +0.023, dH +0.000, dpts +0.016 [-0.016, +0.062], flips
  +2 / -0, dHP +0.0, deckL 0 -> 0) -> winner osbv02 (gun_track envelope ATA 30 -> 40 in b2b c0-c3). Over r1-r3 + VAL
  (608 cells): flips +14 / -0. Small, never loses a win. Gate running (chain372).

## 11-28 06:15 OSB GATE PASS: osbv02 (rules 02:40; lab/results/osb.log)
- (a) broad 224 (mx11 + sa3 + fin11_b2b + rf11_v, untouched): 191 -> 192 W, dpts +0.013 / g [+0.000, +0.040], flips
  +1 / -0, dHP +0.4, deckL 1 -> 1, no missing cell; (b) nx_id 45 / 45 non-b2b cells identical; (c) battery 120.
- osbv02 = blo_15 with ONE parameter in the four b2b cell subtrees: gun_track's in_gun_envelope ATA 30 -> 40 deg (the
  gun-tracking law takes over 10 deg earlier inside 3,000 ft). sha256 9b2fe86f, validator pass, read-only copy
  my_agents/_checkpoints/osbv02.yaml. Totals r1 + r2 + r3 + VAL + GATE = 832 b2b cells: flips +15 / -0, deck losses
  never above base. Gain is small (~+0.02 pts / b2b game) but no lab cell lost.
- Status: candidate to replace blo_15 (identical in every other scenario); adoption = the user's call. Combinable with
  spd_v260 (child 5) and any OSP / OSN winner (disjoint children) via mk_merge.py. OSP (chain373) started 06:16.

## 11-28 06:21 OSB2 - second b2b search step on the OSB winner osbv02 (user "Keep pushing b2b"; DISCOVERY + VAL + gate; registered before any OSB2 game)
- Same method / rules as OSB (02:40), base osbv02 (read-only my_agents/_checkpoints/osbv02.yaml), tool
  lab/r2_tools/osb2.py (derived from osb.py: base / names / files / variants / pools / salt only; OSB combo hook removed).
- 10 one-at-a-time variants of top children 0-3 (my_agents/_sweep/finals/osb2/MANIFEST.txt, names osb2w01..w10):
  w01 gun_track envelope ATA 40 -> 50 | w02 envelope range 3,000 -> 3,500 ft | w03 c0 b2b_turn_down aim -2,500 ->
  -2,000 (half of the closed v11 step) | w04 b2b_delay (c1-c3) 2 -> 1.5 s | w05 one_circle_slow g_burst 1.0 -> 0.8 |
  w06 headon_stable_low foe below 800 -> 400 ft | w07 reverse_in commit 8 -> 4 s | w08 rd_chase aim +1,000 -> 0 |
  w09 gun_track g_burst 1.0 -> 0.85 | w10 approach lead 0.5 -> 0.3 s. (w07 first drafted as a ho_skip latch edit: the
  OS1 node index cannot address a commit nested in a sequence; replaced before any game.)
- Cells (osb2.py cells, newseeds salt 11368, drawn now; 4 seeds / opponent, one per energy cell, side alternating):
    r1   G mx10 + mut10_v + adv10_v x 16, H hh3 + hh4 x 16 = 128
    r2   G same pools, 16 other opps, H hh3 + hh4 (new seeds) = 128
    r3   G mx8 + scan2_b2b + val1_b2b x 24, H hh3 + hh4 x 16 = 160
    val  G mx7 + mut9_v + adv9_v x 32, H hh5 + hh6 x 16 = 192 (hh5 / hh6 were OSB VAL opponents: new seeds; disclosed)
    gate G mx6 + sa2 + fin10_b2b + rf10_v x 56 = 224
- Rules = OSB (r1 top 4 F > 0; r2 top 2 F > 0 and dG > -0.05; r3 VAL-qualify; VAL PASS; GATE (a) broad (b) nx_id 45 / 45
  non-b2b identical to osbv02 (c) battery >= 117), all paired vs osbv02. PASS -> osb2 winner replaces osbv02 as the
  b2b candidate; else osbv02 stays.
- Queue change (before any OSB2 / OSN game): OSB2 runs after OSP (chain375), OSN after OSB2 (chain374 relaunched with
  its wait pointed at OSB2). OSN rules / cells unchanged.

## 11-28 07:46 OSP r1 READ (120 px_low cells = design data; rule 03:25 keep top 3 with dpts > 0, deckL <= base + 1)
- ospp07 (press_always aim 0 -> +500 ft): 87 -> 117 W, +0.750 / g [+0.488, +1.017], flips +32 / -2, dHP +58.1, deckL
  9 -> 1 | ospp06 (one_circle_slow aim +700 -> 0): +0.475, +25 / -6, deckL 9 -> 4 | ospp02 (rd_chase aim +1,000 ->
  +500): +0.275, +25 / -14, deckL 9 -> 3 -> KEEP p07, p06, p02. ospp01 +0.275 but deckL 11 (out); p04 +0.075; p05 0;
  p08 -0.075 (deckL 25); p03 -0.275 (deckL 26: less guard climb = crashes).
- Reading (design): the low-trap loss is a press problem, not a guard problem: aiming the default press 500 ft ABOVE the
  low foe keeps us out of the deck band where the guard fires, so the guard / climb cycle never starts. r2 + VAL
  (untouched px2_low2 + px2_broad2) decide.
- 07:56 OSP r2 READ (r1 + r2 = all 160 px_low): ospp07 119 -> 155 W, +0.675 / g [+0.431, +0.919], flips +40 / -4, dHP
  +51.1, deckL 10 -> 2 | ospp06 119 -> 141, +0.412, +30 / -8, deckL 10 -> 5 -> both VAL-qualify; ospp02 +0.169 (+29 /
  -20) not top 2. (Same cells: px_p4 +0.206, deckL 14.) VAL (px2_low2 72 + px2_broad2 180, untouched) running.
- 08:32 OSP VAL PASS (252 untouched): ospp07 pooled +0.036 / g [-0.053, +0.128] (BROAD2 180 +0.017, LOW2 72 +0.083),
  242 -> 245 W, flips +10 / -7, dHP +4.4, deckL 1 -> 0 -> winner ospp07; ospp06 -0.012 (LOW2 -0.042, deckL 4) out.
  The px_low gain (+0.675) shrank ~10x out of sample: a27-a29 / broad pools are easier for blo_15 (89 % / 98 % W).
- 08:40 OSP GATE PASS: nx_id 45 / 45 non-perch-attack identical, battery 120. ospp07 = blo_15 with press_always (top
  child 23, perch attack only) aim 0 -> +500 ft. sha 5f6d6946, read-only my_agents/_checkpoints/ospp07.yaml.
- 08:4x MERGE osp7b2 = blo_15 + osbv02 children 0-3 + ospp07 child 23 (mk_merge.py, structural ownership asserted;
  sha 62a417cc, validator pass, my_agents/_checkpoints/osp7b2.yaml). No game run on the merged file yet (each part is
  gated; per-scenario it flies the owner's subtree).
- 08:29 USER "when you done, stop and report": OSB2 (chain375) and OSN (chain374) waiters stopped before any game;
  their cells / variants stay registered and untouched. Nothing running.

## 11-28 10:35 OSP7B2 merged-file evaluation (registered before its first game)

- Question: do the separately validated OSB and OSP changes retain their behavior in the merged file, and does the merged file improve a fresh league pairing?
- Frozen arms: read-only blo_15 and osp7b2 (SHA256 b07b70d7 and 62a417cc prefixes). SDK v3.13.0, engine d925627b, default WEZ schedule. The existing fallback nx2_b100 stays frozen.
- Integration budget: play osp7b2 on osp7b2_identity.txt. It contains every OSB win flip, every OSP held-out win flip in either direction, and controls from saved runs. Require exact agreement with the corresponding owner's outcome, HP, end time, WEZ and ATA. These are known control cases.
- Final budget: 16 new opponents, four each from generic attack/defence, aimers, back-to-back specialists and low turners. Each opponent gets a complete 16-game pairing for each arm (256 paired starts, 512 engine games). Draw salt 11369, no historical seeds, two games per side in every scenario per opponent, same two perch seeds on both roles, one per back-to-back energy cell with side rotated across opponents. Generation and SHA256 inputs are recorded in osp7b2_eval.py and lab/_chk/osp7b2_frozen.json. No variant selection on the final pool.
- Promotion requires complete coverage, integration identity, a strictly better official ranking key (points, mean HP difference, kill wins), no net points loss or additional hard-deck losses in either changed role, exact outcomes in the three unaffected roles, and at least 117 of 120 on the merged battery. Hold blo_15 on a complete tie. Report 95% paired opponent-bootstrap intervals, lane and side regressions, and matched kill time separately.
- Reproduce on the frozen files: .venv/Scripts/python.exe -u lab/r2_tools/osp7b2_eval.py run --workers 8. Outputs in lab/results/osp7b2_identity.jsonl, osp7b2_final.jsonl, osp7b2_final_summary.json, and batt_osp7b2.json with provenance.


- 11-28 10:41 OSP7B2 integration PASS. All 54 merged runs reproduced their owner exactly: 31 back-to-back, 17 perch attack, 4 butterfly, 2 perch defence. The frozen final now covers all four scenarios (including neutral). League unit suite passed 15/15.

## 11-28 11:15 OSP7B2 final and battery PASS

- Frozen final completed 512/512 games with zero errors on v3.13.0 / d925627b (c7f2f552dbe1c590). Sixteen new opponents, 16 league-format games per opponent per arm. Merge identity passed 54/54.
- Points 715 to 718, W-D-L 238-1-17 to 239-1-16, mean HP difference +70.69 to +71.33, kill wins 223 to 226. Gain +0.188 points per pairing [0.000, +0.563] and +0.63 HP/game [-0.002, +1.546] (95% opponent bootstrap).
- Perch attack 31/32 to 32/32 (+3 points, +3.24 HP/game). Back-to-back 62/64 in both arms (+0.91 HP/game). Neutral 64/64, butterfly 64/64 and perch defence 32/32 reproduce the incumbent exactly. Deck losses 2 in both arms.
- Regression cases: back-to-back common kill wins took +0.97 s (+2.19 s blue). Another adv_04 perch win took 300 s instead of 75.36 s. Common kill wins overall (222 starts) averaged 0.77 s faster.
- Merged battery 120/120. Compared with the matching incumbent battery, HP margin +88.44 to +86.45 and kill wins 38 to 37.
- Recommend the frozen my_agents/_checkpoints/osp7b2.yaml (62a417cc). Fallback my_agents/_checkpoints/blo_15.yaml (b07b70d7). Before/after table and reproduction in FINALS_REPORT.md. Full per-side and per-cell comparisons in lab/results/osp7b2_final_summary.json.

## 11-28 14:35 OSP2 registration (before first game)
- Question: improve ospp07 perch attack with one further parameter change? Base read-only ospp07; OSP7B2 remains incumbent. SDK v3.13.0 / d925627b, official default WEZ, CPU eight workers, sequential searches.
- Variants osp2p01/p02/p03: press_always child 23 aim +500 -> +300/+800/+1000 ft. osp2p04: ospp07 plus original OSP p02 rd_chase aim +1000 -> +500 ft. Ownership children 7-23 only; all other tree content preserved.
- Frozen cells lab/_chk/osp2_{r1,r2,valL,valB,id}.txt: 120/40/72/180/45; salt 11370. Same OSP opponent membership/count layout (px_low shuffled; px2_low2; px2_broad2); every cell assigned a fresh unique seed excluded from all prior registered/result seeds. Opponents are reused archetypes, not new opponents; no old outcomes reused. All baseline games run paired against ospp07. All five cell lists drawn before first game.
- Rules unchanged from OSP: r1 top 3 dpts>0 and deck<=base+1; cumulative r2 top 2 dpts>=.05, dHP>=0, deck<=base+1, flips-<=flips+. VAL no missing, pooled dpts>=0, low dpts>0, dHP>=0, deck<=base+1, flips-<=flips+; rank F then dHP then code. Gate identity 45/45 non-perch-attack and battery>=117.
- Battery conflict discovered before games: existing battery includes replay-fitted stand-ins, contrary to this task's archetype-only rule. User clarification requested; search rounds proceed, battery execution awaits clarification. No gate threshold changed.
- Implementation plan: validate OSP2 trees/cells and runner, run OSP2 then unchanged OSB2 then unchanged OSN; merge only gate winners by disjoint child ownership; pre-register fresh salt-11371 16-opponent 512-game final against osp7b2 with integration identity and original promotion rule. Skip OSN then OSB2 if needed to finish by 11-29 16:00 KST. No commits/uploads/network.

- Registration timestamp correction: the heading above said 14:35; it was appended before the actual OSP2 start at 14:31:52 KST (status log). No game preceded registration. No experiment rule or cell changed. Static variant ownership/cell counts/unique seeds verified; league unit tests 15/15.

- 11-28 14:37 OSP2 parent identity registration. Active R1 continues on its registered ospp07 arm, which differs from frozen osp7b2 only in non-perch back-to-back branches [0,1,2,3]. Check exact outcomes, HP, end times, WEZ and ATA against ten full-checkpoint osp7b2 replays (first fixed R1 start per opponent family, before reading candidate results). Any discrepancy blocks using component rows as full-build evidence.
- 11-28 14:44 OSP2 parent identity PASS. All ten paired results match exactly between the ospp07 screen component and full frozen osp7b2, including outcome, HP margin, end time, WEZ and ATA.

## 11-28 14:47 battery exception and continuation audit
- User explicitly authorized lab/battery_v340d.txt as the unchanged, disclosed exception to the archetype-only rule. It contains replay-fitted stand-ins and is the same 40-game / >=117 battery used by past gates (OSP7B2:120/120). Archetype-only restriction continues to apply to every search and final-eval opponent. No replacement battery, threshold change, or new confirmation needed.
- Existing OSP2 run (started 14:31:52) continues without duplication. Only the idle continuation watcher (not the search or its workers) was stopped for audit/replacement.
- Audit in progress before dependent games: verify OSP2 fresh-seed exclusion, exact paired arms and unchanged selection rules; harden runner decision provenance, disjoint merge assertions and final evaluator integration checks. All changes below will be disclosed before use; no checkpoints edited.

## 11-28 14:56 continuation self-audit findings and corrections (before dependent games)
- OSP2 PASS: base ospp07; exact expected YAML variants only child 23 (+300/+800/+1000) or child 16 (rd_chase +500); all children 0-6 unchanged. Salt 11370 replay exactly reproduced all 457 seeds; no overlaps with ANY prior lab/_chk or lab/seeds text files, or historical result rows. Exact selection predicates AST-match osp.py; shared os1.stats/rank; every played round includes ospp07 paired on identical cells. Identity list is 45 non-perch-attack cells. No OSP2 source, variants, cells, scoring or thresholds changed after registration.
- HIGH plumbing correction: original daemon inferred gate PASS solely from a log string and could accept stale/absent evidence. New daemon verifies fresh-row identity, OSB2 broad gate metrics, 40 complete battery rows and matching provenance; compares evidence to the sole gate log result, enforces immutable input hashes and refuses consumed gates. Exclusive action/supervisor locks prevent duplicate runs. Already-running OSP2 search was NOT restarted.
- HIGH final-scoring correction: score() could be called separately without checking saved integration results. It now independently requires exact owner identity and rejects any error final rows. This enforces existing required completeness/identity rules; no promotion threshold changed.
- Merge now explicitly asserts disjoint ownership and unchanged unclaimed children (in addition to evaluator assertions). All seven nonempty component combinations are covered by regression checks. Checkpoints hash-match the initial snapshot.
- Final novelty check compares parsed behavior trees excluding agent_name against all existing archetypes and each other; new paths alone are insufficient. Inputs now also freeze battery/dependency files and original owner checkpoints. No final opponents or games were generated before these fixes.
- Deadline plumbing fixed: if OSB2 must be skipped, OSN is also skipped. Conservative launch cutoffs: OSB2 by 11-29 06:00, OSN by 10:00, reserving final time before 16:00. Current observed throughput leaves ample time for all steps.
- OSB2/OSN source files, variants, saved cells and rules remain unchanged. Battery_v340d is the explicitly authorized exception. Gate evidence checks are operational integrity checks, not revised performance rules. No commits/uploads/network calls.

- 11-28 14:59 audit validation complete: 4 merge/layout tests PASS (all 7 nonempty owner combinations), 7 final-scoring boundary/failure tests PASS, 15 league tests previously PASS. Python compilation PASS. Continuation supervisor restarted once after the old idle watcher was stopped; it waits on original OSP2. No unresolved CRITICAL/HIGH audit finding.

## 11-28 T33H8 early-shot restoration registration (before any T33H8 game)
- Request: real perch attacker regression vs red_tactician s3033519802; checkpoints read-only, no commits/uploads/network. OSP2 daemon reports done (15:53:12); user says continuation supervisor stopped. This task uses 8 workers and will not invoke either supervisor or OSP2 gate.
- Diagnosis: 11-08 W 13.29 s, HP 100:0, first hit 9.33 s at ATA 18.6 / range 2991 ft. 11-18 L 92.20 s, HP 0:9.8; practically identical 0-13 s geometry and rd_gun selection, but no hit until ATA 9.9 at 14.07 s. SDK c52b2ec / rulebook change extends timed WEZ to all scenarios: the old 10-20 deg damage is now closed before 60 s. No removed rd_gun branch explains this first regression. 11-28 osp7b2 additionally loses range closure after the +500 ft press change: at 10 s 3074 ft / ATA 26.6 vs 2852 ft / 18.8 on 11-18; no damage by 15 s. First hit now 16.87 s; total dealt 16.6, lost 74.38 s. Correction to request premise: 11-18 took 73.7 HP in press_always, 19.1 gun_track, 5.0 one_circle_slow, 2.2 headon_stable_low; only 11-28 took all 100 in press_always.
- Sole candidate t33h8 = frozen osp7b2, child 23 replaced by selector: when NOT low_altitude(floor_ft=8000, lookahead_s=0), identical press action with aim_above_ft=0 (trace name press_high); otherwise original +500 action. Children 0-22, doctrine and all other content preserved. No time, seed, opponent or replay-specific condition. 8000 ft is an unoptimized high-altitude band well above the existing 2500/3500 ft deck guards; zero offset is the historical value. This is a hypothesis for restoring the ~14 s legal shot, NOT a claim to restore the obsolete 9 s damage or establish a real win.
- Plan: inspect/audit replay and tree lineage, validate sole variant and freeze hashes, run full paired panels and battery, score and log; no parameter retries. Tool lab/r2_tools/t33h8.py, output my_agents/_sweep/finals/combo/t33h8.yaml; agent_name=t33h8. All data/results prefix t33h8, existing search artifacts untouched. Own-study replay parser run with python -I and replay directory as an argument.
- Fresh panel: salt 11372, Random.randrange(1,2**32), exclude all prior lab/_chk and lab/seeds text seeds plus result JSONL seeds and diagnostic real seed. 48 paired perch-attack cells: all 8 a27 low-turners, first 8 sorted fin11_bfadv aimers, fin11_rf indices 02/03/05/06/08/09/11/21 (generic tactical break/dive/zoom family), two unique seeds each; blue attacker. These are reused archetype opponents with fresh starts, not unseen policies. No red_tactician_like_v8 or replay-fitted stand-in in this panel.
- OSP controls: exact px2_low2 72 and px2_broad2 180 cells, rerun BOTH full arms. These are known regression controls, not held-out evidence; existing broad archetype/mutant membership retained as explicitly requested. Identity: nx_id minus blue perch attack = 45 cells covering all other league roles, exact tag/points/HP/condition/time/kill/WEZ/ATA. Battery: both full arms on unchanged battery_v340d 40 games each; user-authorized replay-stand-in exception, candidate >=117/120.
- Freeze all cells and source/candidate/opponent/checkpoint hashes before first game. Complete all 770 engine games for a full audit even if an early panel fails; no new variant after results. Require zero missing/error/stale rows and unchanged hashes/environment. Promotion eligibility requires NO per-cell points loss on any fresh/control/battery cell; exact identity; no mean HP loss in fresh, LOW2 or BROAD2; fresh points gain or a tie with strictly better HP; battery >=117; and plausible restoration of legal early-shot geometry. Any points regression rejects, even if pooled points improve. This strict per-cell interpretation of 'no points loss anywhere' is disclosed now. Complete tie retains osp7b2. No automatic upload/checkpoint replacement.

- T33H8 frozen before first game: candidate SHA256 45946dd1717f2e07450e740ef5e166601613f223757c3567375e8ce854aa4440; incumbent 62a417cc1ea9d87f82338d765cad165273c9d533dffb0a3ae963ea7ae0f19719. Engine load_policy validation passed; immutable manifest lab/_chk/t33h8_frozen.json. 48/72/180/45 cell files complete. Runner started after registration, eight workers, all panels paired from full frozen builds.
- Header verification (python -I, supplied directory as arg): 11-08 explicitly wez=standard / engine=67541ccf; 11-18 and 11-28 wez=timed / engine=d925627b. At integer seconds 0..13, 11-08 versus 11-18 ATA/pitch/node match exactly (14/14 node samples); max range delta 1.4 ft, own altitude delta 2.30 ft, CAS delta 0.28 kt. Thus the vanished 9.33-13.29 s damage is a rules change, not a missing gun node. Real summaries saved privately to lab/results/t33h8_replays.json (11 supplied files).
- Tree lineage check: V23 -> c54 -> c57 retains exact outer rd_chase, rd_gun, gun_track, one_circle_slow and press_always sequences. c54 adds doctrine (slant_hi 6000->4500, energy_backoff .5->.8) and deck_stab; c57 adds scenario latches. Later rd_b45 adds foe_banked>=45 to rd_chase's dive exclusion (11-19/20 registered dive-runner line), preserving rundown thrust against shallow dive runners. It does not displace the observed initial rd_chase->press transition at 4.4 s here. OSP changes only press aim 0->500 in this opening; rd_gun and gun_track remain the original sequences. No removed early gun branch was found.

- T33H8 interim rejection (fresh panel, before remaining controls): at least two baseline wins became losses, so promotion is already blocked by the pre-registered per-cell rule. a27_lvl_1300_lead08_g9 / s1579995779: base W 56.84 s HP 100:0 -> candidate L 205.76 s HP 0:55. a27_lvl_1750_lag_g8 / s793774908: base W 55.78 s HP 100:0 -> candidate L 176.51 s HP 0:100. Both health_zero, not deck. Full registered audit continues; no variant revision, threshold change, or additional search.
- T33H8 fresh panel complete (48 pairs, zero errors): osp7b2 141 pts / 47 W -> t33h8 135 pts / 45 W, HP margin 96.951 -> 88.724 (-8.227), +1/-3 win flips, deck losses 0/0. Low-turner 16:45->39 pts / HP -22.298; aimer 16:48->48 / HP 0; tactical 16:48->48 / HP -2.383. All three points regressions are low-turners, including one new no-contact result. Candidate rejected; full OSP/identity/battery controls remain in progress as registered.
- T33H8 LOW2 complete (72 pairs, exact requested control cells): 198->153 pts, 66->51 W, +3/-18 win flips, HP margin 86.330->49.507 (-36.823), deck losses 0->3. Clear loss of OSP protection despite keeping the +500 action below 8000 ft; the high-altitude approach change propagates into later low-fight outcomes. BROAD2 now running. Still no parameter retries or promotion.

- 11-28 16:31 T33H8 stopped by Claude (user-directed strategy) during BROAD2 controls (160/360): candidate already rejected by the registered per-cell rule (fresh +1/-3, LOW2 +3/-18, deck 0->3); remaining controls cannot change the verdict. Cause finding kept: the vanished 9-13 s real kill vs red_tactician s3033519802 comes from the timed-WEZ rules change (11-08 standard WEZ vs 11-18+ timed), not a tree change. osp7b2 stays.

## 11-28 16:32 OSP2 results
- VAL winner none; GATE not applicable (no VAL winner). {}; battery not run.

OSP2 after r1 (cumulative r1, 120 cells) - keep top 3 with dpts > 0 and deckL <= base + 1
osp2p04 n  120 (G   0 H 120) F +0.150  dG +0.000 dH +0.150  dpts +0.150 opp-CI [+0.024,+0.295] dHP   +6.0  W 112 -> 118 flips +7/-1 deckL 1 -> 1 same 1 miss 0  KEEP
osp2p02 n  120 (G   0 H 120) F +0.050  dG +0.000 dH +0.050  dpts +0.050 opp-CI [-0.157,+0.241] dHP   +0.9  W 112 -> 114 flips +8/-6 deckL 1 -> 0 same 0 miss 0  KEEP
osp2p03 n  120 (G   0 H 120) F -0.075  dG +0.000 dH -0.075  dpts -0.075 opp-CI [-0.264,+0.107] dHP   -5.5  W 112 -> 109 flips +8/-11 deckL 1 -> 0 same 0 miss 0  
osp2p01 n  120 (G   0 H 120) F -0.217  dG +0.000 dH -0.217  dpts -0.217 opp-CI [-0.447,+0.000] dHP  -10.9  W 112 -> 103 flips +7/-16 deckL 1 -> 3 same 1 miss 0  
survivors: osp2p04 osp2p02

OSP2 after r2 (cumulative r1+r2, 160 cells) - VAL qualify (r1 + r2 = 160 fresh low cells): dpts >= +0.05, dHP >= 0, deckL <= base + 1, flips- <= flips+; top 2
osp2p04 n  160 (G   0 H 160) F +0.056  dG +0.000 dH +0.056  dpts +0.056 opp-CI [-0.056,+0.188] dHP   +1.8  W 151 -> 154 flips +7/-4 deckL 1 -> 1 same 1 miss 0  KEEP
osp2p02 n  160 (G   0 H 160) F -0.094  dG +0.000 dH -0.094  dpts -0.094 opp-CI [-0.281,+0.075] dHP   -3.8  W 151 -> 146 flips +8/-13 deckL 1 -> 1 same 0 miss 0  
survivors: osp2p04

OSP2 after val (cumulative valL+valB, 252 cells) - VAL PASS: no missing cell, pooled dpts >= 0, LOW2 dpts > 0, dHP >= 0, deckL <= base + 1, flips- <= flips+; winner = best F
osp2p04 n  252 (G 180 H  72) F -0.058  dG -0.033 dH -0.083  dpts -0.048 opp-CI [-0.105,+0.000] dHP   -2.0  W 250 -> 246 flips +1/-5 deckL 0 -> 1 same 1 miss 0  
survivors: none


## 11-28 16:32 OSB2 execution registration (before first game)
- Question: further improve back-to-back vs osbv02. Original registration and every selection/gate rule unchanged.
- Variants: w01: gun_track envelope ATA 40 -> 50 deg; w02: gun_track envelope range 3000 -> 3500 ft; w03: b2b_turn_down (c0) aim -2500 -> -2000 ft; w04: b2b_delay (c1-c3) 2 -> 1.5 s; w05: one_circle_slow g_burst 1.0 -> 0.8; w06: headon_stable_low foe below 800 -> 400 ft; w07: reverse_in commit 8 -> 4 s; w08: rd_chase aim +1000 -> 0 ft; w09: gun_track g_burst 1.0 -> 0.85; w10: approach lead 0.5 -> 0.3 s.
- Cells: lab/_chk/osb2_r1.txt, lab/_chk/osb2_r2.txt, lab/_chk/osb2_r3.txt, lab/_chk/osb2_val.txt, lab/_chk/osb2_gate.txt; salt 11368; saved pools/counts/seeds unchanged. All paired against osbv02; eight CPU workers, sequential.
- Exact source/arms/cells SHA256: lab/_chk/osb2_execution_frozen.json. Original identity and >=117 battery rules apply, with the user-authorized battery_v340d exception.

## 11-28 19:44 OSB2 results
- VAL winner osb2w10; GATE PASS. {"identity": true, "battery": true, "broad": true}; battery 120.

OSB2 after r1 (cumulative r1, 128 cells) - keep top 4 with F > 0
osb2w10 n  128 (G  64 H  64) F +0.195  dG +0.000 dH +0.391  dpts +0.195 opp-CI [+0.078,+0.320] dHP   +0.1  W 79 -> 91 flips +13/-1 deckL 1 -> 1 same 83 miss 0  KEEP
osb2w02 n  128 (G  64 H  64) F +0.180  dG -0.047 dH +0.406  dpts +0.180 opp-CI [+0.039,+0.312] dHP   +0.3  W 79 -> 91 flips +15/-3 deckL 1 -> 1 same 61 miss 0  KEEP
osb2w03 n  128 (G  64 H  64) F +0.078  dG +0.047 dH +0.109  dpts +0.078 opp-CI [-0.039,+0.195] dHP   +1.6  W 79 -> 85 flips +8/-2 deckL 1 -> 0 same 96 miss 0  KEEP
osb2w04 n  128 (G  64 H  64) F +0.047  dG -0.188 dH +0.281  dpts +0.047 opp-CI [-0.125,+0.211] dHP   -2.1  W 79 -> 84 flips +12/-7 deckL 1 -> 1 same 46 miss 0  KEEP
osb2w01 n  128 (G  64 H  64) F +0.031  dG +0.000 dH +0.062  dpts +0.031 opp-CI [-0.016,+0.094] dHP   -0.0  W 79 -> 82 flips +3/-0 deckL 1 -> 1 same 114 miss 0  
osb2w06 n  128 (G  64 H  64) F +0.023  dG +0.047 dH +0.000  dpts +0.023 opp-CI [+0.000,+0.070] dHP   +0.5  W 79 -> 80 flips +1/-0 deckL 1 -> 0 same 121 miss 0  
osb2w07 n  128 (G  64 H  64) F +0.000  dG +0.000 dH +0.000  dpts +0.000 opp-CI [+0.000,+0.000] dHP   +0.0  W 79 -> 79 flips +0/-0 deckL 1 -> 1 same 128 miss 0  
osb2w08 n  128 (G  64 H  64) F +0.000  dG +0.031 dH -0.031  dpts +0.000 opp-CI [-0.062,+0.070] dHP   -0.6  W 79 -> 81 flips +3/-1 deckL 1 -> 2 same 95 miss 0  
osb2w05 n  128 (G  64 H  64) F -0.047  dG -0.047 dH -0.047  dpts -0.047 opp-CI [-0.141,+0.047] dHP   -0.2  W 79 -> 77 flips +1/-3 deckL 1 -> 0 same 82 miss 0  
osb2w09 n  128 (G  64 H  64) F -0.102  dG -0.094 dH -0.109  dpts -0.102 opp-CI [-0.195,-0.016] dHP   -0.7  W 79 -> 77 flips +1/-3 deckL 1 -> 1 same 69 miss 0  
survivors: osb2w10 osb2w02 osb2w03 osb2w04

OSB2 after r2 (cumulative r1+r2, 256 cells) - keep top 2 with F > 0 and dG > -0.05
osb2w10 n  256 (G 128 H 128) F +0.215  dG +0.039 dH +0.391  dpts +0.215 opp-CI [+0.127,+0.294] dHP   +0.3  W 156 -> 182 flips +27/-1 deckL 1 -> 1 same 161 miss 0  KEEP
osb2w02 n  256 (G 128 H 128) F +0.184  dG +0.016 dH +0.352  dpts +0.184 opp-CI [+0.091,+0.268] dHP   +0.5  W 156 -> 181 flips +29/-4 deckL 1 -> 1 same 120 miss 0  KEEP
osb2w03 n  256 (G 128 H 128) F +0.098  dG +0.039 dH +0.156  dpts +0.098 opp-CI [+0.016,+0.175] dHP   +1.2  W 156 -> 171 flips +19/-4 deckL 1 -> 0 same 192 miss 0  
osb2w04 n  256 (G 128 H 128) F -0.070  dG -0.312 dH +0.172  dpts -0.070 opp-CI [-0.242,+0.088] dHP   -2.4  W 156 -> 157 flips +24/-23 deckL 1 -> 1 same 87 miss 0  
survivors: osb2w10 osb2w02

OSB2 after r3 (cumulative r1+r2+r3, 416 cells) - VAL qualify: F >= +0.05, dG >= -0.02, dHP >= 0, deckL <= base + 1, flips- <= flips+
osb2w10 n  416 (G 224 H 192) F +0.234  dG +0.071 dH +0.396  dpts +0.221 opp-CI [+0.148,+0.289] dHP   +0.3  W 250 -> 294 flips +46/-2 deckL 1 -> 1 same 259 miss 0  KEEP
osb2w02 n  416 (G 224 H 192) F +0.230  dG +0.080 dH +0.380  dpts +0.219 opp-CI [+0.148,+0.280] dHP   +0.5  W 250 -> 295 flips +49/-4 deckL 1 -> 1 same 191 miss 0  KEEP
survivors: osb2w10 osb2w02

OSB2 after val (cumulative val, 192 cells) - VAL PASS: F > 0, dG >= -0.02, dHP >= 0, deckL <= base, flips- <= flips+ + 2; winner = best F
osb2w02 n  192 (G 128 H  64) F +0.277  dG +0.023 dH +0.531  dpts +0.193 opp-CI [+0.083,+0.312] dHP   +0.3  W 125 -> 142 flips +19/-2 deckL 0 -> 1 same 88 miss 0  
osb2w10 n  192 (G 128 H  64) F +0.234  dG +0.047 dH +0.422  dpts +0.172 opp-CI [+0.099,+0.250] dHP   +0.5  W 125 -> 140 flips +15/-0 deckL 0 -> 0 same 103 miss 0  KEEP
survivors: osb2w10


## 11-28 19:44 OSN execution registration (before first game)
- Question: further improve neutral vs blo_15. Original registration and every selection/gate rule unchanged.
- Variants: n01: gun_track track ATA 30 -> 20 deg; n02: gun_track envelope ATA 30 -> 40 deg; n03: approach lead 0.5 -> 1.0 s; n04: one_circle_slow aim +700 -> 0 ft; n05: one_circle_slow aim +700 -> +1500 ft; n06: one_circle_slow min speed 230 -> 260 kcas; n07: one_circle_slow range 6000 -> 9000 ft; n08: press_always g_full_ata 20 -> 35 deg; n09: press_always aim 0 -> +500 ft; n10: overshoot_control lag 1500 -> 2500 ft.
- Cells: lab/_chk/osn_r1.txt, lab/_chk/osn_r2.txt, lab/_chk/osn_val.txt; salt 11367; saved pools/counts/seeds unchanged. All paired against blo_15; eight CPU workers, sequential.
- Exact source/arms/cells SHA256: lab/_chk/osn_execution_frozen.json. Original identity and >=117 battery rules apply, with the user-authorized battery_v340d exception.

## 11-28 STALEMATE / lead transfer registration (before any new game)
- Priority A: reduce no_contact under SDK v3.13.0 / d925627b timed WEZ; priority B: transfer approach_lead5 lead_time_s=0.3 independently to neutral child 5 and default/perch attack children 7-23. No games until osfinal_status.txt contains daemon done. Existing supervisor, its scripts/results and checkpoints remain untouched. Eight workers thereafter, sequential searches; no commits/uploads/network.
- BASE: verified passing osfinal, otherwise osp7b2 with gated osb2w10 children 0-3. Store immutable copy smbase in my_agents/_sweep/finals/stalemate. agent_name equals bare filename. Freeze exact BASE, arms, cells, opponents, engine fingerprint and dependencies before any game.
- Replay diagnosis (private audit: lab/results/stalemate_replay_audit.json, python -I with directory arguments): new three X each have 18 detected range minima/passes. Neutral seeds 1917832445 and 3683890511 run deck recovery for every sampled tick after 180 s, min ATA in 500-3000 ft =40.1 deg, min altitude about 1010-1015 ft. B2B seed 1852206098 runs press_always for every sampled tick after 180 s, min ATA=41.5 deg. Both sides have zero sampled legal-angle gun-range ticks in all three timed-WEZ phases. Opponent tactical nodes are not exposed (unknown); geometry only. Old three X show related press/deck orbit and zero sampled legal opportunities. Sampling is 0.1 s, not engine-tick proof; no damage result corroborates. Trigger design does not use opponent names or seeds.
- API limitation: enemy HP and damage/pass counters are unavailable. Late trigger = elapsed>=120 s and NOT low_health(hp=100); it proves only our full HP, not absence of damage dealt. Cannot promise all prior wins unchanged; strict gates test that. Initial 120 s behavior unchanged apart from latch clock rounding.
- A groups an (neutral child 5) and ab (b2b children 0-3), independently: arm 0 short lead .3 / g1 / vertical offset0; arm1 lag1500 / g.8 / offset+700; arm2 pure / g.8 / absolute altitude3500. All are within 9000 ft and placed after gun_track, retaining higher-priority safety/defensive branches. Arm3 changes recover_* actions only behind the late healthy trigger to aim_alt_ft3500, retaining original guard conditions, g, mode and commit wrappers. This targets safety-branch starvation, rather than bypassing deck protection. Other content unchanged and ownership asserted.
- B groups bn (neutral) and bp (default/perch attack) each one arm, approach_lead5 .3 only. If BASE already has .3 in an owned region, identical arm is omitted. No unregistered tuning after results.
- Seeds: Random(11373), exclude all os1.used_seeds at freeze. Each group r1/r2/VAL/GATE uses respectively 6/8/12/16 generic and mutant opponents; generic pools mx10+adv10_v, mx8+adv10_v, mx7+adv9_v, mx6+rf10_v; mutant pools mut10_v, mut10_v, mut9_v, mut8_v (only if absent, fixed fallback mut9_v). Within-group sampled opponents excluded from later rounds. In each round also four explicitly reused self/BlackMamba lineage opponents smbase, osp7b2, blo_15, osbv02; these are fresh-start controls, NOT unseen-opponent validation. Both sides on neutral/b2b; all four seed%4 energy cells on b2b. Perch attack blue only. No supplied-opponent stand-ins. Hard group includes mutants and lineage controls.
- r1 retains top2, r2 retains top1, VAL retains top1, ranked F then HP then name. Every stage requires positive mean points, nonnegative HP difference, no additional deck losses, lost wins<=gained wins; A additionally requires fewer no_contact outcomes. F = equal generic/hard mean paired points, as os1. Stop a search when no survivor. X/no_contact is valid zero-point evidence, not an error. Missing/stale/error rows block progression.
- GATE: separate group broad cells plus fresh all-role broad panel (16 mx6/rf10 archetypes, both sides, all b2b energy cells), px2_low2, px2_broad2, osb2 VAL controls. Strict NO PER-CELL POINTS LOSS; nonnegative panel mean HP, no extra deck losses; exact full outcome signature on untouched roles; battery_v340d >=117/120 (authorized exception). Both arms rerun, provenance checked. Reused control cells not fresh held-out claims.
- Merge only GATE winners with disjoint ownership asserted. Priority an over bn for overlapping child5; do not stack them. Final held-out: 16 NEW semantic-unique opponents (6 mk_realfam seed26112871,5 mk_bfadv seed26112872,5 mk_b2bfam seed26112873); Random11377, 256 paired cells /512 games, balanced sides, all scenarios, all b2b cells. Require strict ranking tuple improvement (points, HP difference, kills), no net points loss/extra deck loss in changed roles, exact unaffected roles, exact owner integration controls, battery>=117. One final gate; no performance retries. Tie/failure retains BASE. No checkpoint promotion.
- Runnable continuation: lab/r2_tools/stalemate.py run; status lab/results/stalemate_status.txt; per-round JSON summaries and full rows. Results append to this plan and FINALS_REPORT. Deadline risk: existing supervisor completion is a hard prerequisite, so 07:00 candidate readiness depends on its finish and full gate throughput; an incomplete candidate is never declared validated.
- Registration clarification before first game: A neutral runs before A b2b, then B neutral and B perch. Single-process lock prevents duplicate watchers. No new panel/battery launches after 11-29 17:00 KST. Terminal search decisions are cached; matching partial rows resume, but final seeds are never redrawn and completed final outcomes are never retried. Per-family/side/energy-cell X counts and denominators are written to *_strata.json. Ten load-policy validations, four boundary/ownership tests, and Python compilation PASS; zero new games played.
- 21:12 KST continuation verified: hidden breakaway PowerShell PID2368, status explicitly waiting for osfinal daemon done; zero stalemate game JSONL files. Live osp7b2 SHA256 remains 62a417cc1ea9d87f82338d765cad165273c9d533dffb0a3ae963ea7ae0f19719. Historical near-mirror audit confirms rc3_b2b9 has 15 mutant X rows (8 blue/7 red); historical counts, not current BASE rates. OSN first-round progress 850/1056 at last observation; 07:00 target at risk because prerequisite plus full validation remains.

## 11-28 22:11 OSN results
- VAL winner none; GATE not applicable (no VAL winner). {}; battery not run.

OSN after r1 (cumulative r1, 96 cells) - keep top 3 with F > 0 and deckL <= base + 1
osnn01  n   96 (G  48 H  48) F +0.062  dG +0.000 dH +0.125  dpts +0.062 opp-CI [+0.000,+0.156] dHP   -0.3  W 87 -> 89 flips +2/-0 deckL 1 -> 0 same 21 miss 0  KEEP
osnn03  n   96 (G  48 H  48) F +0.062  dG +0.000 dH +0.125  dpts +0.062 opp-CI [-0.062,+0.188] dHP   -0.4  W 87 -> 89 flips +3/-1 deckL 1 -> 0 same 17 miss 0  KEEP
osnn06  n   96 (G  48 H  48) F +0.031  dG +0.000 dH +0.062  dpts +0.031 opp-CI [+0.000,+0.094] dHP   +1.2  W 87 -> 88 flips +1/-0 deckL 1 -> 0 same 79 miss 0  KEEP
osnn05  n   96 (G  48 H  48) F +0.031  dG +0.000 dH +0.062  dpts +0.031 opp-CI [+0.000,+0.094] dHP   +1.1  W 87 -> 88 flips +1/-0 deckL 1 -> 0 same 59 miss 0  
osnn04  n   96 (G  48 H  48) F +0.031  dG +0.000 dH +0.062  dpts +0.031 opp-CI [+0.000,+0.094] dHP   +0.5  W 87 -> 88 flips +1/-0 deckL 1 -> 0 same 59 miss 0  
osnn02  n   96 (G  48 H  48) F +0.031  dG +0.000 dH +0.062  dpts +0.031 opp-CI [+0.000,+0.094] dHP   +0.2  W 87 -> 88 flips +1/-0 deckL 1 -> 0 same 81 miss 0  
osnn07  n   96 (G  48 H  48) F +0.000  dG +0.000 dH +0.000  dpts +0.000 opp-CI [+0.000,+0.000] dHP   +0.0  W 87 -> 87 flips +0/-0 deckL 1 -> 1 same 94 miss 0  
osnn10  n   96 (G  48 H  48) F +0.000  dG +0.000 dH +0.000  dpts +0.000 opp-CI [+0.000,+0.000] dHP   +0.0  W 87 -> 87 flips +0/-0 deckL 1 -> 1 same 96 miss 0  
osnn08  n   96 (G  48 H  48) F -0.094  dG -0.062 dH -0.125  dpts -0.094 opp-CI [-0.250,+0.062] dHP   -8.2  W 87 -> 84 flips +2/-5 deckL 1 -> 1 same 15 miss 0  
osnn09  n   96 (G  48 H  48) F -0.562  dG -0.375 dH -0.750  dpts -0.562 opp-CI [-0.938,-0.188] dHP  -42.1  W 87 -> 69 flips +5/-23 deckL 1 -> 0 same 12 miss 0  
survivors: osnn01 osnn03 osnn06

OSN after r2 (cumulative r1+r2, 192 cells) - VAL qualify: F >= +0.05, dG >= -0.02, dHP >= 0, deckL <= base + 1, flips- <= flips+; top 2
osnn03  n  192 (G  96 H  96) F +0.047  dG +0.000 dH +0.094  dpts +0.047 opp-CI [-0.016,+0.125] dHP   +0.5  W 180 -> 183 flips +4/-1 deckL 1 -> 0 same 33 miss 0  
osnn01  n  192 (G  96 H  96) F +0.047  dG +0.000 dH +0.094  dpts +0.047 opp-CI [+0.000,+0.109] dHP   +0.2  W 180 -> 183 flips +3/-0 deckL 1 -> 0 same 34 miss 0  
osnn06  n  192 (G  96 H  96) F +0.016  dG +0.000 dH +0.031  dpts +0.016 opp-CI [+0.000,+0.047] dHP   +0.6  W 180 -> 181 flips +1/-0 deckL 1 -> 0 same 167 miss 0  
survivors: none


## 11-28 22:11 OSFINAL registration (before first game)
- Question: do all independently gated component improvements retain owner behavior and improve osp7b2 together? Candidate my_agents/_sweep/finals/combo/osfinal.yaml, SHA256 5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17; baseline read-only osp7b2 (62a417cc).
- Merge only GATE winners, with explicit non-overlapping ownership: b2b 0-3, neutral 5, perch attack 7-23. Exact owners/affected roles in lab/_chk/osfinal_owners.json; unchanged children and metadata asserted.
- Integration: every observed component win flip in either direction plus controls per owner/role/side/b2b energy cell, compared exactly with frozen owner rows (tag, points, condition, HP, kills, time, WEZ, ATA). Controls are diagnostic known cells, not fresh final games.
- Final: 16 NEW archetype opponents, four each from mk_realfam (seed 26112841), mk_bfadv (26112842), mk_b2bfam (26112843), and newly parameterized generic low turners. No replay-fitted stand-ins. New generator seeds/parameters fixed in osfinal_eval.py before results; no adaptive choice.
- Salt 11371, historical seeds excluded. 256 paired starts / 512 games, 16 cells per opponent per arm: four per scenario; balanced sides, perch seeds shared across sides, b2b energy cells 0-3. Inputs frozen with SHA256 before first game at lab/_chk/osfinal_frozen.json.
- Promotion EXACTLY as osp7b2_eval.py: complete valid coverage and integration identity; strictly better official ranking tuple (points, mean HP difference, kill wins); no net point loss or extra deck losses in EACH changed role; exact outcomes in all unaffected roles; unchanged battery_v340d >=117/120. Complete tie retains osp7b2. Battery is the explicit user-authorized replay-fitted-opponent exception.
- Report opponent-bootstrap 95% intervals, role/side/b2b-cell regressions and matched kill time. One final evaluation only; failure retains osp7b2. Eight CPU workers, no concurrent search. Completion deadline 11-29 16:00 KST.


## 11-28 22:55 OSFINAL results
- my_agents/_sweep/finals/combo/osfinal.yaml; SHA256 5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17; evaluation PASS.
- 512/512 final games, integration 91 cells; checks {"integration_identity": true, "official_keys_improve": true, "unchanged_roles_identical": true, "changed_role_points_nonnegative": true, "no_extra_changed_role_deck_losses": true, "battery": true}.
- Points 732->735, W-D-L-X 244-0-12-0->245-0-11-0, HP difference 82.536->82.842, flips +1/-0, deck 1->1; battery 120/120.
- Full role/side/family/energy-cell statistics and intervals: lab/results/osfinal_final_summary.json.



## STALEMATE exact inputs frozen before first game
{"base_sha256": "bef217f7d40f0348f1c024c991432ece1c1701be503bd281997aceb719dd48a7", "arms": {"ab": ["smab0", "smab1", "smab2", "smab3"], "an": ["sman0", "sman1", "sman2", "sman3"], "bn": ["smbn0"], "bp": ["smbp0"]}, "cells": ["lab\\_chk\\stalemate_ab_r1.txt", "lab\\_chk\\stalemate_ab_r2.txt", "lab\\_chk\\stalemate_ab_val.txt", "lab\\_chk\\stalemate_ab_gate.txt", "lab\\_chk\\stalemate_an_r1.txt", "lab\\_chk\\stalemate_an_r2.txt", "lab\\_chk\\stalemate_an_val.txt", "lab\\_chk\\stalemate_an_gate.txt", "lab\\_chk\\stalemate_bn_r1.txt", "lab\\_chk\\stalemate_bn_r2.txt", "lab\\_chk\\stalemate_bn_val.txt", "lab\\_chk\\stalemate_bn_gate.txt", "lab\\_chk\\stalemate_bp_r1.txt", "lab\\_chk\\stalemate_bp_r2.txt", "lab\\_chk\\stalemate_bp_val.txt", "lab\\_chk\\stalemate_bp_gate.txt", "lab\\_chk\\stalemate_all_gate.txt"], "manifest": "lab/_chk/stalemate_frozen.json"}

STALEMATE an r1: sman0: n=32, points 66->66, W 22->22, X 8->8, dHP -1.48, deck 2->2; sman1: n=32, points 66->54, W 22->18, X 8->12, dHP -13.98, deck 2->2; sman2: n=32, points 66->60, W 22->20, X 8->10, dHP -13.24, deck 2->2; sman3: n=32, points 66->66, W 22->22, X 8->0, dHP -18.82, deck 2->2

STALEMATE ab r1: smab0: n=128, points 311->311, W 97->97, X 0->0, dHP -0.03, deck 2->2; smab1: n=128, points 311->311, W 97->97, X 0->0, dHP -1.15, deck 2->2; smab2: n=128, points 311->305, W 97->95, X 0->0, dHP -2.71, deck 2->2; smab3: n=128, points 311->311, W 97->97, X 0->0, dHP +0.00, deck 2->2

STALEMATE bn r1: smbn0: n=32, points 66->60, W 22->20, X 8->8, dHP -8.98, deck 0->0

STALEMATE bp r1: smbp0: n=16, points 36->36, W 12->12, X 0->0, dHP +0.00, deck 0->0

STALEMATE no GATE winner; retain BASE my_agents\_sweep\finals\stalemate\smbase.yaml SHA256 bef217f7d40f0348f1c024c991432ece1c1701be503bd281997aceb719dd48a7

## 11-29 CYCLE2 diagnostic registration (before games)
- BASE read-only checkpoints/osfinal.yaml SHA256 5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17; fallback osp7b2. Prior chain done and no Python processes observed. One game job at a time.
- Diagnostic only, no selection: replay neutral seeds2202463862 and2925823061 blue with prior smbase/sman3 against their saved opponents (4 games); osfinal loss cells butterfly1957319228, butterfly960613001, perch-defence2556553879 (3 games). Save 120Hz ACMI and own-study tick summaries. These are consumed known cells, not fresh evidence, and never used to promote.
- Observed correction: osfinal has11 non-wins, not12. Arm3 neutral X conversions:6 health_zero gun losses,2 timeout losses, no new deck losses, zero damage dealt in all8. Real red_rl lab mismatch is user-reported; replay-derived opponents will not be fitted.

## 11-29 CYCLE2 search registration (before first search game)
- Evidence: 7 diagnostic games completed serially as one pool before this chain. Neutral baseline two representative cells reproduce X; sman3 yields gun death or timeout loss. Seed2202463862 first damage199.59s: own ATA115 vs foe30, range2239; own late speed falls to253KCAS, altitude stays1437+ft. The 3500ft recovery change surrenders nose geometry; energy loss contributes, not a deck death. Self mirror takes first tiny damage only near300s. No enemy HP/pass counter is available; use ownHP100 and elapsed120 as before.
- Final-eval non-wins corrected to11: butterfly4 gun+1deck (three gun losses adv02, one rf02), perch defence3 gun to low-turners, b2b1 gun+1timeout, neutral1 gun. Butterfly adv02 trace:98.8 damage taken/81 dealt in gun_track, equal WEZ2.175s; best own ATA2.3 vs foe0.1. Perch-defence low1 trace: zero damage dealt; own ATA98.8+ then102.2+, speed down206KCAS; shot from60.3s, mainly press/one_circle. Butterfly deck case retains100HP, so independent terrain failure. These are distinct clusters, no universal explanation asserted. Lab battery120 does not validate reported real red_rl head-on2/neutral1 losses; no real-policy reconstruction or fitted opponents.
- Two levers, four arms. First an owns top5: an0 suppresses only deck_stab/deck_guard after120s, ownHP100, CAS>=300 and projected altitude at2s>=1500, permitting existing gun/press branches; original guards operate whenever margin absent. an1 shortens those two recovery commits3->0.5s under late/full-HP trigger, retains original safety conditions and actions. No forced3500ft climb; no lead/pursuit retest. Second bf owns top4: bf0 gun_track uses stable mode only when HCA>=120; bf1 same head-on-only branch changes g_full_ata20->35; both retain original action off head-on. One parameter per arm. Both scenarios materially contribute to16 games/pairing; diagnostic populations are not estimates of real opponent frequency.
- BASE fixed read-only osfinal SHA2565bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17; semantic copy c2base. Search directory my_agents/_sweep/finals/cycle2; names c2an0,c2an1,c2bf0,c2bf1. Freeze full input hashes before games. No checkpoint edits, commits or network.
- Fresh Random11378 seeds excluded via os1.used_seeds. Per group r1/r2/VAL/group-GATE respectively32/40/56/72 cells:6/8/12/16 generic plus same hard counts plus4 self/lineage controls, both sides one shared fresh seed per opponent. Generic mx10,mx8,mx7,mx6+rf10_v; neutral hard mut10_v (r1/r2 disjoint),mut9_v,mut8_v; butterfly hard adv10_v (r1/r2 disjoint),adv9_v,adv8_v. Sampled opponents within a group excluded from later rounds. Repeated lineage controls c2base,osp7b2,blo_15,osbv02 use new seeds and are explicitly NOT unseen-opponent validation. Archetypes only.
- r1 top2, r2 top1, VAL top1 by F(equal generic/hard paired points), then HP/name. Each stage requires mean paired points>0, HP>=0, deck losses<=BASE, lost wins<=gained wins; neutral also fewer X. No survivor automatically advances to butterfly. Do not alter variants after outcomes; dead lever stays dead.
- GATE: group-GATE plus224-cell all-role broad panel (16 generic archetypes, both sides/all b2b cells); known px2_low2(72),px2_broad2(180),osb2 VAL(192) controls. Paired complete fresh-provenance rows; NO PER-ROLE points loss, nonnegative roleHP, no extra deck loss; exact SIG identity on untouched roles; battery_v340d>=117/120, authorized exception. All controls are regression evidence, not held-out claims.
- Merge disjoint winners top5/top4 into my_agents/_sweep/finals/combo/cycle2final.yaml, name cycle2final; that exact file evaluated. Final16 NEW semantic-unique archetypes:6 mk_realfam seed26112981,5 mk_bfadv26112982,5 mk_b2bfam26112983; salt11379;256paired cells/512games, balanced sides/all roles/all b2b cells. Strict official tuple improvement, no changed-role points loss/extra deck loss, exact unaffected roles and owner integration, battery>=117. Complete tie/failure retains osfinal; no performance retries.
- One locked detached chain, eight workers per league job, all calls blocking/sequential. Do not launch new search group at/after12:00 to reserve integration time; no panel/battery after17:00. Planned finish comfortably before16:00; timings depend on survivors. Expected r1 5-12min/group, r2+VAL15-30min/group, full GATE1-2h/winner, merge/final1-2h. Status lab/results/cycle2_status.txt; complete rows, strata and summaries saved. No extra games running when chain starts.


## CYCLE2 exact inputs frozen before first game
{"base_sha256": "2386edd693ffd4742c74e5e986909b9e7c551325d746ce5916861381fe16ae76", "arms": {"an": ["c2an0", "c2an1"], "bf": ["c2bf0", "c2bf1"]}, "cells": ["lab\\_chk\\cycle2_an_r1.txt", "lab\\_chk\\cycle2_an_r2.txt", "lab\\_chk\\cycle2_an_val.txt", "lab\\_chk\\cycle2_an_gate.txt", "lab\\_chk\\cycle2_bf_r1.txt", "lab\\_chk\\cycle2_bf_r2.txt", "lab\\_chk\\cycle2_bf_val.txt", "lab\\_chk\\cycle2_bf_gate.txt", "lab\\_chk\\cycle2_all_gate.txt"], "manifest": "lab/_chk/cycle2_frozen.json"}
- 00:17 launch verification: diagnostic pool exit0, no Python process before launch; breakaway chain PID18364 started00:16:21, frozen manifest complete00:16:28, first and only league job an_r1 started00:16:29 (96 games). Four unit tests and engine load checks pass. Full-rate trace artifacts lab/results/cycle2_traces. All8 prior X are lineage controls, not mutants; root-cause inference bounded accordingly. ETA full surviving chain04:00-08:00 (measured prior throughput, not guarantee), before16:00 target; no new panel after17:00.

CYCLE2 an r1: c2an0: n=32, points 66->66, W 22->22, X 8->8, dHP +0.00, deck 0->0; c2an1: n=32, points 66->66, W 22->22, X 8->8, dHP -0.36, deck 0->0

CYCLE2 bf r1: c2bf0: n=32, points 69->75, W 22->25, X 0->0, dHP +3.19, deck 0->0; c2bf1: n=32, points 69->66, W 22->21, X 0->0, dHP -4.29, deck 0->0

CYCLE2 bf r2: c2bf0: n=40, points 74->78, W 23->26, X 0->0, dHP +6.77, deck 0->0

CYCLE2 bf val: c2bf0: n=56, points 122->105, W 40->35, X 0->0, dHP -8.97, deck 0->0

CYCLE2 no GATE winner; retain BASE my_agents\_sweep\finals\cycle2\c2base.yaml SHA256 2386edd693ffd4742c74e5e986909b9e7c551325d746ce5916861381fe16ae76

## 11-29 00:50 CYCLE3 registration (written by Claude after Codex usage limit at 00:38; before any CYCLE3 game)
- CYCLE2 closed 00:39: an0/an1 identical to BASE (X 8 -> 8, levers never fire); bf0 r1 +6 / r2 +4 pts but VAL 122 -> 105 (W 40 -> 35, dHP -9.0) FAIL; bf1 r1 FAIL. No GATE winner; BASE stays osfinal.
- Tool lab/r2_tools/cycle3.py (Codex, reviewed by Claude, unchanged). BASE = osfinal (CYCLE2 no final) semantic copy c3base. Salt 11380 (W3 repro 11381, final 11382), fresh seeds excluding os1.used_seeds.
- Diagnostics first (no selection): 3 osfinal perch-defence non-wins re-traced; playback.py of 3 real 11-23 red_rl gun losses (acmi22, -I, diagnosis only); W3 b2b cell-2 reproduction 16 opps x 2 sides = 32 games (mut9_v/hh5/rlfam_val + 4 lineage). No W3 fix without X evidence.
- W1 pd (top child 6 only): wrap press_always / one_circle_slow with below_fighting_speed 280 kcas AND is_defensive aspect 120 -> c3pd0 g_burst 0.3, c3pd1 g_full_ata_deg 60. Hypothesis: slow defensive turn (~206 kcas, ATA > 102) bleeds energy; lower g regains speed. Cells red perch_offense, G mx10/mx8/mx7/mx6+rf10_v, H low+slow_dev / slow_val+a27 / slow_test+a28.
- W2 nu (child 5) / pa (children 7-23): gun_track inside is_head_on hca 120 -> mode stable (c3nu0 / c3pa0). Hypothesis: real red_rl gun deaths come during gun_track head-on exchange. Cells both sides, G rlfam/rltt (dev/val/fin11_rl), H sa1; pa also headon scenario.
- Rounds r1 8+8 opps, r2 8+8, VAL 12+12, group GATE 16+16; r1 top 2, then top 1. Stage pass: no missing, dpts > 0, dHP >= 0, deck <= BASE, flips- <= flips+. GATE: group gate per role no loss + broad 16 opps x all 4 scenarios x both sides (b2b 4 cells) + px2_low2 / px2_broad2 / osb2_val controls, per-role dpts >= 0, dHP >= 0, deck <= BASE, untouched roles identical, battery >= 117.
- Winners merged (disjoint owners asserted) -> my_agents/_sweep/finals/combo/cycle3final.yaml; final 16 NEW semantic-unique archetypes 512 games salt 11382, rank (points, HP, kills) > BASE, affected roles no loss, untouched identical, merged owners reproduce, battery >= 117.
- Cutoffs: no group start >= 10:00, no panel >= 15:00, jobs killed 15:55. One game job at a time, 8 workers.

CYCLE3 W3 REPRODUCED 4/32; needs evidence-based variant registration, no automatic replay-fitted arm; W1/W2 searches continue.


## CYCLE3 exact inputs frozen before first game
{"base_sha256": "3bcb555cc70bb41da560152df953497662d27364c0ad50048b80e4c4f97a1f6e", "arms": {"pd": ["c3pd0", "c3pd1"], "nu": ["c3nu0"], "pa": ["c3pa0"]}, "cells": ["lab\\_chk\\cycle3_pd_r1.txt", "lab\\_chk\\cycle3_pd_r2.txt", "lab\\_chk\\cycle3_pd_val.txt", "lab\\_chk\\cycle3_pd_gate.txt", "lab\\_chk\\cycle3_nu_r1.txt", "lab\\_chk\\cycle3_nu_r2.txt", "lab\\_chk\\cycle3_nu_val.txt", "lab\\_chk\\cycle3_nu_gate.txt", "lab\\_chk\\cycle3_pa_r1.txt", "lab\\_chk\\cycle3_pa_r2.txt", "lab\\_chk\\cycle3_pa_val.txt", "lab\\_chk\\cycle3_pa_gate.txt", "lab\\_chk\\cycle3_all_gate.txt"], "manifest": "lab/_chk/cycle3_frozen.json"}

CYCLE3 pd r1: c3pd0: n=16, points 48->45, W 16->15, X 0->0, dHP -9.40, deck 0->0; c3pd1: n=16, points 48->48, W 16->16, X 0->0, dHP +0.52, deck 0->0

CYCLE3 nu r1: c3nu0: n=32, points 96->90, W 32->30, X 0->0, dHP -23.13, deck 0->0

CYCLE3 pa r1: c3pa0: n=64, points 155->147, W 51->49, X 0->1, dHP -1.60, deck 0->0

CYCLE3 no GATE winner; retain BASE my_agents\_sweep\finals\cycle3\c3base.yaml SHA256 3bcb555cc70bb41da560152df953497662d27364c0ad50048b80e4c4f97a1f6e

## 11-29 01:15 CYCLE3 closed + B2BSCAN registration (Claude, Codex limited)
- CYCLE3 all r1 FAIL: pd0 48->45 dHP -9.4; pd1 48->48 (+0.5 HP, not > 0 pts); nu0 96->90 dHP -23.1; pa0 155->147 X 0->1. No winner, BASE osfinal stays.
- W3 repro 4 X + 10 D of 32 b2b cell-2 games, ALL vs hh5 (hold-high MIRROR mutants of our tree) or our own lineage: symmetric outcomes (equal HP, ATA 74.5 both) = mirror orbit, not league evidence yet.
- B2BSCAN (lab/r2_tools/b2bscan.py, diagnostic only, no selection): osfinal alone, b2b all 4 cells x both sides vs 3 opps from each of 10 non-mirror pools (fin11_b2b fin10_b2b mx13 mx12 fin11_rf fin11_bfadv adv12_v mut12_v fin11_rl fin11_tt), fresh seeds Random(11383) = 240 games. X/D rate per cell/pool decides whether a b2b orbit-breaker search is worth CPU.

## 11-29 01:35 B2BSCAN result + ALLSCAN registration (Claude, Codex limited)
- B2BSCAN 240 games (= 120 unique seeds; b2b sides symmetric): osfinal 218 W / 22 L, 0 X, 0 D. Losses: cell0 10, cells 1-3 4 each; pools mx12 8, fin11_rf 6, mx13 4, fin11_b2b 2, mut12_v 2; all fast gun races (26-92 s, foe left 0.3-41 HP). b2b orbit-breaker CLOSED (X/D only vs mirrors).
- Lab neutral X (stalemate an r1, 8/8) were ALL self / lineage mirrors (smbase, osp7b2, blo_15, osbv02); only non-mirror non-win = mx_34 hard_deck. Neutral X lever CLOSED for the lab; real The_Chase X noted (zmin ~1,000 ft both, lineage-like play).
- Real scrim The_Chase bf red 0-2 = pass-1 damage race (our ATA 4.5 vs 0.3-1.5, -9 HP), pass 2 even, die with foe on 6-8 HP; same cluster as lab adv02 (own ATA 2.3 vs 0.1).
- ALLSCAN (b2bscan.py cells_all / report_all, diagnostic only, no selection): osfinal vs mx12 14 + mx13 14 + sa1 8 + fin11_rf 6 opps x neutral / perch_offense / butterfly x both sides, fresh seeds Random(11384) = 252 games. Purpose: locate hidden loss clusters per role for the next search.

## 11-29 01:58 ALLSCAN result (Claude)
- osfinal 252 games: neutral 84 W / 0; perch attack 39 W 2 X 1 L; perch defence 40 W 2 L (ATA 110-121 vs 27-33, killed ~63 s); butterfly 61 W 12 L 11 D, all non-wins vs mx12/mx13 (doctrine mutants of C23/DL2DN lineage), symmetric 2-pass head-on race (both dead ~23-24 s). sa1 47/48, fin11_rf 36/36.
- Assigned CYCLE4 to Codex: H4 bf pass-2 joust -> press-fight conversion (bf owner only), held-out non-mx VAL; lever 2 perch-attack offensive orbit (no-contact X at ATA 35-41).

## 11-29 02:08 CYCLE4 registration (before any game; Claude-directed implementation)
- Plan: construct two butterfly owner-local arms, validate policy loading/ownership/guard identity and selection failure cases, freeze all inputs, then detach a sequential search/VAL/GATE/final runner. No commits; checkpoint osfinal read-only SHA256 5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17.
- c4bf_press14: elapsed >=14 s + HCA >=120; replace the action of existing gun_track/ho_reg2/ho_pure/headon_stable_low/approach_lead5 branches with child-5 neutral press tail (overshoot_control, one_circle_slow, press_always), keeping original branch conditions and fallback. Diff from closed P3/BFB/BFB2/p2_regld7: behavioral subtree substitution, not joust aim/control tuning. Diff from P4: no 10-20 s diving-foe turnaround. Diff from BFR: post-14 s, not pass-1 opening denial. Diff from bf15 (mk_r4.py gen_v21h): no committed 15 s extension of a fast fruitless rear chase.
- c4bf_press60: identical conversion with the sole additional own HP <=60 gate (strict low_health DSL encoded with 60.000001). Same closed-arm distinctions; only one trigger parameter differs from press14. Original child 4 deck/stall guards and every other top child + doctrine asserted identical. Grafted aim at most +700 ft; no new climb command.
- Automatic LEVER2 iff all BF arms fail R1 (including R1 budget rejection): c4pa_cutlow/c4pa_cuthigh differ only in lead aim -500/+500 ft, lead_time 1.0. Insert before child15 action selection, preserving original child15 as fallback and top-child count; only perch owner children 7-23 authorized, actual change child15. Trigger elapsed >=120, HP100, offensive aspect <=60, ATA 30-50, predicted altitude >=4500 (5s), foe no more than 500 ft above. Guards 7-14 unchanged. Diff from OSP/OSP2: late undamaged offensive-band pursuit substitution, not unconditional press/rd_chase offsets or deck tuning. DSL has no condition-history/sustained-duration node: this is explicitly a late-undamaged orbit PROXY, not proven sustained-ATA detection; commands recheck the band each tick and cease on exit. This limitation must accompany any LEVER2 result.
- Search salt 11385, fresh seeds excluded from all lab/_chk, lab/seeds, prior result rows; paired BASE/candidate cells. BF both sides. R1/R2: each 6 mx12 +6 mx13 +4 sa1 +4 adv_dev +4 rf_dev; stage membership disjoint. R1 max 25 min games. VAL: adv_val8/rf_val8/fin10_bfadv4/b2b_val4/fin10_rf4/mx11x4; GATE: adv_test8/rf_test8/fin9_bfadv4/b2b_test4/fin9_rf4/mx10x4. Held-out stages 87.5% NON-mx; require NON-mx dpts>0 separately. These are held out from CYCLE4 search, not historically unplayed families.
- Every search stage: complete rows; dpts>0, dHP>=0, deck<=BASE, downflips<=upflips, BF L+D strictly lower (PA no-contact strictly lower). Rank eligible arms by points delta, HP delta, name; max2 after R1, max1 thereafter. No promotion from incomplete rows or ties. All-role broad gate: 32 opponents x (neutral/perch/butterfly both sides + b2b four seed-mod cells both sides), 448 pairs; affected role must pass strict stage rule; every role points/HP nonnegative and deck<=BASE; untouched roles exact tag/points/HP/kill/time/WEZ/ATA identity.
- Historical battery_v340d is prohibited by this assignment's archetype-only rule (replay-fitted stand-ins). Registered replacement battery: 40 fresh games, 10 archetypes from adv12_v/rf12_v/fin11_b2b/fin11_rf, neutral/BF/perch-blue/perch-red, require >=117/120. Do not describe this as a pass of the historical training-centre battery.
- Winner copied by disjoint owner into my_agents/_sweep/finals/combo/cycle4final.yaml, agent_name cycle4final; osfinal remains untouched. Final 16 newly generated semantic-unique archetypes (rf6/adv5/b2b5, builder seeds 26112995/96/97), fresh salt11386, 256 pairs/512 games, lexicographic (points, HP margin, kills)>BASE; per-role points/deck nonregression; untouched identity; owner reproduction on known broad controls; merged battery>=117. Failed final is NOT adopted.
- Budget: search+gate <=4 h from chain start; final+merged battery <=90 min; hard stop 14:00 KST. Blocking child process with exact-child tree timeout; no second game job. Toolhelp process inventory refuses launch if another Python process exists outside this supervisor ancestry; exclusive cycle4/cycle3/cycle2 locks; exact CYCLE3 terminal barrier. Status lab/results/cycle4_status.txt; terminal line timestamp + daemon done. Consumed run cannot restart automatically.

CYCLE4 frozen before first game: salt 11385; BASE 5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17; arms {"bf": ["c4bf_press14", "c4bf_press60"], "pa": ["c4pa_cutlow", "c4pa_cuthigh"]}; manifest lab/_chk/cycle4_frozen.json; r1 BF 144 games, PA 72 games; r2 same; VAL 64 BF/32 PA pairs (87.5% non-mx); broad GATE 448 pairs; archetype battery 40 games. All stage opponent paths disjoint; all starts fresh.

## 11-29 02:12 CYCLE4 review note (Claude)
- Verified: arms change only top child 4 (bf) / 15 (pa); 24 children; doctrine identical.
- Correction: the user-authorized battery_v340d exception still stands (user 11-28 "Keep existing battery"). CYCLE4's registered archetype battery stays as registered (no mid-run change); any CYCLE4 winner additionally gets the historical battery_v340d run (lab/r2_tools/battery.py), required >= 117/120, before Claude recommends it.

CYCLE4 bf r1: {"c4bf_press14": {"v": "c4bf_press14", "n": 48, "miss": 0, "nG": 16, "nH": 32, "dG": 0, "dH": 0.09375, "dpts": 0.0625, "dhp": 1.2282986111111243, "up": 6, "dn": 4, "deck_b": 0, "deck_v": 0, "wb": 35, "wv": 37, "same": 11, "F": 0.046875, "ci": [-0.375, 0.5625], "xbase": 0, "xcand": 0, "points_base": 108, "points_cand": 111, "losses": 7, "identical": false, "own_hp_base": 29.615885416666632, "own_hp_cand": 31.781684027777732, "mean_time_base": 53.39704861111111, "mean_time_cand": 48.32447916666666, "ld_base": 13, "ld_cand": 11}, "c4bf_press60": {"v": "c4bf_press60", "n": 48, "miss": 0, "nG": 16, "nH": 32, "dG": 0, "dH": 0.09375, "dpts": 0.0625, "dhp": 0.13888888888889292, "up": 6, "dn": 4, "deck_b": 0, "deck_v": 0, "wb": 35, "wv": 37, "same": 21, "F": 0.046875, "ci": [-0.375, 0.5625], "xbase": 0, "xcand": 0, "points_base": 108, "points_cand": 111, "losses": 7, "identical": false, "own_hp_base": 29.615885416666632, "own_hp_cand": 30.429687499999954, "mean_time_base": 53.39704861111111, "mean_time_cand": 46.05329861111111, "ld_base": 13, "ld_cand": 11}}

CYCLE4 bf r2: {"c4bf_press14": {"v": "c4bf_press14", "n": 48, "miss": 0, "nG": 16, "nH": 32, "dG": -0.1875, "dH": -0.25, "dpts": -0.22916666666666666, "dhp": -3.2291666666666288, "up": 1, "dn": 4, "deck_b": 0, "deck_v": 0, "wb": 39, "wv": 36, "same": 12, "F": -0.21875, "ci": [-0.5833333333333334, 0.0625], "xbase": 0, "xcand": 0, "points_base": 120, "points_cand": 109, "losses": 6, "identical": false, "own_hp_base": 39.4596354166666, "own_hp_cand": 38.02517361111106, "mean_time_base": 48.263020833333336, "mean_time_cand": 49.96753472222222, "ld_base": 9, "ld_cand": 12}, "c4bf_press60": {"v": "c4bf_press60", "n": 48, "miss": 0, "nG": 16, "nH": 32, "dG": -0.1875, "dH": -0.25, "dpts": -0.22916666666666666, "dhp": -3.2291666666666288, "up": 1, "dn": 4, "deck_b": 0, "deck_v": 0, "wb": 39, "wv": 36, "same": 21, "F": -0.21875, "ci": [-0.5833333333333334, 0.0625], "xbase": 0, "xcand": 0, "points_base": 120, "points_cand": 109, "losses": 6, "identical": false, "own_hp_base": 39.4596354166666, "own_hp_cand": 38.02517361111106, "mean_time_base": 48.263020833333336, "mean_time_cand": 46.57847222222222, "ld_base": 9, "ld_cand": 12}}

CYCLE4 no winner; retain read-only osfinal 5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17

## 11-29 02:35 CYCLE5 registration (before any game; Claude assignment)
- Priority A FINAL2: read-only osp7b2 vs osfinal (SHA256 5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17), assert only four approach lead-time changes 0.5->0.3 in children0-3. Generate NOW 16 semantic-unique archetypes (realfam6/bfadv5/b2bfam5; seeds261129101/102/103), reject semantic duplication against all existing archetypes. Salt11387; os1.used_seeds exclusion. Per opponent: neutral and butterfly one seed both sides each, perch two seeds both sides, b2b all four seed-mod cells both sides =256 paired starts /512 games. This explicitly covers both sides of every b2b mod while retaining the requested total budget; differs from osfinal_eval's alternating-side b2b layout.
- A success: b2b candidate points>=base; ALL non-b2b rows identical across tag/points/condition/HP/kill/time/WEZ/ATA. Output pooled/per-role points, W/D/L/X, own HP and HP margin, confidence intervals and identity counts to lab/results/final2_summary.json. Historical battery_v340d rerun ONLY if any non-b2b row differs; authorized exception, within A's 45-minute total game deadline. An incomplete A cannot confirm submission; B still may run after a clean timeout shutdown.
- B after A: use existing immutable c4pa_cutlow/c4pa_cuthigh files exactly, BASE osfinal. Assert only child15 differs; no retuning. Same documented instantaneous late-HP100 offensive-ATA proxy limitation as CYCLE4 (no sustained-history DSL primitive). New salt11388, new frozen stage set; both perch sides, with strict improvement evaluated on attack and exact identity required on defence. Same stage pool counts as CYCLE4: R1/R2 mx12x6/mx13x6/sa1x4/adv_dev4/rf_dev4; VAL adv_val8/rf_val8/fin10_bfadv4/b2b_val4/fin10_rf4/mx11x4; GATE adv_test8/rf_test8/fin9_bfadv4/b2b_test4/fin9_rf4/mx10x4. Within CYCLE5, opponents disjoint across stages; pools historically used, starts fresh. Held-out membership is 87.5% NON-mx; require held-out NON-mx dpts>0 separately.
- Every B stage: complete/error-free paired rows, attack dpts>0, dHP>=0, deck<=BASE, downflips<=upflips, no-contact strictly lower; defence identical. Rank dpts/dHP/name, keep max2 after R1 and max1 thereafter. R1 max25min. All-role broad GATE448 pairs: strict attack criteria, per-role points/HP/deck nonregression, untouched exact identity. Preserve CYCLE4 additional archetype gate battery40 with fresh starts and threshold>=117/120. No partial-row promotion or consumed-run restart.
- GATE winner merged only at child15 into combo/cycle5final.yaml (agent_name cycle5final). Final: 16 additional semantic-unique rf6/adv5/b2b5 (builder seeds261129111/112/113), salt11389,512 games; rank(points,HP margin,kills)>osfinal; all-role points/deck nonregression, untouched identity, known broad full-arm reproduction; historical battery_v340d via battery.py REQUIRED >=117/120 (explicit user exception). osfinal checkpoint never edited. Failed final does not authorize promotion.
- B search+gate<=3h from B start; final+historical battery<=90min, all done by12:00 KST. One blocking game child at a time; exact-child process-tree timeout; process inventory and predecessor terminal/lock barriers. Detached cycle5_chain.ps1 via detach.ps1. Status lab/results/cycle5_status.txt terminal line is timestamp + daemon done.
- C: only during B, read-only aggregation of ALLSCAN/B2BSCAN/osfinal_final/CYCLE2-4. No extra game job and no candidate launch. Report losses by mechanism with explicit exposure/conversion assumptions for points per league game; propose at most one unclosed lever only if estimated EV>=0.02 (estimate, not validated gain).

CYCLE5 inputs frozen before games: lab/_chk/cycle5_frozen.json; FINAL2 256 pairs/512 games salt11387; B fresh salt11388, both perch sides, R1/R2 48 cells each, VAL/GATE 64 cells each, broad 448 cells, archetype battery40. Four lead-time-only lineage differences verified; PA child15 only verified.

CYCLE5 stopped; no incomplete promotion: Traceback (most recent call last):
  File "D:\ai-combat-sdk2\lab\r2_tools\cycle5.py", line 121, in job
    try:code=p.wait(timeout=seconds)
             ~~~~~~^^^^^^^^^^^^^^^^^
  File "C:\Users\user\AppData\Roaming\uv\python\cpython-3.14-windows-x86_64-none\Lib\subprocess.py", line 1279, in wait
    return self._wait(timeout=timeout)
           ~~~~~~~~~~^^^^^^^^^^^^^^^^^
  File "C:\Users\user\AppData\Roaming\uv\python\cpython-3.14-windows-x86_64-none\Lib\subprocess.py", line 1608, in _wait
    raise TimeoutExpired(self.args, timeout)
subprocess.TimeoutExpired: Command '['D:\\ai-combat-sdk2\\.venv\\Scripts\\python.exe', 'lab/league.py', '--cells', 'lab\\_chk\\cycle5_final2.txt', '--out', 'lab\\results\\final2.jsonl', '--workers', '8', '--fast', 'my_agents/_checkpoints/osp7b2.yaml', 'my_agents/_checkpoints/osfinal.yaml']' timed out after 2699.78623 seconds

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "D:\ai-combat-sdk2\lab\r2_tools\cycle5.py", line 217, in run
    try:task_a();task_b()
        ~~~~~~^^
  File "D:\ai-combat-sdk2\lab\r2_tools\cycle5.py", line 149, in task_a
    d,cl=play(cf('final2'),['osp7b2','osfinal'],'final2');groups=defaultdict(list)
         ~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\ai-combat-sdk2\lab\r2_tools\cycle5.py", line 128, in play
    job([os1.PY,'lab/league.py','--cells',f,'--out',str(out),'--workers','8','--fast',*[PATHS[n] for n in names]],label,limit)
    ~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\ai-combat-sdk2\lab\r2_tools\cycle5.py", line 123, in job
    subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],stdout=log,stderr=log,check=True);p.wait();raise TimeoutError('incomplete '+label)
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\user\AppData\Roaming\uv\python\cpython-3.14-windows-x86_64-none\Lib\subprocess.py", line 578, in run
    raise CalledProcessError(retcode, process.args,
                             output=stdout, stderr=stderr)
subprocess.CalledProcessError: Command '['taskkill', '/PID', '16428', '/T', '/F']' returned non-zero exit status 1.


FINAL2 PASS (scored 03:25 by Claude after budget overrun) {"complete": true, "note": "budget 45 min exceeded by ~4 min; orphan child completed 512/512; scored by Claude", "passed": true, "total": {"n": 256, "osp7b2": {"points": 752, "WDLX": {"W": 250, "D": 2, "L": 4, "X": 0}, "hp_margin": 83.66780598958334, "own_hp": 84.21875000000001, "kills": 248, "deck": 0}, "osfinal": {"points": 752, "WDLX": {"W": 250, "D": 2, "L": 4, "X": 0}, "hp_margin": 83.82080078125001, "own_hp": 84.27246093750001, "kills": 248, "deck": 0}, "dpoints": 0, "dHP": 0.1529947916666714, "identical": 168, "point_CI_per_game": [0, 0]}, "roles": {"neutral_duel": {"n": 32, "osp7b2": {"points": 96, "WDLX": {"W": 32, "D": 0, "L": 0, "X": 0}, "hp_margin": 87.32421874999999, "own_hp": 87.32421874999999, "kills": 32, "deck": 0}, "osfinal": {"points": 96, "WDLX": {"W": 32, "D": 0, "L": 0, "X": 0}, "hp_margin": 87.32421874999999, "own_hp": 87.32421874999999, "kills": 32, "deck": 0}, "dpoints": 0, "dHP": 0.0, "identical": 32, "point_CI_per_game": [0, 0]}, "butterfly": {"n": 32, "osp7b2": {"points": 92, "WDLX": {"W": 30, "D": 2, "L": 0, "X": 0}, "hp_margin": 62.84830729166664, "own_hp": 62.84830729166664, "kills": 30, "deck": 0}, "osfinal": {"points": 92, "WDLX": {"W": 30, "D": 2, "L": 0, "X": 0}, "hp_margin": 62.84830729166664, "own_hp": 62.84830729166664, "kills": 30, "deck": 0}, "dpoints": 0, "dHP": 0.0, "identical": 32, "point_CI_per_game": [0, 0]}, "perch attack": {"n": 32, "osp7b2": {"points": 96, "WDLX": {"W": 32, "D": 0, "L": 0, "X": 0}, "hp_margin": 100.0, "own_hp": 100.0, "kills": 32, "deck": 0}, "osfinal": {"points": 96, "WDLX": {"W": 32, "D": 0, "L": 0, "X": 0}, "hp_margin": 100.0, "own_hp": 100.0, "kills": 32, "deck": 0}, "dpoints": 0, "dHP": 0.0, "identical": 32, "point_CI_per_game": [0, 0]}, "perch defence": {"n": 32, "osp7b2": {"points": 96, "WDLX": {"W": 32, "D": 0, "L": 0, "X": 0}, "hp_margin": 98.2975260416667, "own_hp": 98.2975260416667, "kills": 32, "deck": 0}, "osfinal": {"points": 96, "WDLX": {"W": 32, "D": 0, "L": 0, "X": 0}, "hp_margin": 98.2975260416667, "own_hp": 98.2975260416667, "kills": 32, "deck": 0}, "dpoints": 0, "dHP": 0.0, "identical": 32, "point_CI_per_game": [0, 0]}, "back_to_back": {"n": 128, "osp7b2": {"points": 372, "WDLX": {"W": 124, "D": 0, "L": 4, "X": 0}, "hp_margin": 80.21809895833336, "own_hp": 81.31998697916669, "kills": 122, "deck": 0}, "osfinal": {"points": 372, "WDLX": {"W": 124, "D": 0, "L": 4, "X": 0}, "hp_margin": 80.52408854166669, "own_hp": 81.42740885416669, "kills": 122, "deck": 0}, "dpoints": 0, "dHP": 0.3059895833333286, "identical": 40, "point_CI_per_game": [0, 0]}}, "checks": {"non_b2b_identity": true, "b2b_points": true}, "battery": null}

## 11-29 03:26 CYCLE5 deviation disclosure (Claude)
- FINAL2 exceeded its 45-min budget (485/512 at 03:20); cycle5.py timeout taskkill failed (access denied) and the chain stopped before B. The orphaned league child finished 512/512 at 03:24, 0 errors. Claude scored the complete panel with cycle5's own rule (lab/r2_tools/cycle5_resume.py a): PASS, non-b2b 128/128 identical, b2b 124-0-4 both, dpts 0, dHP +0.31. osfinal >= osp7b2 confirmed.
- Task B launched unchanged by Claude (cycle5_resume.py b -> cycle5.task_b, chain380), same frozen inputs / rules / deadlines.

CYCLE5 PA r1 {"c4pa_cutlow": {"v": "c4pa_cutlow", "n": 24, "miss": 0, "nG": 8, "nH": 16, "dG": 0, "dH": 0, "dpts": 0, "dhp": 0.507812500000003, "up": 0, "dn": 0, "deck_b": 0, "deck_v": 0, "wb": 22, "wv": 22, "same": 21, "F": 0.0, "ci": [0, 0], "xbase": 0, "xcand": 0, "points_base": 66, "points_cand": 66, "losses": 0, "identical": false, "own_hp_base": 89.19270833333333, "own_hp_cand": 89.19270833333333, "mean_time_base": 138.06354166666668, "mean_time_cand": 138.06666666666666, "ld_base": 2, "ld_cand": 2}, "c4pa_cuthigh": {"v": "c4pa_cuthigh", "n": 24, "miss": 0, "nG": 8, "nH": 16, "dG": 0, "dH": 0, "dpts": 0, "dhp": 1.1458333333332937, "up": 0, "dn": 0, "deck_b": 0, "deck_v": 0, "wb": 22, "wv": 22, "same": 21, "F": 0.0, "ci": [0, 0], "xbase": 0, "xcand": 0, "points_base": 66, "points_cand": 66, "losses": 0, "identical": false, "own_hp_base": 89.19270833333333, "own_hp_cand": 89.19270833333333, "mean_time_base": 138.06354166666668, "mean_time_cand": 133.77118055555556, "ld_base": 2, "ld_cand": 2}} eligible {"c4pa_cutlow": false, "c4pa_cuthigh": false}

## 11-29 03:58 CYCLE5 B closed + OSF registration (Claude; Codex limited to 07:00; before any OSF game)
- CYCLE5 B PA r1 (03:47): c4pa_cutlow / cuthigh points 66 -> 66, BASE X 0 in pool, rejected r1. Perch orbit lever closed. Codex Task C not delivered (usage limit).
- OSF = OSN method (lab/r2_tools/osf.py, near-copy of osn.py) on osfinal top child 4 (bfly_mode), the ALLSCAN top loss cluster. 10 one-parameter variants, none repeating the 11-23 OS1 BF list: f01 bf_turnin aim -1500 -> -750; f02 bf_turnin g_full_ata 20 -> 35; f03 gun_track envelope range 3000 -> 3500; f04 gun_track track ATA 30 -> 20 (first f04 track_rng 3500 rejected by the DSL range [1000, 3000] at build, before any game); f05 ho_reg2 g_full_ata 20 -> 35; f06 ho_reg2 closing 600 -> 400; f07 reverse_in commit 8 -> 4 s; f08 one_circle_slow min speed 230 -> 260; f09 press_always g_full_ata 20 -> 35; f10 approach_lead5 HCA 120 -> 140. Ownership verified: only child 4 differs, doctrine identical.
- Cells salt 11390 fresh, 2 seeds / opp, side alternating: r1 G mx12+mx13 x16, H sa1+adv12_v x16 (64); r2 same pools, disjoint opps (64); VAL held-out NON-mx G fin11_bfadv+fin10_bfadv+bf12_v x24, H adv11_v+mx11 x16 (80).
- Rules = OSN: r1 top 3 F > 0 and deck <= base + 1; r2 (cum.) F >= +0.05, dG >= -0.02, dHP >= 0, deck <= base + 1, flips- <= flips+, top 2; VAL F > 0, dG >= -0.02, dHP >= 0, deck <= base, flips- <= flips+ + 1. A VAL winner then needs (registered before its games): non-bf identity, battery_v340d >= 117, all-role broad panel, final on 16 NEW archetypes. Else osfinal stays.

## 11-29 05:00 OSF result + OSG registration (Claude; before any OSG game)
- OSF (04:51): r1 survivors f01 (+0.453) / f04 (+0.047); r2 f01 F +0.422 [+0.17, +0.66], W 99 -> 120, flips +28/-7, dHP +9.1; VAL f01 F +0.266, dpts +0.188, W 69 -> 74, but dG -0.125 < -0.02 => VAL FAIL, no winner, osfinal stays. Per family (r1+r2+val): mx12/mx13/mx11 +0.57..+1.22 pts/game, dHP +21..+28; non-mx (sa1, adv11/12, bf12, fin10/11_bfadv) about -0.14 pts/game, dHP -4..-24. f01 = lineage-mirror specialist; adoption would need > ~13 % mx-like bf opponents in the league (unknown) -> not adopted.
- Playback of osfinal vs real The_Chase / LOVEATTACK bf paths reproduces real exactly; f01 playback diverges at 3.2 s and the recorded foe then aims at our old path -> not evidence (discarded).
- OSG (lab/r2_tools/osg.py = osf.py method, salt 11391): hypothesis = arriving higher breaks the symmetric race vs lineage mirrors; a smaller / other shift may keep part of the mx gain at zero non-mx cost. Variants bf_turnin aim -1500 -> g01 -1250, g02 -1000, g03 -750 (f01 re-test, new seeds), g04 -500, g05 -2000. G = NON-mx protected group (sa1 + adv12_v + bf12_v x16 in r1/r2; VAL bf11_v + bf10_v + fin9_bfadv + adv10_v x32), H = mx (mx12 + mx13 x16; VAL mx9 + mx10 x16). Same OSN rules, so r2 and VAL both require non-mx dG >= -0.02 and dHP >= 0. VAL winner then needs a registered gate (non-bf identity, battery_v340d >= 117, broad panel, new-opponent final) before adoption.

## 11-29 06:00 OSG result + OSH registration (Claude; diagnostic only)
- OSG (05:54): r1/r2 g04 (-500) F +0.797, W 85 -> 121; g03 (-750) +0.703; VAL g03 F +0.352 dpts +0.198 but dG -0.109, g04 dG -0.250 => VAL FAIL, no winner, osfinal stays.
- Pooled turn-in aim shift: vs mx (lineage mutants) -750: +0.92 [0.63, 1.24] (OSF) / +1.13 [0.75, 1.50] (OSG) pts/game, dHP +25; vs non-mx -0.138 [-0.32, +0.05] (OSF) / +0.008 [-0.17, +0.16] (OSG), dHP -2.8..-9.5. -500 similar (mx +1.28, non-mx -0.06, dHP -5.1).
- OSH (lab/r2_tools/osh.py, NO selection, informs the user decision only): osgg03 / osgg04 vs osfinal, butterfly, 24 NON-mx pools (bf4-9_v, adv4-9_v, fin2-7_bfadv, fin3/5_rf, fin3/5_rl, fin3/5_tt) x 4 opps, 1 fresh seed each (salt 11392), side alternating = 96 cells / 288 games. Report non-mx dpts with CI, dHP, flips, deck.

## 11-29 06:30 OSH result + OSI registration (Claude; before any OSI game)
- OSH (06:21, diagnostic): vs 24 broad NON-mx bf pools, 96 cells: g03 (-750) dpts -0.062 [-0.25, +0.13], dHP -5.3, flips +4/-6; g04 (-500) -0.094 [-0.34, +0.16], dHP -4.2, flips +7/-10; deck 0 -> 0. Pooled non-mx cost of -750 over OSF+OSG+OSH (340 games) about -0.06 pts/game, dHP about -5; mx gain about +1.0 pts/game. Unconditional turn-in shift CLOSED (needs > 6 % lineage-like league share, unknowable).
- OSI (lab/r2_tools/osi.py, osg method, salt 11393) H6: a lineage mirror stays co-altitude through the turn-in, other foes separate vertically. Insert a guarded copy of bf_turnin (mirror_turnin) before it: elapsed >= 2 s AND NOT foe_above band AND NOT foe_below band, else untouched -1500. h01 band 300 aim -750; h02 band 500 aim -750; h03 band 300 aim -500. Only child 4 differs (verified).
- Cells: r1/r2 G NON-mx (sa1 + adv12_v + bf12_v x16), H mx12 + mx13 x16; VAL G NON-mx unused by OSF/OSG/OSH (bf_new1-3 + bf_hard5 + adv_test x32), H mx7 + mx8 x16. Same OSN rules (non-mx dG >= -0.02 and dHP >= 0 in r2 and VAL). A VAL winner gets a registered gate (broad all-role panel, battery_v340d >= 117, final on 16 NEW archetypes) before any adoption.

## 11-29 CYCLE6 conditional OSI GATE / FINAL registration (before any gate game)
- Tool lab/r2_tools/osi_gate.py; ONE detached waiting chain. Mandatory barrier: osi_status.txt contains a daemon done marker AND exact predecessor PID17732 is gone. No game before both. If osi_winner.txt is none, record no OSI winner and exit; final status line literally daemon done. No re-run of consumed OSI or earlier stages. Checkpoints remain read-only; no commits.
- Copy only the named, fully validated OSI winner to my_agents/_sweep/finals/combo/osfbf.yaml, agent_name osfbf. Assert parsed tree differs from winner only in agent_name; vs osfinal SHA2565bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17 only top child4 differs, same top-child count and doctrine. Validate complete VAL rows against OSI's registered rule; freeze winner, candidate and completed source evidence before games.
- GATE salt11395: 32 NEW non-mx semantic-unique opponents, mk_realfam12/mk_bfadv10/mk_b2bfam10, builder seeds261129121/122/123. Neutral/perch/butterfly each both sides; b2b each of four seed-mod cells both sides. 448 paired starts /896 games. Fresh starts excluded by os1.used_seeds. All non-butterfly rows exact tag/points/condition/HP/kill/time/WEZ/ATA identity; butterfly dpts>=0, dHP>=-1, deck<=BASE. Then historical battery_v340d via battery.py (explicit user-authorized exception), complete40 rows/provenance, >=117/120. Broad failure stops without battery/final; no other game job.
- FINAL salt11394: 16 additional NEW semantic-unique archetypes (rf6/adv5/b2b5, builder seeds261129131/132/133). Same balanced final_cells layout as osfinal_eval: 64 cells per scenario, perch32 each side, neutral/bf/b2b alternating sides across four seeds per opponent, every b2b seed-mod cell represented. 256 pairs/512 games; NOT FINAL2's b2b-heavy allocation. Require total points osfbf>osfinal; all non-bf rows identical; BF deck<=BASE. Report pooled/BF mean dpts + opponent-bootstrap95%CI, dHP, W/D/L/X and role detail. No point tie promotion.
- Freeze source/tool/environment/cell/opponent/battery/candidate SHA256 manifests. All48 gate+final opponents semantic-unique against each other and all existing archetypes. Opponent membership and cells fixed before first gate game; final never used for selection. Gate game budget<=75min including battery; final<=60min; child timeouts use entire remaining stage budget. Eight workers, one blocking game job. Whole chain deadline11:30, stop launches/running stages by11:25 reserving cleanup. Do not begin a winner's gate if full75+60min budgets cannot fit before11:25.
- Timeout fix: taskkill check=False, verify child exit; track exact descendants throughout. Already-exited child does not crash cleanup. Surviving descendants block all subsequent jobs; no kill of predecessor or unrelated job. Exclusive supervisor lock and no-other-Python barrier before games. Status lab/results/osi_gate_status.txt; final exact daemon done line.
- Task2 is read-only analysis only: lab/results/cycle6_taskC.md. No proposed lever registered or launched.

CYCLE6 OSI gate inputs frozen BEFORE games: lab/_chk/osi_gate_frozen.json; 32 NEW non-mx gate archetypes/448 pairs/896 games; independent16 NEW final archetypes/256 pairs/512 games; salts gate11395/final11394; waiting for OSI terminal marker AND PID17732 gone.

CYCLE6 completion 11-29 07:10: detached gate chain PID8152 observed OSI daemon done and PID17732 absent; osi_winner.txt=none. Exited without any game or osfbf candidate creation; osi_gate_status.txt last line is exactly daemon done. OSI VAL non-mx dG=-0.109 failed its -0.02 floor. BASE SHA256 remains5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17. Task2 saved lab/results/cycle6_taskC.md: top diagnostic cluster BF mx12/mx13 12L+11D, conditional league loss ceiling0.1726; no additional unclosed lever with defensible EV>=0.02 proposed. Barrier, descendant isolation, already-exited/nonzero-taskkill cleanup, frozen hashes/environment and cell counts checked; no game test required or run.

## 11-29 osfinal chosen
07:12 osfinal chosen for upload (user). Upload my_agents/_checkpoints/osfinal.yaml, agent_name osfinal. Fallback osp7b2.

## CYCLE7 / OSC registration — 2026-11-29, before any OSC game
H7: high-fast b2b cell0 turn-down retuning, motivated by B2BSCAN/OSB2 evidence; no replay fitting.
Read-only BASE my_agents/_checkpoints/osfinal.yaml SHA256 5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17. Only child0 changes; children1-23/doctrine/full remaining tree asserted identical.
Variants c01 aim -2000; c02 -1500; c03 -3000; c04 g_full_ata_deg35; c05 nose_far ATA60; c06 elapsed cutoff15s. All modify b2b_turn_down, one scalar each.
SALT11400, used_seeds exclusion, rejection draw seed%4==0, two seeds/opponent, alternating side. r1/r2 disjoint opponents.
r1/r2 G24 from rf4_v+fin2_b2b+fin4_b2b; H16 mx4. VAL held-out pools G32 rf5_v+fin6_b2b+adv2_val; H16 hh1+hh2. Whole pools verified unused by OSB/OSB2/B2BSCAN/OSF-OSI cell files, including osh.txt.
r1 80cells x7 arms=560games: top3 F>0, deckL<=base+1. r2 cumulative 160cells, at most320 new games: top2 F>=.05,dG>=-.02,dHP>=0,deckL<=base+1,flips-<=flips+. Every round must be complete/error-free.
VAL 96cells, at most288games: no missing,F>0,dG>=-.02,dHP>=0,deckL<=base,flips-<=flips++1; winner best F (os1 rank tie-break dHP/name).
Only VAL winner creates combo/oscf.yaml; exact winner tree except agent_name. GATE new32 archetypes osc_gate_rf/adv/b2b (12/10/10; builder seeds261129141/142/143): b2b4cells both sides=256pairs, cells1-3 exact tag/points/both HP/kill/time identity, cell0 dpts>=0,dHP>=-1,deck<=base. Other-scenario identity:16 archetypes, one seed/scenario, neutral/perch/butterfly both sides=96pairs (neutral both sides adds coverage). battery_v340d authorized exception >=117/120 with provenance/error/completeness checks.
FINAL conditional on gate PASS: osc_final_rf/adv/b2b new16 semantic-unique archetypes (6/5/5; builder seeds261129151/152/153), salt11401, eight fresh cell0 seeds/opponent x both sides=256pairs/512games. PROMOTE evidence only if points strictly greater,dHP>=0,deck<=base; report opponent-cluster dpts CI,dHP,W/D/L/X,mean win time. Checkpoints never written.
One detached osc_chain.ps1 via detach.ps1, eight workers, exclusive lock/consumed-run guard; no concurrent game jobs. Launch by12:30 KST; VAL must start before14:30, search end15:15; gate/final end17:30. Stop children60seconds before deadlines for cleanup; taskkill check=False, verify descendants exited, never proceed after incomplete job. r1 throughput logs projected stage ETAs; child jobs receive remaining stage budget (no aggressive per-job timeout). Status lab/results/osc_status.txt ends exact line daemon done.
Frozen hashes/cells/opponents/environment: lab/_chk/osc_frozen.json; candidate manifest my_agents/_sweep/finals/osc/MANIFEST.json. No commits/uploads.

CYCLE7 prelaunch validation: four no-game unittest checks PASS (selection boundaries, ownership, timeout child-exit race, seed rejection); frozen hashes/environment, counts 80/80/96/256/96/256, prior-cell seed exclusion, r1/r2 opponent disjointness, 48 new semantic-unique gate/final archetypes PASS. No other Python job in Toolhelp32 snapshot; tasklist access denied in this environment.

CYCLE7 r1
oscc06  n   80 (G  48 H  32) F +0.557  dG +0.083 dH +1.031  dpts +0.463 opp-CI [+0.150,+0.812] dHP  +12.2  W 59 -> 72 flips +15/-2 deckL 0 -> 0 same 4 miss 0  KEEP
oscc05  n   80 (G  48 H  32) F +0.234  dG +0.000 dH +0.469  dpts +0.188 opp-CI [+0.000,+0.375] dHP   +0.5  W 59 -> 64 flips +6/-1 deckL 0 -> 0 same 5 miss 0  KEEP
oscc03  n   80 (G  48 H  32) F +0.141  dG -0.125 dH +0.406  dpts +0.087 opp-CI [-0.150,+0.338] dHP   -2.1  W 59 -> 61 flips +7/-5 deckL 0 -> 0 same 0 miss 0  KEEP
oscc02  n   80 (G  48 H  32) F -0.042  dG +0.042 dH -0.125  dpts -0.025 opp-CI [-0.263,+0.200] dHP   -0.2  W 59 -> 58 flips +7/-8 deckL 0 -> 0 same 0 miss 0  
oscc01  n   80 (G  48 H  32) F -0.094  dG +0.000 dH -0.188  dpts -0.075 opp-CI [-0.300,+0.113] dHP   -3.8  W 59 -> 57 flips +3/-5 deckL 0 -> 0 same 0 miss 0  
oscc04  n   80 (G  48 H  32) F -0.505  dG -0.167 dH -0.844  dpts -0.438 opp-CI [-0.713,-0.200] dHP   -8.5  W 59 -> 48 flips +0/-11 deckL 0 -> 1 same 29 miss 0  
survivors: oscc06 oscc05 oscc03

CYCLE7 r2
oscc06  n  160 (G  96 H  64) F +0.492  dG +0.094 dH +0.891  dpts +0.412 opp-CI [+0.181,+0.662] dHP  +11.2  W 123 -> 146 flips +28/-5 deckL 0 -> 0 same 7 miss 0  KEEP
oscc05  n  160 (G  96 H  64) F +0.156  dG -0.062 dH +0.375  dpts +0.113 opp-CI [-0.037,+0.263] dHP   +0.9  W 123 -> 129 flips +11/-5 deckL 0 -> 0 same 10 miss 0  
oscc03  n  160 (G  96 H  64) F +0.034  dG -0.229 dH +0.297  dpts -0.019 opp-CI [-0.194,+0.163] dHP   -0.7  W 123 -> 122 flips +11/-12 deckL 0 -> 0 same 0 miss 0  
survivors: oscc06

CYCLE7 val
oscc06  n   96 (G  64 H  32) F +0.023  dG +0.047 dH +0.000  dpts +0.031 opp-CI [-0.188,+0.250] dHP   -5.8  W 92 -> 93 flips +4/-3 deckL 0 -> 0 same 0 miss 0  
survivors: none

CYCLE7 no winner; retain osfinal

## 11-29 16:06 CYCLE7 OSC result (Claude review)
- Chain ended 13:10, 1072 rows, 0 errors. r1+r2 survivor oscc06 (b2b_turn_down elapsed cutoff 30 -> 15 s): F +0.492 [+0.18, +0.66], dHP +11.2. VAL FAIL: F +0.023, dpts +0.031 [-0.19, +0.25], dHP -5.8 (< 0), W 92 -> 93. Search gain did not hold out-of-sample; cell-0 line CLOSED. No gate/final run. FINAL BUILD = osfinal (sha256 5bbb2986), fallback osp7b2. Search stopped; 16:06 is past the 12:00 new-search cutoff.

## CYCLE10 / OSD registration - 2026-11-29 before games
User-approved final push overrides earlier new-search cutoff. H8: low b2b/perch-defence pursuit loses aim time to deck recovery.
BASE osfinal SHA256 5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17 read-only. Only children0-3 and6; all other children/doctrine identical. deck_stab unchanged.
d01 recover_hard_deck_lo aim1500->800; d02 recover_hard_deck aim4000->2500; d03 deck_guard commit3->1.5; d04 primary trigger floor1500/lookahead5->1200/4; d05 d01+d03. Same edits in all five owned children.
SALT11420 fresh against all previous cell seeds/results. r1/r2 G24 from rf6_v/fin7_rf/fin7_b2b; H16 a25/a26/a27/a28. Disjoint opponents. VAL held-out G32 rf8_v/fin10_rf/fin9_b2b; H16 a13/a14/a15/a16. Full pools excluded against OSC/OSI/OSB2 cell files. Each opponent two seeds; half opponents b2b (all four energy cells evenly, both sides), half perch defence (red).
r1 80cells*6arms=480games: top3 F>0,deck<=base. r2 cumulative160cells,<=320new games: top1 F>=.05,dG>=-.02,dHP>=0,deck<=base,flips-<=flips+. VAL96cells*2arms=192games: complete,F>0,dG>=-.02,dHP>=0,deck<=base,flips-<=flips++1. F=(dG+dH)/2; HP is mean HP margin; opponent-bootstrap CI diagnostic.
VAL winner only -> combo/osdf.yaml, agent_name osdf; exact winner except name; owned-child assertion. GATE new32 osd_gate_rf/adv/b2b (12/10/10, seeds261129201/202/203), b2b4cells both sides plus pd red =288pairs; separately aggregate b2b and pd must dpts>=0,dHP>=-1,deck<=base. Identity neutral/bf both sides and pa blue for all32 =160pairs; exact gameplay signature. battery_v340d user-authorized exception40games >=117/120 with provenance/completeness.
FINAL only after GATE PASS: new16 semantic-unique osd_final_rf/adv/b2b (6/5/5,seeds261129211/212/213), salt11421,256pairs/512games. Each scenario64pairs, b2b all4 cells, sides balanced; perch32pa+32pd. PROMOTE eligible only points strictly greater,dHP>=0,deck<=base. Report dpts opponent-CI,dHP,W/D/L/X,mean win time. Checkpoint untouched.
Launch<17:00; VAL start<19:00 or no winner; search end19:30; all games end21:30 KST. Stop jobs60s early for cleanup. One job/eight workers, exclusive lock, frozen hashes/environment, complete stages only; taskkill check=False and verify descendants gone. Child budgets scale from measured throughput, capped by absolute deadlines. Detached osd_chain.ps1; status lab/results/osd_status.txt ends exact daemon done. No commits/uploads.
Frozen: lab/_chk/osd_frozen.json; manifest my_agents/_sweep/finals/osd/MANIFEST.json.


CYCLE10 prelaunch: four no-game tests PASS; exact scalar diffs 5/5/5/10/10 plus name; immutable base/hash/environment PASS; all prior cell seeds excluded (including small seeds); r1/r2/VAL paths and semantic signatures disjoint; layouts80/80/96/288/160/256 verified; no other Python job. No games before registration line5118.

CYCLE10 r1
osdd02  n   80 (G  48 H  32) F +0.141  dG +0.000 dH +0.281  dpts +0.113 opp-CI [-0.037,+0.300] dHP   +4.7  W 68 -> 71 flips +4/-1 deckL 0 -> 3 same 49 miss 0  
osdd04  n   80 (G  48 H  32) F +0.047  dG +0.000 dH +0.094  dpts +0.037 opp-CI [-0.150,+0.225] dHP   -1.2  W 68 -> 69 flips +4/-3 deckL 0 -> 7 same 46 miss 0  
osdd05  n   80 (G  48 H  32) F -0.094  dG +0.000 dH -0.188  dpts -0.075 opp-CI [-0.225,+0.075] dHP   -5.1  W 68 -> 66 flips +1/-3 deckL 0 -> 2 same 40 miss 0  
osdd01  n   80 (G  48 H  32) F -0.094  dG +0.000 dH -0.188  dpts -0.075 opp-CI [-0.300,+0.113] dHP   -6.4  W 68 -> 66 flips +2/-4 deckL 0 -> 2 same 40 miss 0  
osdd03  n   80 (G  48 H  32) F -0.094  dG +0.000 dH -0.188  dpts -0.075 opp-CI [-0.225,+0.075] dHP   -7.0  W 68 -> 66 flips +1/-3 deckL 0 -> 2 same 45 miss 0  
survivors: none

CYCLE10 no winner; retain osfinal

## 11-29 17:05 CYCLE10 OSD result (Claude review)
- r1 (480 games, 0 errors): every deck-guard softening adds hard-deck crashes (deckL 0 -> 2..7); best osdd02 dpts +0.113 [-0.04, +0.30] but deckL 0 -> 3. No survivor; b2b/pd deck-guard line CLOSED: current guard strength is what prevents crashes. osfinal stays final.

## 11-29 Apex baseline diagnostic (Codex; before games)
Current user-requested vulnerability search. Read-only osfinal SHA256 5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17; env c7f2f552dbe1c590. Baseline only, not candidate promotion evidence. Previously generated but unplayed osd_final rf6/adv5/b2b5 opponents are now development data, no longer eligible as an untouched holdout; these are generic family variants, not independent real teams. 224 games: per opponent one unseen seed in neutral, butterfly and perch with both sides, and four unseen back-to-back seeds covering all energy cells with both sides. Fresh seeds excluded against the prior lab cell/row scan; paired sides are correlated. Salt 2611292201. Frozen cells SHA256 64e0fa80c72c9b7fd38fad80fda7d88fe012fafbb44c5bf806a2b6e9f6fcc821, manifest and opponent hashes lab/_chk/apex_diag_nov29.json. Single league job, eight workers; no checkpoint changes. Report complete/error-free fresh rows only, role-specific W/D/L/X, HP, kill timing and deck losses; use results to prioritize diagnosis, never claim a validated improvement from this panel.

## 11-29 Recent scrim trajectory-consistency diagnostic (before playback)
After the 224-game baseline diagnostic fully completes and its workers exit, run one playback batch, four workers, osfinal read-only against recorded foe trajectories for the four 29 November Wild Turkey back-to-back replays listed in lab/_chk/apex_recent_identity_files.txt (SHA256 a801ad5cf857f806c9bd4f2c6cee04a8d7d148dc9cad1eaec4cc0db18a999db4; source hashes in lab/results/apex_recent_scrims_nov29_manifest.json). Duration 40s. Existing playback divergence threshold is >50 ft altitude or >3 kt speed on common 0.1 s grid. A matching path is consistency over a limited interval, not proof of YAML identity or a valid score comparison; a divergent path makes the affected post-divergence replay comparison unreliable. No candidate or opponent model training. Do not start until the active league job is fully finished; no promotion from playback.

## 11-29 Apex diagnostic traces (before games)
Reproduce two existing development-panel butterfly cells with ACMI on the verified current environment and immutable osfinal: adv_03, seed 4054176715, blue (loss); adv_02, seed 1592420808, blue (win 16.9 HP). One game job at a time. Require trace result/HP/time to agree with recorded fast rows before interpreting. Inspect own action/geometry and damage around first/second passes, using loss and fragile win, solely to form a generic falsifiable hypothesis; these traces and opponents are development data, not validation. No checkpoint edit or opponent distillation.

## 11-29 damaged-pass avoidance: preregistration before any candidate game
Hypothesis: low-health, poorly aligned head-on approaches after 20 s expose the agent to a second lethal damage burst; extension may avoid that exchange. Arm survive50 changes only butterfly child4: after gun/safety and prior tactics, before ho_reg2, while own HP<50, elapsed>=20s, HCA>=120, foe threat aspect>=150, own ATA>8, range 3000-6500 ft, execute existing extend with +1000ft aim; conditions are reevaluated each tick. It does not infer enemy HP. One arm, immutable osfinal base SHA256 5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17, candidate SHA256 2b4a99deda4d4e9ffb963049aa4cd410694698a7d525d253b41fe09de02f3bea. Novelty: BFR addressed first-pass turn-in; CYCLE4 press60 grafted neutral pursuit; BFHS/GSB and P2 modified tracking/control/dive law, not a conditional low-HP extension. This is a risky general hypothesis, not a claimed fix of any named opponent or replay.
Fresh seeds salt2611292202; frozen all candidates/opponents/cells/environment lab/_chk/apex_survival_frozen.json. Previously generated osd_gate, osc_gate and osc_final archetypes were reserved for searches with no winner; accessible result JSONLs contain no rows for them. Now their explicitly listed dev/val/gate/final memberships are consumed for this experiment. Opponents within and across stages disjoint, same seed both sides. Dev and VAL each 16 opponents (6 rf/5 adv/5 b2b), 32 paired BF cells, independent seeds and disjoint opponents. Stage must be complete, error-free, current provenance; BF points strictly improve, HP margin nonnegative, no individual paired cell point loss and no extra safety failure. If DEV fails stop; no VAL. If VAL fails stop; no GATE.
Conditional GATE: 32 distinct opponents x neutral/butterfly/perch with both sides plus all 4 b2b cells both sides =448 paired cells. BF points strictly improve and HP margin nonnegative; zero paired-cell point regressions or extra deck/stall/disqualification failures; every non-BF cell identical on tag, points, condition, both HP, kill, time, WEZ and ATA. Historical battery_v340d is the explicitly user-authorized replay-stand-in exception, complete fresh 40 games, >=117/120. Conditional FINAL: 16 distinct semantic-unique opponents, same 14 cells/opponent =224 paired cells, fresh starts. Require strictly positive points, nonnegative HP margin, no point downflip in any paired cell, no extra safety failure and unchanged-role identity; report opponent-cluster point CI and require its lower bound >0 to claim a statistically supported gain. If any stage is incomplete, fails or has errors, retain osfinal; no automatic promotion or mutation of checkpoint. One game job at a time, eight workers; only complete rows scored. Control starts both sides are correlated and these generic families cannot establish true field prevalence.

Damaged-pass avoidance DEV verdict: REJECT (64/64 rows, 0 error rows, manifest/provenance checks pass). osfinal 30-0-2, 90 points, mean own HP65.83 and HP margin62.64, 30 kills, mean win time67.98s; survive50 27-0-5, 81 points, own HP62.67 and margin54.68, 26 kills, mean win time87.82s. Mean margin delta -7.96; 2 L->W versus 5 W->L, no new safety failures. Both L->W are sides of one opponent/seed; five downflips include mirrored cases. This idea is closed as registered; no VAL/GATE/final or checkpoint change.

Damage-avoidance follow-up diagnostic (before trace games): reproduce both arms on two known DEV cells, adv_02 seed4012777945 blue (L->W) and rf_01 seed3437736387 blue (W->L), using trace1 with ACMI, exactly one trace game at a time. Verify outcomes/HP/time against the saved rows and inspect what precedes the action; this is descriptive development evidence only and cannot reopen or validate the rejected arm.

Rejected-arm trace extension (before games): reproduce survive50 on the other three unique-side downflip cells rf_04 seed112288796 blue and bb_01 seed2517181353 both sides. One game at a time, verify terminal result/HP/time vs DEV rows. Together with the existing rf_01 and adv_02 traces this examines trigger-time geometry; post-hoc diagnosis only, no change to rejection and no validation claim.

## 11-29 survive45 refinement, registered before any candidate game
Post-hoc trigger diagnosis of rejected survive50: observed first-trigger own ATA was 49.4 degrees in one saved gain, versus 23.3, 13.0, 40.6 and 39.3 degrees in four traced downflips. This small selected sample does not establish a reliable cutoff; it motivates screening a more restrictive guard on new opponents. New arm survive45 is exactly survive50 except its low-health avoidance requires ATA>45 rather than >8 (and agent_name). No other code or action changes; prior survive50 remains rejected. Candidate SHA256 91989e63f592d2a81a1c39a93074ce6926f5e4e2b5c79d9a8e7459d001214a5a, BASE unchanged; frozen manifest lab/_chk/apex_survive45_frozen.json. This is a refinement of that failed mechanism, not a new independent effect.
DEV consumes the original unplayed apex_survival_val cells as development: 16 previously unplayed distinct generic opponents, 32 paired BF starts, both sides, fresh previously frozen seeds. Strict rule: all64 rows complete and error-free, dpoints>0, dHP>=0, no paired-cell points regression, no new deck/stall/disqualification failure. Otherwise reject and do not play gate/final. These opponents cannot be used as held out in future.
Conditional GATE uses unchanged frozen apex_survival_gate 448 paired starts (32 separate opponents; all four scenarios, both sides and all four b2b cells), with the same role, identity, no paired regression and safety rules registered above; historical battery exception >=117/120 and full provenance. Conditional FINAL uses unchanged apex_survival_final 224 paired starts (16 further opponents, all scenarios and both sides), same strict final criteria and opponent-cluster CI lower>0 for statistical support. Original frozen cells never used for survive50 because it failed DEV. Stage sets are disjoint. No partial-row promotion; checkpoints read-only; one game job/eight workers.

Apex baseline diagnostic complete: 224/224 fresh current-provenance rows, 0 error rows, unchanged frozen hashes. Neutral32-0-0, BF29-0-3, perch attack15-0-1, defence16-0-0, b2b124-0-4; 0 safety nonwins. BF eight wins at <=25 HP; b2b losses comprise two mirrored opponent/seed pairs. Details lab/results/apex_diag_nov29_summary.json. Two ACMI traces reproduce fast rows (adv_03 BF loss and adv_02 fragile win). Real-scrim playback: three of four Wild Turkey files had strictly increasing timestamps and altitude/speed stayed within playback tolerances until recorded end or 40s. Fourth has duplicate final timestamp and numerical warnings; exclude it. These are not proof of submitted YAML identity or candidate superiority.

survive45 DEV verdict: REJECT (64/64 fresh rows, 0 errors, frozen provenance verified). osfinal 27-1-4, 82 points, mean own HP52.95, margin49.29, 26 kills, mean win time74.95s; survive45 26-1-5, 79 points, own HP52.39, margin47.67, 25 kills, mean win time75.46s. Upflips0/downflips1, no new safety failures. Failed strict dpoints/HP/per-cell rule; gate, final and battery not run. Retain osfinal; report lab/results/apex_push_nov29_report.md.

## 11-29 perch-attack loss and win trace diagnosis (before games)
Reproduce two completed development-panel cells with ACMI, one blocking game at a time: osfinal blue perch_offense versus osd_final_adv/adv_01 seed2364219216 (loss, foe 3.3 HP) and adv_04 seed3238625267 (win, 100 HP). Environment c7f2f552dbe1c590, BASE osfinal SHA256 5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17. Verify outcome/HP/time against saved rows before reading trace. Development diagnosis only; no replay-fitted opponent, no candidate or promotion.

Perch trace diagnosis result: both reproduce saved outcomes and HP/time. In the loss, initial offensive contact dealt 65.4 HP, but the opponent survived; the next head-on gun-range entry had ATA 17.2 degrees versus foe 1.8, with 71.6 HP lost and no damage dealt in that pass. This is one development case and does not establish a safe general adjustment. In the comparison win, 100 HP was retained and the kill came after 72s; geometries differ. Trace hashes and results are diagnostic only.

Replay timestamp repair: existing playback.parse included duplicate positions at the same final timestamp, making numpy.gradient produce nonfinite velocity. Change parser to retain first sample at equal timestamps, reject backwards timestamps, and keep all track arrays aligned. Verify with the affected real recording, then repeat its single 40s baseline playback after registering here. This is recorded-opponent diagnostic only, not candidate validation or proof of submitted YAML identity.

Replay timestamp repair verified: all four Wild Turkey tracks now have strictly increasing timestamps, aligned samples and finite position gradients; playback.py compiles. Replayed formerly excluded s24742827 after the repair: first altitude/speed divergence at 22.0s; no numpy numerical warnings. Candidate open-loop result W 23.1 HP versus recorded real loss is not a valid counterfactual, because paths already diverged and foe path is fixed; no inference of submitted YAML identity or strength. Other three earlier consistency results remain limited to altitude/speed.

## 11-29 perch pursuit energy screen (before candidate games)
Hypothesis: when a climbing foe draws a low-speed pursuer into an extended vertical chase, reducing burst pull while retaining rundown may preserve enough energy for the next engagement. The triggering diagnostic was one loss and is not proof; this is an independent development test. Arm energy05 modifies only child15 rd_gun: when all original conditions hold and own speed<260 KCAS and foe climbs>50 fps, use same rundown action with g_burst 0.5 instead of 1; otherwise original rd_gun. Existing child0-14 including stall/deck guards and children16-23 unchanged. This differs from OSP/OSP2 press/chase altitude offsets, PD stall-guard thresholds and prior rd_gun lead-time variants. Frozen candidate SHA256 03b5029a39ac11cba7449fcb40408ba9360f438fedef5eee23970093ebd971a8; BASE osfinal SHA256 5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17; env c7f2f552dbe1c590; inputs lab/_chk/apex_energy_frozen.json.
DEV uses 64 paired perch cells (32 generic opponents, each same seed both sides) taken from the previously frozen but unplayed apex_survival_gate; they are consumed as development, not held out. 128 games, one job/eight workers. Require complete/error-free current-provenance rows; strictly positive paired points, nonnegative HP margin, no individual points regression or added deck/stall/disqualification, and exact defence identity (tag/points/condition/HP/kill/time/WEZ/ATA). Failure stops the arm. DEV alone cannot promote. Any survivor requires separately frozen, disjoint generic held-out opponents and new seeds; all scenarios, both sides, all b2b cells, exact untouched-role identity, no per-cell points regressions, nonnegative HP, no extra safety failures, complete battery provenance and a separate disjoint final before promotion. Checkpoint and fallback remain read-only.

Perch energy05 DEV verdict: REJECT (128/128 rows, 0 errors, fresh provenance and hashes verified). Both arms 62W/2L, 186 points, mean own HP92.04, mean margin90.30, 62 kills, 1 hard-deck loss each. No win flips or new safety failures; defence 32/32 exact identity and overall exact gameplay identity 60/64. Mean win time 85.33s baseline vs 86.00s candidate; one win slowed 244.39->285.16s. dpoints=0 fails strict positive screen. No gate/final/battery or promotion.

After rejected DEV, diagnostic only: run energy05 on the earlier perch-loss cell osd_final_adv/adv_01 seed2364219216, blue (osfinal L with foe3.3HP), with ACMI to inspect whether the candidate changes that trace. This cell motivated the arm and is not validation; no result can change the rejection.

energy05 motivating-cell post-hoc trace: branch first activated at 15.2s; energy05 still lost at 71.33s with foe2.6HP versus BASE loss71.32s foe3.3HP. This replay-informed cell was design data, not validation, and cannot override the failed DEV rule. No changed checkpoint.

## CYCLE11 / OSE registration - 2026-11-29 before games (Claude; Codex unavailable: model not in account catalog)
- STEP0 (osd.jsonl r1): every osdd02 flip and every osdd02 own crash is perch defence (child 6); b2b rows unchanged. H9: softer EMERGENCY recovery (recover_hard_deck +4000) in pd frees pursuit time; crashes need a milder aim or earlier trigger.
- BASE osfinal sha256 5bbb2986; child 6 only (ownership asserted). f01 recover_hard_deck aim 4000->3000; f02 aim 4000->2500 + deck_guard trigger floor 1500->1800; f03 aim 4000->3000 + floor 1500->1800.
- SALT 11430 fresh seeds. All search cells perch defence (we defend, red), 2 seeds/opp. r1 G24 rf9_v/fin11_abt/fin9_rl + H16 a17-a20 (80 cells, 320 games): keep top1 with F>=0.05, dG>=-0.02, dHP>=0, deckL<=base, flips-<=flips+. VAL held-out G32 rf7_v/fin11_rl/fin9_tt + H16 a21-a24 (96 cells): PASS F>0, dG>=-0.02, dHP>=0, deckL<=base, flips-<=flips+ +1. Pools disjoint from OSC/OSI/OSB2/OSD cells (asserted).
- GATE (VAL winner only, combo/osef.yaml agent_name osef): new24 ose_gate_rf/adv/b2b (9/8/7, seeds 261129301-303): b2b 4 cells both sides + pd red; b2b/pd dpts>=0, dHP>=-1, deck<=base; neutral/bf/pa exact identity; battery_v340d >= 117/120 (user-authorized exception).
- FINAL (GATE PASS only): new12 ose_final (5/4/3, seeds 261129311-313), salt 11431, 192 pairs/384 games all scenarios paired vs osfinal; PROMOTE only if points > osfinal, dHP>=0, deck<=base.
- Launch<20:15; VAL start<20:50 else no winner; search end 21:05; all games end 22:15 KST; else osfinal stays. Same daemon/cleanup as OSD.5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17 read-only. Only children0-3 and6; all other children/doctrine identical. deck_stab unchanged.
d01 recover_hard_deck_lo aim1500->800; d02 recover_hard_deck aim4000->2500; d03 deck_guard commit3->1.5; d04 primary trigger floor1500/lookahead5->1200/4; d05 d01+d03. Same edits in all five owned children.
SALT11420 fresh against all previous cell seeds/results. r1/r2 G24 from rf6_v/fin7_rf/fin7_b2b; H16 a25/a26/a27/a28. Disjoint opponents. VAL held-out G32 rf8_v/fin10_rf/fin9_b2b; H16 a13/a14/a15/a16. Full pools excluded against OSC/OSI/OSB2 cell files. Each opponent two seeds; half opponents b2b (all four energy cells evenly, both sides), half perch defence (red).
r1 80cells*6arms=480games: top3 F>0,deck<=base. r2 cumulative160cells,<=320new games: top1 F>=.05,dG>=-.02,dHP>=0,deck<=base,flips-<=flips+. VAL96cells*2arms=192games: complete,F>0,dG>=-.02,dHP>=0,deck<=base,flips-<=flips++1. F=(dG+dH)/2; HP is mean HP margin; opponent-bootstrap CI diagnostic.
VAL winner only -> combo/osef.yaml, agent_name osef; exact winner except name; owned-child assertion. GATE new32 ose_gate_rf/adv/b2b (12/10/10, seeds261129201/202/203), b2b4cells both sides plus pd red =288pairs; separately aggregate b2b and pd must dpts>=0,dHP>=-1,deck<=base. Identity neutral/bf both sides and pa blue for all32 =160pairs; exact gameplay signature. battery_v340d user-authorized exception40games >=117/120 with provenance/completeness.
FINAL only after GATE PASS: new16 semantic-unique ose_final_rf/adv/b2b (6/5/5,seeds261129211/212/213), salt11421,256pairs/512games. Each scenario64pairs, b2b all4 cells, sides balanced; perch32pa+32pd. PROMOTE eligible only points strictly greater,dHP>=0,deck<=base. Report dpts opponent-CI,dHP,W/D/L/X,mean win time. Checkpoint untouched.
Launch<17:00; VAL start<19:00 or no winner; search end19:30; all games end21:30 KST. Stop jobs60s early for cleanup. One job/eight workers, exclusive lock, frozen hashes/environment, complete stages only; taskkill check=False and verify descendants gone. Child budgets scale from measured throughput, capped by absolute deadlines. Detached ose_chain.ps1; status lab/results/ose_status.txt ends exact daemon done. No commits/uploads.
Frozen: lab/_chk/ose_frozen.json; manifest my_agents/_sweep/finals/ose/MANIFEST.json.


## 11-29 19:35 OSE pre-launch audit
The opening CYCLE11 registration paragraph and frozen inputs govern. The later pasted OSD text in that entry lists obsolete variants, pool sizes and deadlines. Verified OSE inputs specify 80 red perch starts in R1, 96 in VAL, then 216 broad and 120 identity starts and the authorized battery for a VAL winner only, with 192 untouched final starts after a gate pass. Launch by 20:15, VAL start by 20:50, search cutoff 21:05 and cleanup by 22:15 KST. Frozen hashes verified before the first game.

CYCLE11 r1
osef01  n   80 (G  48 H  32) F +0.047  dG +0.000 dH +0.094  dpts +0.037 opp-CI [-0.225,+0.263] dHP   +3.3  W 59 -> 60 flips +4/-3 deckL 3 -> 4 same 32 miss 0  
osef02  n   80 (G  48 H  32) F +0.016  dG -0.062 dH +0.094  dpts +0.000 opp-CI [-0.263,+0.225] dHP   +2.6  W 59 -> 59 flips +5/-5 deckL 3 -> 6 same 24 miss 0  
osef03  n   80 (G  48 H  32) F -0.078  dG -0.062 dH -0.094  dpts -0.075 opp-CI [-0.300,+0.113] dHP   -2.2  W 59 -> 57 flips +2/-4 deckL 3 -> 7 same 25 miss 0  
survivors: none

CYCLE11 no winner; retain osfinal

## 11-29 22:55 Butterfly late tracking probe
Frozen mechanism probe bflate40 widens only the butterfly tracking selector after 180 s (30 to 40 degrees), leaving the original action, guard order and base checkpoint intact. Frozen hashes and advancement rule in lab/_chk/bflate40_probe_manifest.json. Both arms replayed both sides of development seed 1253148974 against rf_06. Four games completed. Each scored 1W/1L, 3 points, mean HP margin -10.16 and one kill. Closed at probe on zero points gain. This is selected development data and neither holdout was consumed.

- bflate40 activation audit: at 20 Hz, 28 baseline blue samples met the expanded geometry and all were in stall_guard. All 25 qualifying red samples used press_always. Its pure-pursuit settings match gun_track except for tracking overrides whose original 30-degree limit the candidate retained. Both fast runs matched through outcome, HP, end time, WEZ and ATA. Close this selector-only hypothesis; sampled geometry exposure is descriptive, not an execution trace.
- bflatectl preflight: SDK loader accepts the original 30-degree tracking override and rejects 40 degrees. No candidate game or checkpoint change.

- bfearly75 completed a four-cell development mechanism probe, both sides of adv_02 and adv_03. The existing butterfly approach became eligible at 7,500 ft between 20 and 45 seconds, versus 6,500 ft normally. All four outcomes and HP margins matched the provenance-checked baseline; one loss ended one physics tick earlier. Both arms scored 6 points, mean HP margin -13.67. Zero errors, rejected under the frozen rule. Evidence and configuration hashes in lab/_chk/bfearly75_probe_manifest.json.

- bflead03e: held eligibility fixed and changed the butterfly approach to 0.3 s lead only from 20 to 45 s. Four selected development cases (both sides against adv_02 and adv_03) scored 2W/2L and 6 points with -13.67 mean HP margin on both arms, zero errors. Rejected on predeclared points criterion. Inputs in lab/_chk/bflead03e_probe_manifest.json. No freeze/handoff change.

- 11-29 22:59:54 +09:00 Registered baseline-only telemetry replay of all 32 existing butterfly development cells from apex_diag_nov29. Reconcile outcomes, HP, time and provenance first. Compare first and second damaging passes by result and group mirrored sides by opponent and seed. No release comparison or holdout games.
- Butterfly development telemetry replay complete. 32/32 fresh rows, zero errors, exact reproduction of outcome, HP, time, kills, WEZ and ATA against the fast rows. First damaging pass mean net HP: losses +1.50, fragile wins -1.37, other wins +34.31. Second damaging pass: losses -34.63, fragile wins -25.91, other wins +21.50. Losses are three games from two opponent/seed groups and eight fragile wins come from four; descriptive evidence only. Full audit lab/results/osfinal_bfdev_pass_audit.json.

- bfenergy65 rejected on the complete 32-cell butterfly development panel. 87 points and 29W/3L in both arms; mean HP margin +38.63 to +37.65. Zero errors, fresh paired provenance verified. No gate or checkpoint change. See lab/results/bfenergy65_dev_summary.json.

- Back-to-back telemetry diagnosis: replay the 16 existing development starts covering all four energy cells and both sides for the two opponents with development losses. Compare all wins and losses on those opponents. Selection is retrospective and does not estimate population win rate. No holdout or candidate games.

- bbapproachstable probe on 16 selected back-to-back development starts. After 20 seconds, stable mode for the existing approach in cells 1 and 3 only. Both builds 12W/4L, 36 points, +41.51 mean HP margin, no errors. Rejected on zero points gain. Frozen inputs lab/_chk/bbapproachstable_probe_manifest.json.

- Cell-0 B2BSCAN replay: one side of all five losing seed groups and all available blue wins from the same opponent families. Unique one-to-one controls were unavailable. Require exact outcome, HP and time before interpreting. Diagnostic only.
- Cell-0 replay complete: 12 exact reproductions, zero errors. Losses averaged +9.10/-15.42 net HP on first/second damaging passes (n=5); controls +42.26/+21.49 (n=7). Three mx losses tied the first pass and lost the second by 2.2–9.7 HP, a different pattern from the fin11_rf loss that shed a 59.4 HP lead on a late pass. fin11_b2b lost the first trade and was even on the second. Group these mechanisms separately in any candidate screen. Artifact lab/results/osfinal_b2b_c0_pass_audit.json.

- bb0soft35 rejected: in-range cell-0 proportional pull softened from 18 to 45 s, existing guards and tracker floor retained. All 12 retrospective pairs current and complete, zero errors. Wins 7 to 6, points 21 to 18, mean HP margin +35.70 to +28.96. Manifest lab/_chk/bb0soft35_probe_manifest.json and summary lab/results/bb0soft35_probe_summary.json. No promotion.

- bflevelstable dev 32/32 current pairs: points 87 to 93, W29 to31, HP margin +38.63 to +47.08. Both upflips one adv_03 seed; no downflips or deck losses. Fresh confirmation registered in lab/_chk/bflevelstable_fresh_manifest.json before games. Both sides of 12 new generic opponents, fresh seeds. Require positive points and nonnegative HP delta, no lost wins or new safety losses. Full gate and untouched final still required.
- bflevelstable fresh confirmation REJECT: 48/48 current, error-free games on 24 paired starts, 12 new opponents. Both arms 22W/2L and 66 points. HP margin +58.65 to +57.98; one upflip and one downflip. The two initial mirrored wins did not translate to a net gain. No release gate or checkpoint change.
