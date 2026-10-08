"""ApexV18 baseline aliases: mk_cells.py copies rows of both stems (same policy), so lookups must accept either."""
V18_STEMS = ("SUBMIT_apex_v18", "y29")


def base_stems(base):
    """--base value -> stems to look up (the default V18 base expands to both aliases)."""
    return V18_STEMS if base in V18_STEMS else (base,)


def lookup(R, stems, *key):
    for s in stems:
        b = R.get((s,) + key)
        if b:
            return b
    return None
