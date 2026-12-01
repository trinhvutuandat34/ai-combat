"""Per-pass neutral_duel metrics from one ACMI - the same numbers for lab runs and real league replays.

Why: the league is a race of head-on gun passes (qualifier round 1: every damage burst starts at ~2,990 ft, the
500-3,000 ft gun window lasts ~2 s per pass, and the ATA each jet brings to 3,000 ft decides the pass). Win/loss alone
is too noisy to steer a change, so every lab match is also scored pass by pass.

  scan(path, me_color="Blue")          # lab replay: our side by colour
  scan(path, me_callsign="BlackMamba") # real replay: our side by callsign
  python lab/league_scan.py FOLDER --callsign BlackMamba [--out rows.json]   # summary of a replay folder

Definitions (rulebook 4: damage = 50 HP/s x ATA step while 500 <= range <= 3,000 ft):
  merge      local range minimum below 3,000 ft (after t = 3 s; some seeds start abeam inside 3,000 ft)
  entry      the tick the range last crossed 3,000 ft inbound before that minimum
  kind       HO if HCA >= 120 at entry; OFF / DEF if only one nose is inside 60 deg while the other is beyond 90 deg;
             X otherwise (angles)
  dmg        HP each side lost between entry - 0.3 s and minimum + 1.0 s
  state      per 0.1 s tick, 60 deg nose cone: NEUTRAL (both see), OFFENSIVE, DEFENSIVE, BLIND (neither), with
             OVERSHOOT (offensive, < 2,500 ft, closing) and ALTRECOVER (< 4,000 ft) overriding
Replays are for our own study only (rulebook 11) - never publish them or this output.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import re
import sys
from collections import Counter

SCAN_VERSION = 1  # bump when metrics() output changes meaning; lab/league.py stores it with every row
M_FT = 3.28084
KT_PER_MS = 1.943844
FT_PER_KT = 1.68781
G_FT = 32.174
KX = math.cos(math.radians(37.0)) * 111320.0 * M_FT
KY = 110540.0 * M_FT
FIELDS = ("CAS", "Distance", "ATA", "HCA", "ClosureRate", "Health", "Nz")
RESULT = re.compile(r"Event=Bookmark\|([A-Z ]+?)\s*\(([a-z_]+)\)")


def _new():
    return dict(lon=127.0, lat=37.0, alt=0.0, pitch=0.0, yaw=0.0, CAS=0.0, Distance=0.0, ATA=0.0, HCA=0.0,
                ClosureRate=0.0, Health=100.0, Nz=1.0, node="?")


def _snap(s):
    return dict(z=s["alt"] * M_FT, pitch=s["pitch"], yaw=s["yaw"], kcas=s["CAS"] * KT_PER_MS, rng=s["Distance"],
                ata=s["ATA"], hca=s["HCA"], clo=s["ClosureRate"], hp=s["Health"], node=s["node"])


def _set_t(s, v):
    parts = v.split("|")
    for nm, p in zip(("lon", "lat", "alt", "roll", "pitch", "yaw"), parts):
        if p != "":
            try:
                s[nm] = float(p)
            except ValueError:
                pass


def read(path, me_color=None, me_callsign=None, dt=0.1):
    """-> dict(t, me, op, events, result, my_color). `events` = Health changes with the geometry at that tick.
    Exactly one of me_color / me_callsign selects our aircraft; LookupError if it is not in the replay."""
    if (me_color is None) == (me_callsign is None):
        raise ValueError("exactly one of me_color / me_callsign is required")
    st, call, color = {}, {}, {}
    ts, me_s, op_s, events = [], [], [], []
    ids = None
    t, nxt, result = None, 0.0, None
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            c0 = line[0]
            if c0 == "#":
                if t is not None and ids and t >= nxt - 1e-9:
                    ts.append(round(t, 2))
                    me_s.append(_snap(st[ids[0]]))
                    op_s.append(_snap(st[ids[1]]))
                    nxt = t + dt
                t = float(line[1:])
                continue
            if line.startswith("0,"):
                if "Event=Bookmark" in line:
                    m = RESULT.search(line)
                    if m:
                        result = (m.group(1), m.group(2))
                continue
            oid, _, rest = line.rstrip("\n").partition(",")
            if oid.startswith("-"):
                continue
            s = st.get(oid)
            if s is None:
                s = st[oid] = _new()
            if "CallSign=" in rest or "Color=" in rest:
                for p in rest.split(","):
                    k, _, v = p.partition("=")
                    if k == "CallSign":
                        call[oid] = v
                    elif k == "Color":
                        color.setdefault(oid, v)
                    elif k == "T":
                        _set_t(s, v)
                if ids is None and len(color) >= 2:
                    if me_callsign:
                        me = next((i for i, cs in call.items() if cs == me_callsign), None)
                    else:
                        me = next((i for i, c in color.items() if c == me_color), None)
                    op = next((i for i in color if i != me), None)
                    if me and op:
                        ids = (me, op)
                continue
            k, _, v = rest.partition("=")
            if k == "T":
                _set_t(s, v)
            elif k in FIELDS:
                try:
                    x = float(v)
                except ValueError:
                    continue
                if k == "Health" and ids and oid in ids and x != s["Health"]:
                    a, b = st[ids[0]], st[ids[1]]
                    events.append(dict(t=round(t or 0.0, 2), victim="me" if oid == ids[0] else "opp",
                                       d=round(s["Health"] - x, 3), my_node=a["node"], opp_node=b["node"],
                                       my_ata=a["ATA"], opp_ata=b["ATA"], rng=a["Distance"], hca=a["HCA"]))
                s[k] = x
            elif k == "L1":
                i = v.find("node=")
                if i >= 0:
                    s["node"] = v[i + 5:].split(" ", 1)[0]
    if ids is None:
        raise LookupError(f"target aircraft (color={me_color}, callsign={me_callsign}) not found in {path}")
    if t is not None:
        ts.append(round(t, 2))
        me_s.append(_snap(st[ids[0]]))
        op_s.append(_snap(st[ids[1]]))
    return dict(t=ts, me=me_s, op=op_s, events=events, result=result, my_color=color.get(ids[0]))


def _es(z, kcas):
    v = kcas * FT_PER_KT
    return z + v * v / (2 * G_FT)


def _state(m, o):
    if m["z"] < 4000:
        return "ALTRECOVER"
    me_sees, he_sees = m["ata"] <= 60, o["ata"] <= 60
    if me_sees and not he_sees:
        return "OVERSHOOT" if m["rng"] < 2500 and m["clo"] > 100 else "OFFENSIVE"
    if he_sees and not me_sees:
        return "DEFENSIVE"
    return "NEUTRAL" if me_sees else "BLIND"


def metrics(d):
    T, M, O, ev = d["t"], d["me"], d["op"], [e for e in d["events"] if e["d"] > 0]
    n = len(T)
    if n < 3:
        return dict(passes=[], node_dmg={}, share={}, t_end=T[-1] if T else 0.0)
    mins = []
    for i in range(1, n):
        if T[i] < 3.0:
            continue
        r = M[i]["rng"]
        last = i == n - 1
        if r < 3000 and r <= M[i - 1]["rng"] and (last or r <= M[i + 1]["rng"]):
            if mins and T[i] - T[mins[-1]] < 3.0:
                if r < M[mins[-1]]["rng"]:
                    mins[-1] = i
                continue
            mins.append(i)
    passes = []
    for i in mins:
        j = i
        while j > 0 and 3000 >= M[j - 1]["rng"] >= M[j]["rng"] - 1e-6:
            j -= 1
        lo = passes[-1]["t_min"] + 0.5 if passes else -1.0
        t_in, t_min = T[j], T[i]
        dm = sum(e["d"] for e in ev if e["victim"] == "me" and max(t_in - 0.3, lo) <= e["t"] <= t_min + 1.0)
        do = sum(e["d"] for e in ev if e["victim"] == "opp" and max(t_in - 0.3, lo) <= e["t"] <= t_min + 1.0)
        win = [q for q in range(j, i + 1) if M[q]["rng"] >= 500] or [j]
        a, b = M[j], O[j]
        if a["hca"] >= 120:
            kind = "HO"
        elif a["ata"] <= 60 and b["ata"] > 90:
            kind = "OFF"
        elif b["ata"] <= 60 and a["ata"] > 90:
            kind = "DEF"
        else:
            kind = "X"
        passes.append(dict(t_in=t_in, t_min=t_min, kind=kind, hca=round(a["hca"], 1),
                           ata_in=[round(a["ata"], 1), round(b["ata"], 1)],
                           ata_min=[round(min(M[q]["ata"] for q in win), 1), round(min(O[q]["ata"] for q in win), 1)],
                           dmg=[round(dm, 1), round(do, 1)], kcas=[round(a["kcas"]), round(b["kcas"])],
                           alt=[round(a["z"]), round(b["z"])], des=round(_es(a["z"], a["kcas"]) - _es(b["z"], b["kcas"]))))
    node = {}
    for e in ev:
        k = node.setdefault(e["my_node"], [0.0, 0.0])
        k[0 if e["victim"] == "opp" else 1] += e["d"]
    share = Counter(_state(M[i], O[i]) for i in range(n))
    mine = [e for e in ev if e["victim"] == "me"]
    return dict(passes=passes, node_dmg={k: [round(v[0], 1), round(v[1], 1)] for k, v in node.items()},
                share={k: round(v / n, 3) for k, v in share.items()}, t_end=T[-1],
                last_hit_my_ata=round(mine[-1]["my_ata"], 1) if mine else None)


def scan(path, me_color=None, me_callsign=None):
    d = read(path, me_color=me_color, me_callsign=me_callsign)
    out = metrics(d)
    out["result"] = d["result"]
    out["my_color"] = d["my_color"]
    who, cond = d["result"] if d["result"] else ("?", "?")
    if cond == "no_contact":
        out["tag"] = "X"
    elif who.startswith("DRAW"):
        out["tag"] = "D"
    elif d["my_color"] and who.startswith(d["my_color"].upper()):
        out["tag"] = "W"
    elif who.startswith("BLUE") or who.startswith("RED"):
        out["tag"] = "L"
    else:
        out["tag"] = "?"
    return out


def summarize(scans):
    """Aggregate a list of metrics() dicts -> the pass-level numbers used as gates."""
    ho = [p for s in scans for p in s["passes"] if p["kind"] == "HO" and sum(p["dmg"]) > 0]
    first = [s_p[0] for s_p in ([p for p in s["passes"] if sum(p["dmg"]) > 0] for s in scans) if s_p]
    second = [s_p[1] for s_p in ([p for p in s["passes"] if sum(p["dmg"]) > 0] for s in scans) if len(s_p) > 1]
    node = {}
    for s in scans:
        for k, (dl, tk) in s["node_dmg"].items():
            a = node.setdefault(k, [0.0, 0.0])
            a[0] += dl
            a[1] += tk
    n = max(len(ho), 1)

    def mean(xs):
        xs = list(xs)
        return sum(xs) / len(xs) if xs else float("nan")

    return dict(
        ho_passes=len(ho),
        entry_diff=mean(p["ata_in"][0] - p["ata_in"][1] for p in ho),
        min_diff=mean(p["ata_min"][0] - p["ata_min"][1] for p in ho),
        entry_me=mean(p["ata_in"][0] for p in ho), entry_opp=mean(p["ata_in"][1] for p in ho),
        min_me=mean(p["ata_min"][0] for p in ho), min_opp=mean(p["ata_min"][1] for p in ho),
        le10_me=sum(p["ata_min"][0] <= 10 for p in ho) / n, le10_opp=sum(p["ata_min"][1] <= 10 for p in ho) / n,
        le2_me=sum(p["ata_min"][0] <= 2 for p in ho) / n, le2_opp=sum(p["ata_min"][1] <= 2 for p in ho) / n,
        won=sum(p["dmg"][1] > p["dmg"][0] for p in ho) / n,
        p1_diff=mean(p["ata_in"][0] - p["ata_in"][1] for p in first),
        p2_diff=mean(p["ata_in"][0] - p["ata_in"][1] for p in second),
        des=mean(p["des"] for p in ho),
        node=node,
        # kill losses whose final hit landed while our nose was > 45 deg off (defensive kill, W4 in the V15 plan);
        # timeout / hard_deck / stall losses are not kills even if the last hit was taken defensively
        def_kill=sum(1 for s in scans if s.get("tag") == "L" and (s.get("result") or ("", ""))[1] == "health_zero"
                     and s.get("last_hit_my_ata") is not None and s["last_hit_my_ata"] > 45),
    )


def fmt_summary(sm, prefix="  "):
    lines = [f"{prefix}HO passes {sm['ho_passes']:4d}  entry ATA {sm['entry_me']:5.1f} vs {sm['entry_opp']:5.1f} "
             f"(diff {sm['entry_diff']:+5.1f})  min {sm['min_me']:5.1f} vs {sm['min_opp']:5.1f}  "
             f"<=10 {100 * sm['le10_me']:3.0f}%/{100 * sm['le10_opp']:3.0f}%  <=2 {100 * sm['le2_me']:3.0f}%/"
             f"{100 * sm['le2_opp']:3.0f}%  won {100 * sm['won']:3.0f}%  p1 {sm['p1_diff']:+5.1f} p2 {sm['p2_diff']:+5.1f}"
             f"  dEs {sm['des']:+5.0f}  defkills {sm['def_kill']}"]
    top = sorted(sm["node"].items(), key=lambda kv: -(kv[1][0] + kv[1][1]))[:8]
    lines.append(prefix + "nodes " + "  ".join(f"{k}:{v[0]:.0f}/{v[1]:.0f}" for k, v in top))
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    who = ap.add_mutually_exclusive_group(required=True)
    who.add_argument("--callsign", default=None)
    who.add_argument("--color", default=None, choices=("Blue", "Red"))
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    rows, skipped = [], []
    for p in sorted(glob.glob(os.path.join(a.folder, "*.acmi"))):
        try:
            s = scan(p, me_color=a.color, me_callsign=a.callsign)
        except LookupError:
            skipped.append(os.path.basename(p))   # mixed folders: replays without our aircraft
            continue
        s["file"] = os.path.basename(p)
        rows.append(s)
    print(f"{len(rows)} replays" + (f" ({len(skipped)} skipped: target aircraft not present)" if skipped else ""))
    print(fmt_summary(summarize(rows)))
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(rows, f)
    return 0


if __name__ == "__main__":
    sys.exit(main())
