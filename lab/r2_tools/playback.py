"""Real-trajectory test bench (lab/FINALS_PLAN.md 11-25 "PB").
  python lab/r2_tools/playback.py TREE REAL.acmi [DUR=20] [OUT.acmi]
Our TREE flies (closed loop, real engine) against the FOE's RECORDED path from a real replay (open loop: a kinematic
puppet that follows the ACMI track; it does not react to us). On the same seed our own tree should reproduce our real
path until it changes something; after that, OUR aim / energy vs the real foe path is measured exactly, the foe's aim
at us is not (his nose stays where it really was). Prints pass-1 window stats of the lab run and of the real file.
Mapping (checked on butterfly s3483118924 initial conditions): equirectangular around 37.0 N / 127.0 E, R 6,378,137 m.
"""
import contextlib
import io
import math
import os
import re
import sys
import tempfile

import numpy as np

ROOT = "D:/ai-combat-sdk2"
sys.path[:0] = [ROOT, ROOT + "/lab", ROOT + "/lab/results/finals_scratch"]
LAT0, LON0, R = 37.0, 127.0, 6378137.0
M_FT = 3.28083989501
KT_FPS = 1.68780986
MS_KT = 1.94384449


def parse(path):
    """-> (meta, tracks{id: dict(color, call, t[], n[], e[], d[], roll[], pitch[], yaw[], cas[])})"""
    meta, tracks, t = {}, {}, 0.0
    for ln in open(path, encoding="utf-8", errors="replace"):
        ln = ln.rstrip("\n")
        if ln.startswith("#"):
            t = float(ln[1:])
            continue
        if ln.startswith("0,Comments="):
            meta = dict(kv.split("=", 1) for kv in ln[len("0,Comments="):].split(";") if "=" in kv)
            continue
        m = re.match(r"^(\d+),(.*)$", ln)
        if not m or m.group(1) == "0":
            continue
        oid, rest = m.group(1), m.group(2)
        tr = tracks.setdefault(oid, dict(color=None, call=None, t=[], n=[], e=[], d=[], roll=[], pitch=[], yaw=[],
                                         cas=[], last=None))
        for kv in re.findall(r"(\w+)=((?:[^,\\]|\\.)*)", rest):
            k, v = kv
            if k == "T":
                p = v.split("|")
                last = tr["last"] or [None] * 6
                p = [float(x) if x != "" else last[i] for i, x in enumerate(p[:6])]
                tr["last"] = p
                lon, lat, alt, roll, pitch, yaw = p
                tr["t"].append(t)
                tr["n"].append(math.radians(lat - LAT0) * R * M_FT)
                tr["e"].append(math.radians(lon - LON0) * R * math.cos(math.radians(LAT0)) * M_FT)
                tr["d"].append(-alt * M_FT)
                tr["roll"].append(roll)
                tr["pitch"].append(pitch)
                tr["yaw"].append(yaw)
                tr["cas"].append(tr["cas"][-1] if tr["cas"] else None)
            elif k == "CAS" and tr["t"]:
                tr["cas"][-1] = float(v)
            elif k == "Color":
                tr["color"] = v
            elif k == "CallSign":
                tr["call"] = v
    for tr in tracks.values():
        for k in ("t", "n", "e", "d", "roll", "pitch", "yaw"):
            tr[k] = np.array(tr[k], dtype=float)
        c = np.array([x if x is not None else np.nan for x in tr["cas"]], dtype=float)
        # Server replays can record two positions at the final timestamp.  Keep
        # the first sample so interpolation and velocity gradients stay finite.
        if len(tr["t"]) > 1:
            dt = np.diff(tr["t"])
            if np.any(dt < 0):
                raise ValueError("replay timestamps must not move backwards")
            keep = np.r_[True, dt > 0]
            for k in ("t", "n", "e", "d", "roll", "pitch", "yaw"):
                tr[k] = tr[k][keep]
            c = c[keep]
        tr["cas"] = np.where(np.isnan(c), np.nanmean(c), c) * MS_KT  # server ACMI CAS is m/s (217.88 = 423.5 kt)
    return meta, tracks


def make_puppet(track, color, name="F-16"):
    from aircombat.engine.opponents.scripted import ScriptedOpponent, KinState
    T = track["t"]
    P = np.stack([track["n"], track["e"], track["d"]], 1)
    V = np.gradient(P, T, axis=0)
    yaw = np.unwrap(np.radians(track["yaw"]))

    class Puppet(ScriptedOpponent):
        def __init__(self):
            super().__init__(init_pos_ned=tuple(P[0]), speed_kts=float(track["cas"][0]),
                             heading_deg=float(track["yaw"][0]), maneuver="straight", color=color, name=name)
            self.t = 0.0

        def _at(self, a):
            return np.array([np.interp(self.t, T, a[:, i]) for i in range(a.shape[1])])

        def state(self):
            pos, vel = self._at(P), self._at(V)
            return KinState(pos_ned=pos, vel_ned=vel, phi=math.radians(float(np.interp(self.t, T, track["roll"]))),
                            theta=math.radians(float(np.interp(self.t, T, track["pitch"]))),
                            psi=float(np.interp(self.t, T, yaw)) % (2 * math.pi), v_fps=float(np.linalg.norm(vel)),
                            kcas=float(np.interp(self.t, T, track["cas"])), alt_ft=float(-pos[2]), health=self.health)

        def step(self, dt):
            self.t += dt
            self._pos = self._at(P)

        def step_physics(self, *a, **k):
            # Match drives opponents through step_physics() (no args) at the 120 Hz physics rate, not step(dt)
            self.step(1.0 / 120.0)

        def tactic_step(self, *a, **k):
            return None

        def guidance_step(self, *a, **k):
            return None

        def control_step(self, *a, **k):
            return None

    return Puppet()


