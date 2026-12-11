# RP-FRAMEWORK-DATA

Data and code for *Quantifying reproducibility to support reliable geo-modelling
research*.

## Repository structure

| Directory | Contents |
| --- | --- |
| `Figures/` | Figure-generation code and supporting data |
| `simulation_experiments/` | Simulation workflows and outputs for the six evaluation scenarios in Table 1 |
| `case1/` | Rooftop photovoltaic potential assessment: reproduction and evaluation |
| `case2/` | Carbon-emission prediction: reproduction and evaluation |

The simulation folders cover Point, Sequence and Field outputs of Discrete and
Continuous types, under two experimental conditions:

- `no-noisy/`: **Condition A**, stochastic variability only.
- `has-noisy/`: **Condition B**, stochastic variability with a provenance-gap proxy.

## Installation

Use Python 3.12 and Git LFS. From the repository root:

```bash
git lfs install
git lfs pull
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-figures.txt
```

`requirements-figures.txt` covers figure generation and Case 2 evaluation.
Model-specific dependencies are imported in the reproduction notebooks.

## Figures

```bash
python Figures/generate_figures.py
```

The notebook [Figures/fig.ipynb](Figures/fig.ipynb) runs the same code. SVG, PDF
and PNG files are saved in [`Figures/generated/`](Figures/generated/).

| Figure | Content | Output |
| --- | --- | --- |
| **Fig. 2** | Runoff prediction comparison | [figure02_runoff_comparison](Figures/generated/figure02_runoff_comparison.png) |
| **Fig. 7** | Sequence consistency ranges, illustrated using synthetic repeated executions | [figure07_sequence_consistency_range](Figures/generated/figure07_sequence_consistency_range.png) |
| **Fig. 9** | Initial synthetic spatial dataset | [figure09_initial_synthetic_dataset](Figures/generated/figure09_initial_synthetic_dataset.png) |
| **Fig. 10(a–d)** | Discrete and continuous sequence and field outputs | [figure10_synthetic_outputs](Figures/generated/figure10_synthetic_outputs.png) |
| **Fig. S1** | Comparison of six binning methods | [figureS1_binning_comparison](Figures/generated/figureS1_binning_comparison.png) |

### Data sources

- **Fig. 2:** `Figures/case-comparison.xlsx` contains the CREST-derived runoff
  comparison series. The original CREST model and data are subject to access
  restrictions; the supplied workbook supports reproduction of the figure.
- **Fig. 7:** synthetic sequences comprise 200 positions and 1,000 repeated
  executions. Random seeds and plotted values are provided with the outputs.
- **Fig. 9:** a 25 × 25 Gaussian spatial field is generated with variance 1,
  length scale 3, mean 0 and random seed 100.
- **Fig. 10(a–b):** the sequence outputs are stored in
  `Figures/sequence-discrete-initial/` and `Figures/sequence-continuous-initial/`.
- **Fig. 10(c–d):** the field outputs are stored in
  `simulation_experiments/3_Field/Discrete/no-noisy/initial-out/` and
  `simulation_experiments/3_Field/Continuous/no-noisy/initial-out/`.
- **Fig. S1:** the same synthetic sample is used across the six binning methods.

## Case studies

### Case 1: rooftop photovoltaic potential assessment

- [`case1/1Reproduction.ipynb`](case1/1Reproduction.ipynb) contains the reproduction
  workflow, using the supplied data in `case1/inputs/`.
- [`case1/2Evaluation.ipynb`](case1/2Evaluation.ipynb) contains the evaluation code.
- Reproduced outputs and evaluation outputs are stored in `case1/reoutputs/`
  and `case1/evaluation-out/`, respectively.

### Case 2: carbon-emission prediction

- [`case2/1Reproduction.ipynb`](case2/1Reproduction.ipynb) contains the reproduction
  workflow; `case2/Prediction_data.xlsx` provides the source-study inputs.
- [`case2/2Evaluation.ipynb`](case2/2Evaluation.ipynb) evaluates the supplied
  original and reproduced outputs. The same evaluation can be run with:

```bash
python case2/evaluate.py
```

`case2/out/outputs.csv` contains the original sequence (`Out0`), and
`case2/out/outputs1000.csv` contains the 1,000 reproduced sequences (`Out1`–`Out1000`).
The evaluation uses position-specific min–max intervals as defined in Section
4.2.2 and computes result similarity according to Equation (4).

[`case2/evaluation-out/`](case2/evaluation-out/) contains the numerical summary,
position-specific intervals and a plot of the original sequence and consistency
ranges. The supplied data yield a result similarity of **100.00%**.

## Table correspondence

| Table | Contents and supporting files |
| --- | --- |
| **Table 1** | Simulation results under Conditions A and B; workflows and outputs in `simulation_experiments/` |
| **Table 2** | Computational tasks for Case 1 |
| **Table 3** | Computational tasks for Case 2 |
| **Table S1** | Scenario-specific consistency-range procedures |

## Running the tests

```bash
python -m unittest discover -s tests -v
```
