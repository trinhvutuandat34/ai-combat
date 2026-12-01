"""Generic 'disengage and return' opponent family (lab/R4_PLAN.md 11-15 22:10, cycle 51). Not a stand-in for any
team: a diverse set of strong base trees (hard mirrors, hard non-lineage archetypes, our own tree) gets ONE extra
top-priority node - after the first close merge (range < 800 ft, latched) extend away until `t_end` s of game time
(the engine caps extend at 60 s / game), level or climbing; then the base tree re-engages however it normally does.
  python lab/r2_tools/mk_runner.py   -> lab/archetypes/run1/*.yaml + lab/archetypes/run1.txt"""
import os, yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BASES = ["lab/archetypes/adv7_v/adv_10.yaml", "lab/archetypes/mut7_v/mut_10.yaml", "lab/archetypes/adv7_v/adv_02.yaml",
         "lab/archetypes/rf7_v/rf_09.yaml", "lab/archetypes/bf7_v/bf_05.yaml", "lab/archetypes/adv7_v/adv_17.yaml",
         "lab/archetypes/mx8/mx_22.yaml", "lab/archetypes/mx8/mx_41.yaml", "lab/archetypes/mx8/mx_51.yaml",
         "lab/archetypes/mx8/mx_24.yaml", "lab/archetypes/mx8/mx_39.yaml", "my_agents/_sweep/r4/c23_dl2dn.yaml"]
VARIANTS = [(50, 0), (50, 4000), (80, 0), (80, 4000)]  # (extend until game time [s], climb aim [ft above own altitude])


def runner_node(t_end, climb):
    latch = {"commit": {"name": "run_merged", "duration_s": 300.0, "cooldown_s": 0.0,
                        "child": {"sequence": [{"condition": {"name": "merged", "range_ft": 800}},
                                               {"action": {"pursuit": "pure", "name": "run_flag"}}]}}}
    return {"sequence": [latch, {"inverter": {"condition": {"name": "elapsed", "min_s": float(t_end)}}},
                         {"action": {"pursuit": "extend", "aim_above_ft": climb, "name": "run_away"}}]}


def main():
    out = os.path.join(ROOT, "lab", "archetypes", "run1")
    os.makedirs(out, exist_ok=True)
    lines, n = ["# disengage-and-return family (lab/r2_tools/mk_runner.py): 12 strong bases x (extend until 50 / 80 s) x (level / climb 4,000 ft)"], 0
    for b in BASES:
        for t_end, climb in VARIANTS:
            t = yaml.safe_load(open(os.path.join(ROOT, b), encoding="utf-8"))
            n += 1
            tag = f"RUN_{os.path.basename(b)[:-5].upper()}_T{t_end}_{'CLIMB' if climb else 'LEVEL'}"
            t["agent_name"] = tag
            t["selector"].insert(0, runner_node(t_end, climb))
            p = f"lab/archetypes/run1/run_{n:02d}.yaml"
            with open(os.path.join(ROOT, p), "w", encoding="utf-8", newline="\n") as f:
                f.write(f"# {tag}: {b} + extend after the first merge until {t_end} s, aim {climb} ft above\n")
                yaml.safe_dump(t, f, sort_keys=False)
            lines.append(f"{p}  # {tag}")
    open(os.path.join(ROOT, "lab", "archetypes", "run1.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print(n, "runners written")


if __name__ == "__main__":
    main()
