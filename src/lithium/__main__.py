"""python -m lithium : writes reports/, assets/rules.png and web/data.json"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import yaml

from .model import RULES, average, learn, truck

ROOT = Path(__file__).resolve().parents[2]
NAMES = {"label": "Trust the label, guess the rest", "gaps": "Trust the label, test the rest",
         "score": "Score, test the unsure ones", "all": "Test every pack"}
COSTS = [50, 150, 400]


def main() -> None:
    c = yaml.safe_load((ROOT / "config.yml").read_text())
    w = learn(c, range(9001, 9061))
    seeds = range(1, c["runs"] + 1)
    table = {f"{r}-{t}": average({**c, "test": t}, w, r, seeds) for t in COSTS for r in RULES}
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "assets").mkdir(exist_ok=True)
    (ROOT / "reports/results.json").write_text(json.dumps({"weights": w, "table": table}, indent=1))
    (ROOT / "web/data.json").write_text(json.dumps({"config": c, "score": w, "table": table, "costs": COSTS}))
    ps = [p for s in range(1, 9) for p in truck(c, s) if p["s"] == 0]
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.2))
    for iron, col, name in ((True, "#c2541b", "Iron phosphate"), (False, "#146c7c", "Nickel")):
        q = [p for p in ps if p["iron"] == iron]
        a.scatter([p["volts"] for p in q], [p["dense"] for p in q], s=16, color=col, label=name, alpha=0.75, lw=0)
    a.set(xlabel="Pack voltage (V)", ylabel="Weight in a litre (kg)")
    a.set_title("Scooter packs: voltage alone cannot tell", loc="left", fontsize=11)
    a.legend(frameon=False)
    v = [table[f"{r}-150"]["cost"] / 1000 for r in RULES]
    b.barh([NAMES[r] for r in RULES], v, color=["#9aa3a6", "#9aa3a6", "#146c7c", "#9aa3a6"], height=0.6)
    for i, x in enumerate(v):
        b.text(x + 0.8, i, f"{x:.1f}", va="center")
    b.invert_yaxis()
    b.set_xlim(0, max(v) * 1.15)
    b.set_title("Cost of mistakes and tests, thousand rupees a truck", loc="left", fontsize=11)
    for ax in (a, b):
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / "assets/rules.png", dpi=130)
    print("weights", np.round(w, 2))
    for t in COSTS:
        for r in RULES:
            print(f"{t:4} {NAMES[r]:34}", {k: round(x, 1) for k, x in table[f'{r}-{t}'].items()})


if __name__ == "__main__":
    main()
