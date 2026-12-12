# Compartmentalized lipid-rich immune exclusion and LCN2/SPP1/CAF-linked stromal barriers in HCC

Reproducible analysis package for the manuscript. The study treats **FABP5, LCN2 and SLC7A11 as anchors of
multi-gene programs and ecological states, not as TAM/CAF-specific single-gene markers**. Gene-level expression
and program-level enrichment are reported separately.

## Data resources

| Resource | Accession | Access |
|---|---|---|
| TCGA-LIHC | GDC (harmonized), Pan-Cancer PFI endpoint | open |
| CLCA | GSA BioProject PRJCA002666 | controlled access (application required) |
| Paired primary/recurrent Visium | E-MTAB-15756 / ERP182302 | open |
| Human HCC scRNA | GSE125449 | open |
| Multi-region spatial validation | GSE281759 (PLANet 1.0, NCT03267641) | open |
| Mouse MASLD-HCC atlas | accession to be supplied | — |

Exact accessions, reference builds, software versions and access dates are recorded in
`docs/provenance_template.csv` and in the analysis log.

## Repository layout

- `scripts/00_download_data.py` — download public GEO/ENA files (resumable)
- `scripts/01_wgcna.R` — signed WGCNA, soft-threshold selection, TOM, module-trait correlations
- `scripts/02_cox_models.R` — Cox models, z-scaling, Efron ties, Schoenfeld PH diagnostics
- `scripts/03_logistic_models.R` — complete-case and Firth logistic models
- `scripts/04_collinearity.py` — program correlation matrix and VIF (incl. shared-gene sensitivity analysis)
- `scripts/05_spatial_analysis.py` — Visium per-spot program scores, Moran's I, neighbourhood enrichment
- `results/` — derived tables
- `figures/` — figure-generation scripts and outputs

## Reproducibility

```bash
pip install -r requirements.txt
python scripts/00_download_data.py
```

R analyses require R >= 4.2 with the packages listed in each script header. Random seeds are fixed; the access
date of every download is written to the provenance log. Controlled-access CLCA data cannot be redistributed
and must be obtained through the GSA process.

## Citation

See `CITATION.cff`. A permanent DOI is minted by archiving this repository (with a GitHub release) on Zenodo;
the DOI is inserted into the manuscript Data availability section before submission.
