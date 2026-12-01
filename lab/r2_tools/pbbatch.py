"""Playback bench over many real replays (lab/FINALS_PLAN.md 11-25 "PB").
  python lab/r2_tools/pbbatch.py FILES.txt OUT.jsonl DUR WORKERS TREE [TREE ...]
FILES.txt = one real ACMI path per line. For every file x tree: our TREE flies closed loop against the foe's recorded
path (lab/r2_tools/playback.py). Row = divergence from our real path (None = the tree IS the build that flew it),
pass-1 and per-pass stats (aimlib.p1 / aimlib.passes) of the lab run and of the real file, lab end condition / HP.
Resumes: (file, tree) pairs already in OUT are skipped."""
import json
import multiprocessing as mp
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def job(a):
    real, tree, dur = a
    import playback as pb
    import aimlib
    try:
        r = pb.play(tree, real, dur)
    except Exception as e:  # noqa: BLE001 - one bad replay must not kill the batch
        return dict(file=real, tree=tree, error=repr(e))
    res = r["res"]
    return dict(file=real, tree=tree, scen=r["scen"], seed=r["seed"], side=r["side"], foe=r["foe"],
                div=pb.divergence(r["lab"], r["real"]), cond=res.condition, hp_me=res.hp_blue if r["side"] == "blue"
                else res.hp_red, hp_op=res.hp_red if r["side"] == "blue" else res.hp_blue,
                lab=aimlib.p1(r["lab"]), real=aimlib.p1(r["real"]),
                lab_passes=aimlib.passes(r["lab"]), real_passes=aimlib.passes(r["real"]))


if __name__ == "__main__":
    files, out, dur, wk = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
    trees = sys.argv[5:]
    reals = [ln.strip() for ln in open(files, encoding="utf-8") if ln.strip()]
    done = set()
    if os.path.exists(out):
        for ln in open(out, encoding="utf-8"):
            r = json.loads(ln)
            done.add((r["file"], r["tree"]))
    jobs = [(f, t, dur) for f in reals for t in trees if (f, t) not in done]
    with mp.Pool(wk) as pool, open(out, "a", encoding="utf-8") as fo:
        for r in pool.imap_unordered(job, jobs):
            fo.write(json.dumps(r, default=str) + "\n")
            fo.flush()
    print(f"{len(jobs)} jobs -> {out}")