def play(tree, real, dur=20.0, out=None, ours="BlackMamba"):
    import aircombat.engine.match as M
    import league_scan as ls
    from aircombat.engine.factory import load_policy, make_pilot
    from aircombat.engine.scenarios import initial_conditions, wez_profile
    M.auto_debrief = lambda *x, **k: None
    meta, tracks = parse(real)
    me = [k for k, v in tracks.items() if (v["call"] or "").lower().startswith(ours.lower())]
    assert len(me) == 1, [(k, v["call"]) for k, v in tracks.items()]
    me = me[0]
    foe = [k for k in tracks if k != me and len(tracks[k]["t"]) > 10][0]
    scen, seed = meta["scenario"], int(meta["seed"])
    ic = initial_conditions(scen, seed=seed)
    # server colors are Grey / Orange: side = the IC our first sample sits on
    p0 = np.array([tracks[me][k][0] for k in "ned"])
    side = min(("blue", "red"), key=lambda s: np.linalg.norm(p0 - np.array(ic[s]["pos"])))
    assert np.linalg.norm(p0 - np.array(ic[side]["pos"])) < 50, (p0, ic)
    p, d = load_policy(tree)
    pil = make_pilot("Blue" if side == "blue" else "Red", ic[side], p, d)
    pup = make_puppet(tracks[foe], "Red" if side == "blue" else "Blue")
    acmi = out
    if not acmi:
        fd, acmi = tempfile.mkstemp(suffix=".acmi")
        os.close(fd)
    with contextlib.redirect_stdout(io.StringIO()):
        res = M.Match(*((pil, pup) if side == "blue" else (pup, pil)), duration_s=dur, acmi_path=acmi, progress=False,
                      wall_limit_s=1e6, log_hz=10.0, wez=wez_profile(scen)).run()  # 10 Hz = the 0.1 s read grid; ACMI cost dominates
    # dt 0.1: lab ACMI is 10 Hz, server ACMI ~30 Hz (0.03 / 0.07 / 0.1 stamps); 0.1 s is on both grids
    lab = ls.read(acmi, me_color="Blue" if side == "blue" else "Red", dt=0.1)
    rl = ls.read(real, me_callsign=tracks[me]["call"], dt=0.1)
    if not out:
        os.remove(acmi)
    return dict(scen=scen, seed=seed, side=side, foe=tracks[foe]["call"], res=res, lab=lab, real=rl, tracks=tracks, me=me)


def divergence(a, b, tol_ft=50.0):
    """first time (on the common 0.1 s grid) our lab path differs from our real path by > tol_ft altitude or > 3 kt."""
    rb = {t: m for t, m in zip(b["t"], b["me"])}
    for t, x in zip(a["t"], a["me"]):
        y = rb.get(t)
        if y is not None and (abs(x["z"] - y["z"]) > tol_ft or abs(x["kcas"] - y["kcas"]) > 3):
            return t
    return None


if __name__ == "__main__":
    import aimlib
    tree, real = sys.argv[1:3]
    dur = float(sys.argv[3]) if len(sys.argv) > 3 else 20.0
    r = play(tree, real, dur, sys.argv[4] if len(sys.argv) > 4 else None)
    print(f"{r['scen']} s{r['seed']} {r['side']} vs {r['foe']}: lab {r['res'].condition} hp {r['res'].hp_blue:.1f}/{r['res'].hp_red:.1f}"
          f"  first divergence from our real path {divergence(r['lab'], r['real'])}")
    for tag, d in (("lab ", r["lab"]), ("real", r["real"])):
        p = aimlib.p1(d)
        if p:
            print(f"  {tag} pass1 t {p['t']:.2f} entry ATA us/foe {p['ata_in'][0]:.1f}/{p['ata_in'][1]:.1f} window {p['ata'][0]:.1f}/{p['ata'][1]:.1f}"
                  f" <2 {p['le2'][0]:.2f}/{p['le2'][1]:.2f} az {p['az'][0]:.1f} el {p['el'][0]:.1f} dmg lost/dealt {p['dmg'][0]:.1f}/{p['dmg'][1]:.1f} node {p['node_pre']}>{p['node_in']}")
