"""Generate numbered figures from saved data; never rerun experiment workflows."""

import argparse
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import sys

import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from consistency import data_path, evaluate_minmax

OUTPUT = ROOT / "Figures/generated"
ORIGINAL, REPRODUCED, RANGE = "#153F65", "#929CA6", "#D98522"
CATEGORIES = ["#153F65", "#4E7771", "#685677", "#777E43", "#7F4C4C"]


def export(fig, name):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for extension in ("svg", "pdf", "png"):
        fig.savefig(OUTPUT / f"{name}.{extension}", dpi=300, bbox_inches="tight")
    plt.close(fig)
    return name


def style(ax):
    ax.spines[["top", "right"]].set_visible(False)


def figure02():
    """Retain the existing saved-workbook series and smoothing settings."""
    import matplotlib.dates as mdates
    from scipy.signal import savgol_filter
    table = pd.read_excel(data_path("Figures/case-comparison.xlsx"), sheet_name="Sheet1")
    # CREST date strings contain spaces inside month/day/time fields.
    date_parts = table.iloc[50:280, 0].astype(str).str.extract(
        r"(\d{4})-\s*(\d{1,2})-\s*(\d{1,2})")
    time = pd.to_datetime(dict(year=date_parts[0], month=date_parts[1], day=date_parts[2]))
    original = savgol_filter(table.iloc[50:280, 2].round(2), 30, 8, mode="nearest")
    reproduced = savgol_filter(table.iloc[50:280, 3].round(2), 20, 9, mode="nearest")
    fig, ax = plt.subplots(figsize=(8, 3.4), layout="constrained")
    ax.plot(time, original, color=ORIGINAL, lw=1.3, label="Original")
    ax.plot(time, reproduced, color=REPRODUCED, lw=1.3, label="Reproduced")
    ax.fill_between(time, original, reproduced, color=REPRODUCED, alpha=.25, label="Difference")
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    ax.set(xlabel="Time", ylabel="Runoff prediction")
    ax.legend(frameon=False, ncol=3, fontsize=9)
    style(ax)
    return export(fig, "figure02_runoff_comparison")


def figure07():
    """Illustrative repeated sequences; sigma generates data, not the bounds."""
    x = np.linspace(0, 10, 200)
    trend = .25 + .25 * np.tanh((x - 5) / 1.6) + .08 * np.sin(1.6 * x)
    original = trend + np.random.default_rng(42).normal(0, .03, size=x.size)
    # Independent ensemble: the original curve is NOT included in the bounds.
    rng = np.random.default_rng(20261211)
    reproduced = trend[:, None] + rng.normal(0, .03, size=(x.size, 1000))
    result = evaluate_minmax(original, reproduced)
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4), layout="constrained", sharey=True)
    for r in range(5):
        axes[0].plot(x, reproduced[:, r], color=REPRODUCED, lw=1, alpha=.65,
                     label="Reproduced (5 of 1,000 shown)" if r == 0 else None)
    axes[0].plot(x, original, color=ORIGINAL, lw=1.8, label="Original")
    axes[0].set_title("(a) Original and reproduced sequences", loc="left", fontsize=12)
    axes[1].fill_between(x, result["lower"], result["upper"], color=RANGE, alpha=.30,
                         label="Consistency range (min–max)")
    axes[1].plot(x, original, color=ORIGINAL, lw=1.8, label="Original")
    # Show that the interval belongs to one corresponding sequence position.
    k = 116
    axes[1].errorbar(x[k], (result["lower"][k] + result["upper"][k]) / 2,
                     yerr=(result["upper"][k] - result["lower"][k]) / 2,
                     color=RANGE, capsize=4, lw=1.5)
    axes[1].set_title("(b) Position-specific intervals", loc="left", fontsize=12)
    for ax in axes:
        ax.set_xlabel("Sequence position, x")
        ax.legend(frameon=False, fontsize=8.5, loc="upper left")
        style(ax)
    axes[0].set_ylabel("Output value")
    name = export(fig, "figure07_sequence_consistency_range")
    pd.DataFrame({"x": x, "original": original, "lower": result["lower"],
                  "upper": result["upper"]}).to_csv(OUTPUT / f"{name}_data.csv", index=False)
    (OUTPUT / f"{name}_caption.txt").write_text(
        "Figure 7. Consistency range for sequence outputs. An independently generated "
        "original sequence is compared with position-specific intervals C(x)=[a(x),b(x)]. "
        "At each position, a(x) and b(x) are the minimum and maximum across 1,000 "
        "reproduced sequences. Five reproduced sequences are shown in (a); orange "
        "shading in (b) shows the derived intervals. Data are illustrative, not Case 2 "
        "observations. The generating trend and noise scale do not define the bounds.\n")
    return name


