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


if __name__ == "__main__":
    main()
