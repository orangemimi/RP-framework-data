# RP-FRAMEWORK-DATA

Data and notebooks accompanying *Quantifying reproducibility to support reliable
geo-modelling research*. Figure and table numbers below follow
`paper4_manuscript20261210-sendback-5300.docx` and its current Supplementary file.

## Set up and reproduce the automatic figures

Use Python 3.12 and Git LFS. From the repository root:

```bash
git lfs install
git lfs pull
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-figures.txt
python Figures/generate_figures.py
python case2/evaluate.py
```

`requirements-figures.txt` covers saved-data evaluation and automatic figure
generation. The original model/GIS reproduction workflows have additional
dependencies in their respective notebooks.

CSV files are stored using Git LFS. A file beginning with
`version https://git-lfs.github.com/spec/v1` is a pointer, not numerical data;
fetch the LFS objects before running the notebooks. The loader also accepts a
local `.data-cache/` mirror when its bytes match the SHA256 in the LFS pointer.
That optional cache is ignored by Git and is not required after `git lfs pull`.

The plotting entry point reads saved outputs; it does not rerun or overwrite the
1,000-execution experiment datasets. It can also run one figure at a time:

```bash
python Figures/generate_figures.py --figures 7
```

Notebook users can run [Figures/fig.ipynb](Figures/fig.ipynb) from the root or
`Figures/`. [Figures/fig_updated_v2.ipynb](Figures/fig_updated_v2.ipynb) is a
compatibility entry that calls the same generator, not a second implementation.

## Current figure numbers and source files

All numbered automatic figures are exported as **SVG, PDF and 300-dpi PNG** to
[`Figures/generated/`](Figures/generated/). The generator is
[`Figures/generate_figures.py`](Figures/generate_figures.py).

| Current figure | Content and source | Export basename |
| --- | --- | --- |
| **Fig. 2** | Runoff comparison from `Figures/case-comparison.xlsx`; existing smoothing settings retained | [`figure02_runoff_comparison`](Figures/generated/figure02_runoff_comparison.png) |
| **Fig. 7** | Sequence consistency ranges from independent illustrative repeated sequences; position-wise min–max | [`figure07_sequence_consistency_range`](Figures/generated/figure07_sequence_consistency_range.png) |
| **Fig. 9** | Initial synthetic 25 × 25 spatial dataset; original GSTools setup, seed 100 | [`figure09_initial_synthetic_dataset`](Figures/generated/figure09_initial_synthetic_dataset.png) |
| **Fig. 10(a–d)** | Stored original outputs: discrete sequence, continuous sequence, discrete field, continuous field | [`figure10_synthetic_outputs`](Figures/generated/figure10_synthetic_outputs.png) |
| **Fig. S1** | Six binning methods applied to the same point-value sample | [`figureS1_binning_comparison`](Figures/generated/figureS1_binning_comparison.png) |

The current Supplementary file has **Fig. S1**. Former notebook labels such as
Fig. 6 for binning, Fig. 9(a–d) for the four output panels, and Figs. S2/S3 do not
describe the current numbering. The old generic `Figures/test.svg` is a legacy
export; use the numbered files above for the current manuscript.

**Figs. 1, 3–6, 8 and 11 are outside this automatic plotting pipeline.**
Separately authored illustrations and compositions, including draw.io and
PowerPoint figures, retain their own editable sources. This repository does not
claim to regenerate those figures. In particular, Fig. 6 is the six-scenario
consistency-range diagram, and Fig. 8 is the continuous-point result-similarity
illustration; neither is replaced by the old notebook's plotting examples.

Figure 7's [caption](Figures/generated/figure07_sequence_consistency_range_caption.txt)
and [plotted values](Figures/generated/figure07_sequence_consistency_range_data.csv)
are exported alongside the image. Its data are **illustrative**, not Case 2
observations. [`manifest.json`](Figures/generated/manifest.json) records input
hashes, generator hash, seeds and installed dependency versions.

### Figure input provenance

- **Fig. 2:** `Figures/case-comparison.xlsx` contains supplied CREST-derived
  comparison series. Restricted CREST model/data are not required to redraw
  this figure. Plotting does not attempt to rebuild the workbook.
- **Fig. 7:** independent synthetic original and reproduced sequences; original
  seed 42, reproduced-ensemble seed 20261211, 200 positions, 1,000 repetitions.
- **Fig. 9:** Gaussian spatial field with dimension 2, variance 1, length scale 3,
  mean 0, seed 100, on the original 25 × 25 grid. Exported NPY stores its values.
- **Fig. 10(a):** `Figures/sequence-discrete-initial/pred_nonoisy_initial.csv`,
  originally copied from `table2&3/2_Sequence/Discrete/no-noisy/initial-out/`.
- **Fig. 10(b):** `Figures/sequence-continuous-initial/pred_nonoisy_initial.csv`,
  originally copied from `table2&3/2_Sequence/Continuous/no-noisy/initial-out/`.