def figure09():
    import gstools as gs
    x = np.linspace(0, 25, 25)
    model = gs.Gaussian(dim=2, var=1, len_scale=3)
    field = gs.SRF(model, mean=0.)((x, x), mesh_type="structured", seed=100)
    fig, ax = plt.subplots(figsize=(5.5, 4.5), layout="constrained")
    image = ax.imshow(field, origin="lower", cmap="RdBu_r")
    ax.set(xlabel="Grid column", ylabel="Grid row")
    fig.colorbar(image, ax=ax, label="Synthetic attribute")
    name = export(fig, "figure09_initial_synthetic_dataset")
    # NPY avoids treating a generated artifact as an experimental CSV input.
    np.save(OUTPUT / f"{name}_data.npy", field)
    return name


def figure10():
    """Use stored original outputs, not freshly fitted stochastic models."""
    paths = [
        "Figures/sequence-discrete-initial/pred_nonoisy_initial.csv",
        "Figures/sequence-continuous-initial/pred_nonoisy_initial.csv",
        "simulation_experiments/3_Field/Discrete/no-noisy/initial-out/pred_nonoisy_initial.csv",
        "simulation_experiments/3_Field/Continuous/no-noisy/initial-out/pred_nonoisy_initial.csv",
    ]
    discrete_sequence, continuous_sequence, discrete_field, continuous_field = [
        pd.read_csv(data_path(path))["Out0"].to_numpy() for path in paths]
    if discrete_field.size != 625 or continuous_field.size != 625:
        raise ValueError("Figure 10 field outputs must contain the stored 25×25 grid.")
    fig, axes = plt.subplots(2, 2, figsize=(10, 7.2), layout="constrained")
    ax = axes[0, 0]
    positions = np.arange(1, discrete_sequence.size + 1)
    for category in np.unique(discrete_sequence):
        mask = discrete_sequence == category
        ax.scatter(positions[mask], discrete_sequence[mask], s=40,
                   color=CATEGORIES[int(category) % len(CATEGORIES)])
    ax.set(xlabel="Sequence position, x", ylabel="Category",
           yticks=np.unique(discrete_sequence))
    style(ax)
    ax = axes[0, 1]
    ax.plot(np.arange(1, continuous_sequence.size + 1), continuous_sequence,
            color=ORIGINAL, marker="o", ms=3, lw=1.5)
    ax.set(xlabel="Sequence position, x", ylabel="Output value")
    style(ax)
    ax = axes[1, 0]
    categories = np.unique(discrete_field)
    # Preserve category labels from the stored data; no relabelling or reclustering.
    palette = ListedColormap(CATEGORIES[:len(categories)])
    boundaries = np.r_[categories - .5, categories[-1] + .5]
    image = ax.imshow(discrete_field.reshape(25, 25), origin="lower", cmap=palette,
                      norm=BoundaryNorm(boundaries, len(categories)))
    fig.colorbar(image, ax=ax, ticks=categories, label="Category")
    ax.set(xlabel="Grid column", ylabel="Grid row")
    ax = axes[1, 1]
    image = ax.imshow(continuous_field.reshape(25, 25), origin="lower", cmap="RdBu_r")
    fig.colorbar(image, ax=ax, label="Output value")
    ax.set(xlabel="Grid column", ylabel="Grid row")
    for ax, title in zip(axes.ravel(), ["(a) Discrete sequence", "(b) Continuous sequence",
                                        "(c) Discrete field", "(d) Continuous field"]):
        ax.set_title(title, loc="left", fontsize=12)
    return export(fig, "figure10_synthetic_outputs")


