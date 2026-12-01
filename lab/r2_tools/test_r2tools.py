"""Self-check of the round-2 live-game key in r2score.live (rulebook 8 / 5 order).  python lab/r2_tools/test_r2tools.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2score  # noqa: E402


def g(tag, t=30.0, cond="health_zero", hp_me=100.0, hp_opp=0.0, wez_me=0.0, wez_opp=0.0, ata_me=10.0, ata_opp=10.0):
    return dict(tag=tag, time_s=t, condition=cond, hp_me=hp_me, hp_opp=hp_opp, wez_me=wez_me, wez_opp=wez_opp,
                ata_me=ata_me, ata_opp=ata_opp)


def lost(**kw):
    return g("L", hp_me=0.0, hp_opp=100.0, **kw)


def main():
    live = r2score.live
    assert live(g("W"), g("W")) == "W"                                          # 1. more wins
    assert live(lost(), lost()) == "L"
    assert live(g("W", t=20), lost(t=30)) == "W"                                # 2. faster won game
    assert live(g("W", t=40), lost(t=30)) == "L"
    assert live(g("W", t=250, cond="timeout", hp_opp=90.0), lost(t=280)) == "L"  # a timeout win counts 300 s
    assert live(g("W"), g("L", hp_me=0.0, hp_opp=40.0)) == "W"                  # 3. summed HP diff (+100 - 40)
    assert live(g("W", wez_me=4.0, wez_opp=1.0), lost(wez_me=1.0, wez_opp=2.0)) == "W"   # tiebreak 1: WEZ time +2
    assert live(g("W", wez_me=1.0, wez_opp=4.0), lost(wez_me=2.0, wez_opp=1.0)) == "L"
    assert live(g("W", ata_me=8.0, ata_opp=12.0), lost(ata_me=12.0, ata_opp=12.0)) == "W"  # tiebreak 2: lower ATA
    assert live(g("W"), lost()) == "T"                                          # every key equal
    print("r2score.live: OK")
    acmi_own_jet()
    rlfam_identity()
    battery_provenance()
    panel_coverage()


def battery_provenance():
    """battcheck: a current, complete result passes; a stale agent hash or a 39-game result (still 117 points) fails."""
    import json
    import tempfile
    import battcheck
    import battery
    cells = sorted(battery.read_battery())
    tag = lambda c: "L" if c == cells[0] else "W"                       # 39 W + 1 L = 117 points

    def write(d, name, agent, games, prov_edit=None):
        prov = battery.stamp(agent)
        if prov_edit:
            prov.update(prov_edit)
        rows = [dict(opponent=o, scenario=sc, seed=s, tag=tag((o, sc, s))) for o, sc, s in games]
        with open(os.path.join(d, f"b340d_{name}.json"), "w", encoding="utf-8") as f:
            json.dump(dict(agent=agent, rows=rows), f)
        with open(os.path.join(d, f"b340d_{name}.prov.json"), "w", encoding="utf-8") as f:
            json.dump(prov, f)

    base, cand = "my_agents/_sweep/r4/ecd20.yaml", "my_agents/_sweep/r4/w_tt8.yaml"
    with tempfile.TemporaryDirectory() as d:
        write(d, "ecd20", base, cells)
        write(d, "w_tt8", cand, cells)
        assert battcheck.check("w_tt8", "ecd20", rdir=d)[:2] == (True, 117)
        write(d, "w_tt8", cand, cells, prov_edit=dict(agent_hash="0" * 16))        # result of an older file
        assert not battcheck.check("w_tt8", "ecd20", rdir=d)[0]
        write(d, "w_tt8", cand, [c for c in cells if c != cells[0]])                # 39 games, all W = 117
        assert not battcheck.check("w_tt8", "ecd20", rdir=d)[0]
    print("battcheck provenance: OK")


def rlfam_identity():
    """mk_rlfam regenerates every committed family byte for byte (results are keyed by opponent file hash)."""
    import subprocess
    import tempfile
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    fams = (("rlfam_dev", "20261009", []), ("rlfam_val", "20261010", []),
            ("rltt_dev", "20261011", ["--tight"]), ("rltt_val", "20261012", ["--tight"]))
    with tempfile.TemporaryDirectory(dir=os.path.join(root, "lab")) as d:    # same drive: mk_rlfam uses relpath
        for fam, seed, extra in fams:
            out = os.path.join(d, fam)
            subprocess.run([sys.executable, os.path.join(root, "lab", "r2_tools", "mk_rlfam.py"), "--seed", seed,
                            "--n", "12", "--out", out, *extra], cwd=root, check=True, capture_output=True)
            for name in sorted(os.listdir(out)):
                if name.endswith(".yaml"):
                    with open(os.path.join(out, name), "rb") as a, \
                            open(os.path.join(root, "lab", "archetypes", fam, name), "rb") as b:
                        assert a.read() == b.read(), f"{fam}/{name} differs from the committed file"
    print("mk_rlfam byte identity: OK")


def acmi_own_jet():
    """acmi_parse.own_color: exact call sign, properties split across records, prefix collision, missing call sign."""
    import tempfile
    import acmi_parse
    body = ("FileType=text/acmi/tacview\n#0.00\n"
            "100,Color=Blue,Name=F-16\n"                    # colour and call sign in separate records
            "200,Color=Red,Name=F-16\n"
            "100,CallSign=BlackMambaReserve\n"              # prefix collision: must NOT be taken as BlackMamba
            "200,CallSign=BlackMamba\n")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "t.acmi")
        with open(p, "w", encoding="utf-8") as f:
            f.write(body)
        assert acmi_parse.own_color(p, "BlackMamba") == "Red"
        assert acmi_parse.own_color(p, "BlackMambaReserve") == "Blue"
        assert acmi_parse.own_color(p, "Nobody") == "Blue"          # not found: Blue, with a stderr warning
    print("acmi_parse.own_color: OK")


def panel_coverage():
    """rulev2 / fm1score verdicts need the complete registered panel (Codex review of the R4 lab commit)."""
    from rulev2 import cover_error
    opps, seeds = {"a", "b"}, {1, 2}
    full = {(o, s, "blue" if s == 1 else "red"): {} for o in opps for s in seeds}
    assert cover_error(full, dict(full), opps, seeds, "t") is None
    part = dict(full); part.pop(("b", 2, "red"))
    assert "base misses 1 of 4" in cover_error(part, full, opps, seeds, "t")        # missing game in base
    assert "cand misses 1 of 4" in cover_error(full, part, opps, seeds, "t")        # missing game in candidate
    assert "cand misses 4 of 4" in cover_error(full, {}, opps, seeds, "t")          # empty candidate
    swapped = dict(part); swapped[("b", 2, "blue")] = {}
    assert "unpaired" in cover_error(full, swapped, opps, seeds, "t")               # same seeds, other side
    one = {("a", 1, "blue"): {}}                                                    # one favourable pair: no verdict
    assert cover_error(one, dict(one), opps, seeds, "t") is not None
    import fm1score                                   # M1: exact opponent x seed x side schedule
    assert fm1score.schedule({"a"}, [5, 6], False) == {("a", 5, "blue"), ("a", 6, "red")}
    both = fm1score.schedule({"a"}, [5], True)
    assert both == {("a", 5, "blue"), ("a", 5, "red")}   # a panel holding only the blue games is half of it
    print("panel coverage: OK")


if __name__ == "__main__":
    main()
