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