def figureS1():
    from astropy.stats import bayesian_blocks, knuth_bin_width
    from scipy.stats import gaussian_kde
    rng = np.random.default_rng(42)
    values = np.clip(1500 + rng.gamma(shape=2., scale=25., size=1000), 1500, 1650)
    width = knuth_bin_width(values)
    knuth = np.histogram_bin_edges(values, bins=max(1, int(np.ceil(np.ptp(values) / width))))
    # Retain the original custom Scott definition (3.5*s, ddof=1).
    scott_width = 3.5 * values.std(ddof=1) * len(values) ** (-1 / 3)
    scott = np.histogram_bin_edges(values, bins=max(1, int(np.ceil(np.ptp(values) / scott_width))))
    methods = [("Square root", np.histogram_bin_edges(values, bins=int(np.ceil(np.sqrt(len(values)))))),
               ("Sturges", np.histogram_bin_edges(values, bins=int(np.ceil(np.log2(len(values)) + 1)))),
               ("Freedman–Diaconis", np.histogram_bin_edges(values, bins="fd")),
               ("Scott", scott), ("Knuth", knuth),
               ("Bayesian Blocks", bayesian_blocks(values, fitness="events", p0=.05))]
    fig, axes = plt.subplots(2, 3, figsize=(11, 6.6), layout="constrained", sharex=True)
    xs = np.linspace(values.min(), values.max(), 400)
    density = gaussian_kde(values)(xs)
    for ax, (title, edges) in zip(axes.ravel(), methods):
        _, _, patches = ax.hist(values, bins=edges, density=True, color=REPRODUCED,
                                 edgecolor="white", alpha=.55)
        index = min(np.searchsorted(edges, 1512., side="right") - 1, len(patches) - 1)
        if index >= 0:
            patches[index].set_facecolor(RANGE)
            patches[index].set_alpha(.65)
        ax.plot(xs, density, color=ORIGINAL, lw=1.4, label="KDE")
        ax.axvline(1512., color=ORIGINAL, ls="--", lw=1, label="Original value")
        ax.set(title=title, ylabel="Density", xlim=(values.min(), values.max()))
        style(ax)
    for ax in axes[1]:
        ax.set_xlabel("Output value")
    axes[0, 0].legend(frameon=False, fontsize=8)
    return export(fig, "figureS1_binning_comparison")


FIGURES = {"2": figure02, "7": figure07, "9": figure09, "10": figure10, "S1": figureS1}
INPUTS = ["Figures/case-comparison.xlsx",
          "Figures/sequence-discrete-initial/pred_nonoisy_initial.csv",
          "Figures/sequence-continuous-initial/pred_nonoisy_initial.csv",
          "simulation_experiments/3_Field/Discrete/no-noisy/initial-out/pred_nonoisy_initial.csv",
          "simulation_experiments/3_Field/Continuous/no-noisy/initial-out/pred_nonoisy_initial.csv"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figures", nargs="+", choices=FIGURES, default=list(FIGURES))
    arguments = parser.parse_args(argv)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                         "svg.fonttype": "none", "pdf.fonttype": 42})
    exported = []
    for number in arguments.figures:
        exported.append(FIGURES[number]())
        print(f"Exported Figure {number}: {exported[-1]} (SVG/PDF/PNG)")
    manifest_path = OUTPUT / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    manifest.update({"manuscript": "paper4_manuscript20261210-sendback-5300.docx",
                     "entry_point": "Figures/generate_figures.py",
                     "dependencies": {package: version(package) for package in
                                      ["numpy", "pandas", "matplotlib", "scipy", "astropy", "gstools", "openpyxl"]},
                     "source_sha256": {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
                                       for path in ["Figures/generate_figures.py", "consistency.py"]},
                     "figure07": {"ensemble_seed": 20261211, "original_seed": 42,
                                    "positions": 200, "repetitions": 1000,
                                    "bounds": "position-wise min–max; original excluded",
                                    "data_type": "illustrative synthetic sequences"}})
    manifest["exports"] = sorted(set(manifest.get("exports", []) + exported))
    paths = []
    if "2" in arguments.figures:
        paths.append(INPUTS[0])
    if "10" in arguments.figures:
        paths.extend(INPUTS[1:])
    manifest.setdefault("inputs_sha256", {}).update({
        path: hashlib.sha256(data_path(path).read_bytes()).hexdigest() for path in paths})
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
