"""Load league result rows that belong to the CURRENT artifacts only (shared by r2score / defscore / zoocheck).

A row counts only when its candidate and opponent YAML hashes and its environment fingerprint match the files on
disk now (lab/league.py fresh_rows: same rule league.py uses to decide what to re-run; lab/env_equiv.txt
equivalences honoured). Rows written by an older version of a file, by another environment, or before provenance
existed are dropped and counted, so a renamed / edited candidate can never mix old and new results. Duplicate
fresh rows of the same game must agree (the engine is deterministic); a disagreement raises.
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "lab"))


def load(paths, scenario=None):
    """-> (fresh rows, n_stale, n_legacy). `scenario`: keep only that scenario (None keeps all)."""
    import league
    rows = []
    for path in paths:
        # league.load_rows: an incomplete LAST record (run killed mid-append) is dropped with a warning, a corrupt
        # record anywhere else raises - nothing is skipped silently
        for r in league.load_rows(path):
            if scenario is None or r.get("scenario", "neutral_duel") == scenario:
                rows.append(r)
    files = league.Files()
    fresh, stale, legacy = league.fresh_rows(rows, league.HashView(files), league.env_fingerprint())
    seen = {}
    for r in fresh:
        key = (r["cand"], r["opponent"], int(r["seed"]), r["side"], r.get("scenario", "neutral_duel"))
        # every field a scorer reads (r2score's live-game key uses time_s, WEZ times and mean ATA as tiebreaks)
        outcome = (r["tag"], r["condition"], r.get("kill"), round(r["hp_me"], 6), round(r["hp_opp"], 6),
                   round(r["time_s"], 6), round(r.get("wez_me", 0.0), 6), round(r.get("wez_opp", 0.0), 6),
                   round(r.get("ata_me", 0.0), 6), round(r.get("ata_opp", 0.0), 6))
        if key in seen and seen[key] != outcome:
            raise SystemExit(f"inconsistent duplicate rows for {key}: {seen[key]} vs {outcome}")
        seen[key] = outcome
    return fresh, stale, len(legacy)
