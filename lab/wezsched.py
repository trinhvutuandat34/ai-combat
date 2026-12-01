"""Lab-only time-varying gun cone for round 3 (organiser notice 2026-10-14; the official SDK with it is announced later,
until then the local engine plays the current 30 deg WEZ).

Round 3 = neutral_duel, ATA limit (half angle, measured from our nose axis in any direction) by elapsed time:
ATA < 5 deg for 0-60 s, < 10 deg for 60-150 s, < 15 deg for 150-300 s; range 500-3,000 ft and damage rates unchanged
(< 2 deg 50 HP/s, 2-10 deg 37.5, 10-15 deg 25; zero outside the limit of the moment). An earlier provisional reading
used the cone APEX angles 10/20/30 as ATA limits (twice too wide) - rows played under "60:10,150:20,300:30" are kept
apart by the fingerprint and must not be used for round-3 decisions. The engine's cone is fixed (aircombat/geometry/units.py WEZ_ATA_TIERS, 30 deg), so
the lab wraps the engine's per-tick damage function: aircombat.engine.match._wez_damage(shooter, target, dt,
overtime) is looked up at call time and called exactly twice per physics tick (blue then red shooter, dt = 1/120 s;
measured: 72,000 calls in a 300 s game), so the sim time of a call is (call index // 2) * dt. A hit whose ATA is not
inside the cone of that moment does no damage; inside the cone the official ATA tiers (2/10/20/30 deg -> 1.0/0.75/0.5/
0.25) and range band are untouched.

  AICOMBAT_WEZ_SCHEDULE="60:5,150:10,300:15"    # end time [s] : ATA limit [deg], in order; the last holds to the end

league.py installs it in every worker when the variable is set and puts the schedule into the run fingerprint, so
rows played under different rules never mix. Change the schedule string when the official rule is published.
"""
import os

ENV = "AICOMBAT_WEZ_SCHEDULE"


def parse(spec):
    out = []
    for part in spec.split(","):
        t_end, deg = part.split(":")
        out.append((float(t_end), float(deg)))
    if not out or any(b[0] <= a[0] for a, b in zip(out, out[1:])):
        raise ValueError(f"{ENV}: end times must increase: {spec!r}")
    return out


def cone_at(sched, t):
    for t_end, deg in sched:
        if t < t_end:
            return deg
    return sched[-1][1]


def install(engine_match, spec=None):
    """Patch engine_match (aircombat.engine.match) in this process. Returns the schedule string or None."""
    spec = spec if spec is not None else os.environ.get(ENV, "")
    if not spec:
        return None
    if getattr(engine_match._wez_damage, "_wezsched", None) == spec:
        return spec
    if getattr(engine_match._wez_damage, "_wezsched", None):
        raise RuntimeError("a different WEZ schedule is already installed in this process")
    sched = parse(spec)
    orig = engine_match._wez_damage
    state = {"k": 0}

    def wez_damage(shooter, target, dt, overtime=False, **kw):   # v3.10.0 adds k=, open_k= (butterfly tiers)
        t = (state["k"] // 2) * dt
        state["k"] += 1
        dmg, ata = orig(shooter, target, dt, overtime, **kw)
        if dmg and ata >= cone_at(sched, t):
            dmg = 0.0
        return dmg, ata

    wez_damage._wezsched = spec
    engine_match._wez_damage = wez_damage
    run = engine_match.Match.run

    def run_reset(self):
        state["k"] = 0           # one match at a time per process (league workers run games sequentially)
        return run(self)

    engine_match.Match.run = run_reset
    return spec


if __name__ == "__main__":
    s = parse("60:5,150:10,300:15")
    assert [cone_at(s, t) for t in (0, 59.99, 60, 149.9, 150, 299, 400)] == [5, 5, 10, 10, 15, 15, 15]
    print("ok")
