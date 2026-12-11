# Validation of the min–max synchronization

Baseline: public commit `a68fa539e0773e7817f381ffb3c8e02110daa0f8`.
Manuscript reference: `paper4_manuscript20261210-sendback-5300.docx`.

## Checked results

| Check | Result |
| --- | --- |
| Case 2, saved original and 1,000 reproduced sequences | 8 corresponding positions; min–max result similarity **1.0 (100.00%)** |
| Simulation continuous sequence, Condition A (`no-noisy`) | 25 positions × 1,000 repetitions; **100.00%** |
| Simulation continuous sequence, Condition B (`has-noisy`) | 25 positions × 1,000 repetitions; **76.00%** |
| Numerical regression tests | Corresponding-position comparison, inclusive bounds, exclusion of original/index columns, rejection of nonfinite or mismatched arrays |
| Notebook execution | Current figure notebook, compatibility notebook and Case 2 evaluation executed from their own directories without code-cell errors |
| Automatic figures | Figures 2, 7, 9, 10 and S1 plus the unnumbered Case 2 diagnostic exported as SVG/PDF/PNG and visually inspected |

The original CSVs remain unchanged. In the authoring environment, selected LFS
objects were downloaded into an ignored cache and verified against the SHA256
in each tracked pointer. Generated CSVs under `Figures/generated/` and
`case2/evaluation-out/` are new derived artifacts.

The earlier Case 2 code reported 100% using a normality-dependent ±2s/IQR rule
and an any-position membership check. The revised 100% comes from corresponding
positions under the min–max rule and Equation (4). Equality of those displayed
percentages does not make the old and new interval definitions equivalent.

Figure 7 is a deterministic illustrative example, not a recalculation of Case 2.
Its original curve retains seed 42. A separate seed 20261211 generates 1,000
reproduced sequences; only those reproduced values define its min–max bounds.
No additional trend test is performed. Figure 10 reads the saved original
outputs instead of fitting fresh random forests or clustering models while
plotting. No 1,000-execution workflow was rerun for this synchronization.

## Separate legacy issues left outside this change

These are not fixed implicitly, because they may change reported results and
need a dedicated table/figure validation:

- Some discrete sequence/field and Case 1 loops begin at row 1 and omit the first
  actual position. The correct denominator and the corresponding paper values
  must be checked together.
- The discrete-point Condition B frequency calculation can include a CSV index
  column. Some discrete-point code also hardcodes the original category or
  canonicalizes cluster labels after extracting a single point; those steps
  require a separate validation of category correspondence.
- Continuous-point bin selection needs explicit handling of the empirical
  maximum endpoint. This synchronization does not revise those point scores.
- The Supplementary Table S1 in the supplied Word file still contains earlier
  observed-category-set and trend/pattern wording. Its manual text needs to
  agree with the current singleton-category and local-interval definitions.

Consequently, this update validates the changed Case 2 calculation and sequence
range illustration; it does not certify every historical notebook or regenerate
Table 1/Fig. 11. Case 1 scores, the remaining simulation scores, conventional
metrics, manually authored draw.io/PowerPoint figures and Word files are unchanged.
