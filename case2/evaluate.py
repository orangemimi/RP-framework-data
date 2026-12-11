"""Evaluate saved Case 2 outputs and export a plot from the same bounds."""

import json
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from consistency import evaluate_minmax, load_sequence


def main():
    original, reproduced = load_sequence("case2/out/outputs1000.csv", "case2/out/outputs.csv")
    result = evaluate_minmax(original, reproduced)
    destination = ROOT / "case2/evaluation-out"
    destination.mkdir(parents=True, exist_ok=True)
    x = np.arange(1, result["positions"] + 1)
    pd.DataFrame({
        "position": x, "original": original,
        "lower": result["lower"], "upper": result["upper"],
        "original_inside": result["original_inside"],
        "reproduced_fraction": result["reproduced_fraction"],
        "local_similarity": result["local_similarity"],
    }).to_csv(destination / "position_intervals.csv", index=False)
    summary = {k: result[k] for k in ("score", "positions", "repetitions")}
    summary.update({"method": "position-specific min–max across Out1–Out1000",
                    "percentage": 100 * result["score"]})
    (destination / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    fig, ax = plt.subplots(figsize=(8, 4.2), layout="constrained")
    ax.fill_between(x, result["lower"], result["upper"], color="#D98522", alpha=.30,
                    label="Consistency range (min–max)")
    for r in range(5):
        ax.plot(x, reproduced[:, r], color="#929CA6", lw=.9, alpha=.65,
                label="Reproduced (5 of 1,000 shown)" if r == 0 else None)
    ax.plot(x, original, color="#153F65", lw=2.2, marker="o", ms=4, label="Original")
    ax.set(xlabel="Sequence position, x", ylabel="Output value", xticks=x)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=9)
    for extension in ("svg", "pdf", "png"):
        fig.savefig(destination / f"case2_consistency_range.{extension}", dpi=300)
    plt.close(fig)
    print(f"Case 2: {result['positions']} positions × {result['repetitions']} repetitions; "
          f"result similarity = {result['score']:.6f} ({result['score']:.2%})")
    return result


if __name__ == "__main__":
    main()