- **Fig. 10(c):** `table2&3/3_Field/Discrete/no-noisy/initial-out/pred_nonoisy_initial.csv`.
- **Fig. 10(d):** `table2&3/3_Field/Continuous/no-noisy/initial-out/pred_nonoisy_initial.csv`.
- **Fig. S1:** the same illustrative gamma sample, seed 42, is used for every
  binning method. Knuth's rule and Bayesian Blocks use Astropy.

## Consistency ranges and Case 2

| Scenario | Consistency range |
| --- | --- |
| Discrete point | Singleton containing the original category |
| Discrete sequence | Original category at each corresponding sequence position |
| Discrete field | Original category at each corresponding spatial location |
| Continuous point | Bayesian block containing the original value; empty if outside the empirical range |
| Continuous sequence | `C(x) = [min_r Out_r(x), max_r Out_r(x)]` |
| Continuous field | `C(x,y) = [min_r Out_r(x,y), max_r Out_r(x,y)]` |

For continuous sequences and fields, bounds come **only from reproduced values**.
There is no additional trend-similarity or spatial-pattern test. A trend may
generate an illustrative sequence, but `trend ± 2σ` does not define the range.

[`consistency.py`](consistency.py) implements position-wise min–max evaluation
used by revised Case 2 and Figure 7. Original values are compared only with their
corresponding intervals, never an interval at another position. `Out0` and CSV
index columns are excluded from bound construction.

Equation (4) is evaluated as the mean, across positions, of the original-value
membership indicator multiplied by the fraction of reproduced values in the
same interval. For min–max intervals, all finite reproduced values used to build
the intervals are inside them, so the score reduces to the fraction of original
values inside their corresponding intervals. It is returned on **[0, 1]** and
multiplied by 100 only for percentage display.

### Case 2 evaluation and plot

Run [`case2/2Evaluation.ipynb`](case2/2Evaluation.ipynb) or
`python case2/evaluate.py`. Inputs:

- `case2/out/outputs.csv`: original `Out0` values.
- `case2/out/outputs1000.csv`: reproduced `Out1`–`Out1000` values.

The earlier Shapiro/mean ±2s/IQR rule has been replaced with position-wise
min–max. The former any-position `.any()` comparison has also been removed.
The score and plot use the same bounds. Saved inputs give
**8 positions × 1,000 repetitions, result similarity 1.0 (100.00%)**.

Outputs in [`case2/evaluation-out/`](case2/evaluation-out/):

- [`summary.json`](case2/evaluation-out/summary.json): method, dimensions and score.
- [`position_intervals.csv`](case2/evaluation-out/position_intervals.csv): original
  values, lower/upper bounds, memberships and local similarities.
- [`case2_consistency_range.png`](case2/evaluation-out/case2_consistency_range.png)
  (also SVG/PDF): an **unnumbered diagnostic figure**, separate from Fig. 7.

Unrelated exploratory bootstrap/CCC cells from the earlier evaluation notebook
are omitted from the current Case 2 entry; their source remains in Git history.

## Tables and experimental workflows

| Current table | Repository relationship |
| --- | --- |
| **Table 1** | Simulation results for six scenarios under Conditions A and B; existing notebooks/data under the historical `table2&3/` directory |
| **Table 2** | Computational-task description for Case 1 (rooftop photovoltaic assessment); authored in the manuscript |
| **Table 3** | Computational-task description for Case 2 (carbon-emission prediction); authored in the manuscript |
| **Table S1** | Scenario-specific procedure descriptions; authored in the Supplementary file |

The directory name `table2&3/` is retained to preserve existing paths. It now
corresponds to **Table 1**, not current Tables 2 and 3. Subdirectories use
Point/Sequence/Field × Continuous/Discrete; `no-noisy/` is **Condition A:
stochastic variability only**, and `has-noisy/` is **Condition B: stochastic
variability with a provenance-gap proxy**.

Simulation continuous-sequence and continuous-field scoring already used local
min–max bounds. This synchronization does not change those experimental scores,
rerun their stochastic workflows, or revise conventional metrics. Other legacy
scoring issues require separate validation before regenerating Table 1 or
Fig. 11; see [`VALIDATION.md`](VALIDATION.md).

- `case1/1Reproduction.ipynb`: original Case 1 reproduction workflow, with outputs
  in `case1/reoutputs/`. `case1/2Evaluation.ipynb` contains its existing evaluation
  and exports `case1/evaluation-out/heatmap.svg` and `heatmap_discrete.svg`.
  These diagnostics are not assigned a current main-manuscript figure number.
- `case2/1Reproduction.ipynb`: original Case 2 reproduction workflow, with outputs
  in `case2/out/`; `Prediction_data.xlsx` holds supplied source-study inputs.
  Rerunning this stochastic workflow is optional when evaluating saved outputs.

## Validation

```bash
python -m unittest discover -s tests -v
```

The validation record distinguishes Case 2 synchronization from unresolved issues
in other historical evaluation notebooks. Manually authored draw.io/PowerPoint
assets and the Word manuscript are not modified by the scripts.
