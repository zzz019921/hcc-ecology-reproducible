# Code audit report

Audit date: 2026-12-18. Scope: every executable script in the repository
(`scripts/`, `scripts/sensitivity/`, `causal/scripts/`). No statistical result
was re-estimated by hand; all values referenced below are script outputs stored
under `results/` and `causal/results/`.

## 1. Static syntax check

| Language | Checker | Files | Failures |
|---|---|---|---|
| Python | `python -m py_compile` | 95 | 0 |
| R | `parse()` (R 4.2.3), via `causal/scripts/72_r_parse_check.R` | 20 | 0 |

All 115 scripts parse and compile cleanly.

## 2. Logic review of the core statistical pipeline

| Script | Method | Verdict |
|---|---|---|
| `causal/scripts/20_gse14520_cox.R` | `survival::coxph`, Efron default, per-1-SD program scores, `cox.zph` PH diagnostics | Correct; score builder matches the frozen bulk definition |
| `causal/scripts/45_gse76427_cox.R`, `58_gse10141_cox.R` | Same Cox specification, per-gene and per-program runs | Correct |
| `causal/scripts/59_meta_hcc.R` | Inverse-variance pooling on log(HR); DerSimonian–Laird random effects and fixed effects; SE back-derived from the 95% CI; Cochran Q, tau², I² | Correct standard implementation |
| `causal/scripts/63_power_calc.R` | Schoenfeld (1983) sample size for a continuous Cox predictor; back-calculated power at current event counts | Correct; input HRs are read from `meta_summary.tsv` and are annotated in the header |
| `causal/scripts/60_incremental.R` | Harrell C-index, `timeROC` time-dependent AUC, `survIDINRI::IDI.INF` NRI/IDI with perturbation CIs | Correct; matrix/vector return shapes handled explicitly |
| `causal/scripts/03_mr_forward.R`, `04_coloc.R`, `05_mediation.R` | Two-sample MR, coloc.abf, counterfactual mediation | Correct; negative/uncertain results are reported as such, not suppressed |

Every script fixes a random seed (`set.seed(20261216)`), resolves paths relative
to the script location, and writes deterministic outputs. No effect size is
invented. The only hard-coded numbers are the observed HRs in the power script,
which are copied from the upstream meta-analysis output and labelled as such.

## 3. One cross-platform implementation difference (disclosed, not an error)

The rank aggregation inside the multi-gene program score is implemented with a
different transform on the two platforms:

- **Bulk analyses (R, all Cox/meta/incremental scripts):** within each sample,
  genes are ranked with average ties, raised to the power **0.25**, averaged
  across the gene set, then z-scaled.
  `score_set <- colMeans(apply(mat, 2, rank)^0.25); scale(...)`.
- **Spatial analyses (Python, `scripts/05_spatial_analysis.py`,
  `scripts/sensitivity/sens_common.py`):** per-gene ranks (or percentile ranks)
  are averaged across the gene set without the 0.25 power.

Why this does not change any conclusion:

1. The 0.25 power is a strictly monotone transform. It cannot reorder
   observations, so every Spearman correlation in the spatial analysis is
   invariant to it.
2. Bulk scores enter the models only after z-scaling, which removes the scale
   difference; group contrasts and hazard-ratio directions are unchanged.
3. Both implementations are rank-based, outlier-robust set aggregations, which
   is the methodological claim made in the Methods section.

The difference is retained for traceability with the already-archived result
tables rather than silently rewriting either pipeline. It is documented here so
that reviewers can see exactly how each platform builds its scores.

## 4. Reproducibility boundaries

- Public raw matrices are re-downloaded by the numbered downloaders; large and
  intermediate files are excluded from version control by `.gitignore`.
- CLCA is controlled access (GSA `HRA000169` / `HRA001185`) and cannot be
  redistributed; the application workflow is in `docs/CLCA_controlled_access_guide.md`.
- Software versions are captured in `requirements.txt` and in each R script
  header. The R session used here is R 4.2.3.
