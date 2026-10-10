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


if __name__ == "__main__":
    main()
