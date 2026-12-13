# Compartmentalized lipid-rich immune exclusion and LCN2/SPP1/CAF-linked stromal barriers in HCC

Reproducible analysis package for the manuscript. The study treats **FABP5, LCN2 and SLC7A11 as anchors of
multi-gene programs and ecological states, not as TAM/CAF-specific single-gene markers**. Gene-level expression
and program-level enrichment are reported separately.

## Data resources

| Resource | Accession | Access |
|---|---|---|
| TCGA-LIHC expression (STAR-Counts) | GDC via UCSC Xena (371 primary / 50 normal / 3 recurrent) | open |
| TCGA PanCanAtlas endpoints (PFI/OS/DSS/DFI) | TCGA-CDR, Liu et al. Cell 2018 | open |
| CLCA | GSA BioProject PRJCA002666 (HRA000169 / HRA001185) | controlled access (DAC HDAC000104) |
| Paired primary/recurrent Visium | E-MTAB-15756 / ERP182302 | open |
| Human HCC/ICC scRNA | GSE125449 | open |
| Multi-region spatial validation | GSE281759, 4 patients / 17 regions / 27,224 spots | open |
| Mouse MASLD-HCC atlas | GSE232182 (4 samples; 24,298 QC cells after re-analysis) | open |

Exact accessions, reference builds, software versions, file sizes and access dates (all public downloads
accessed 2026-12-13) are recorded in `results/data_provenance.csv`; per-region access log is in
`data/download_log.csv`. The controlled-access workflow is documented in
`docs/CLCA_controlled_access_guide.md`.

## Repository layout

- `scripts/00_download_data.py` — download public GEO/ENA files (resumable)
- `scripts/download_mouse.py` — GSE232182 mouse MASLD-HCC 10x matrices (chunked, resumable)
- `scripts/mouse_cluster.py` — QC, HVG, neighbours, Leiden, marker-based annotation (scanpy)
- `scripts/add_scd1.py` — add mouse Scd1/Scd2 ortholog program scores
- `scripts/pfi_download.py` — fetch TCGA-CDR endpoint table from GDC API
- `scripts/pfi_stats.py` / `scripts/pfi_intersection.py` — LIHC PFI event/censoring and RNA-seq intersection counts
- `scripts/download_tcga.py` — TCGA-LIHC STAR-Counts matrix from UCSC Xena (chunked)
- `scripts/download_gse125449.py` / `scripts/download_gse_matrix.py` — GSE125449 scRNA matrices
- `scripts/download_ebi.py` — E-MTAB-15756 Visium files from EBI BioStudies
- `scripts/01_wgcna.R` — signed WGCNA, soft-threshold selection, TOM, module-trait correlations
- `scripts/02_cox_models.R` — Cox models, z-scaling, Efron ties, Schoenfeld PH diagnostics
- `scripts/03_logistic_models.R` — complete-case and Firth logistic models
- `scripts/04_collinearity.py` — program correlation matrix and VIF (incl. shared-gene sensitivity analysis)
- `scripts/vif_analysis.py` — pooled (27,224 spots) and per-region VIF, Pearson/Spearman correlations
- `scripts/05_spatial_analysis.py` — Visium per-spot program scores, Moran's I, neighbourhood enrichment
- `results/` — derived tables (GSE232182 mouse, GSE281759 spatial, PFI/VIF outputs, provenance)
- `figures/` — figure-generation scripts and outputs

## Key verified outputs (script-generated, not estimated)

- **TCGA-CDR LIHC PFI**: 377 patients, 185 events / 192 censored (98 alive, 87 dead among events).
  Among the 371 patients with current STAR-Counts RNA-seq: 180 events / 191 censored; 6 CDR patients lack RNA-seq.
- **VIF** (pooled, 6 programs): all < 2.5, max FABP5_TAM = 2.306; per-region max = 1.578 — no material collinearity.
- **Mouse GSE232182**: 40,838 raw cells, 24,298 after QC, 10 cell types. Fabp5 is highest in endothelial (73.89%),
  not macrophage-specific (macrophage 43.07%); Slc7a11 is predominantly neutrophil (77.18%, macrophage only 9.38%).
  These re-analysis results directly support the program/ecological-state framing rather than cell-type-specific single genes.

## Reproducibility

```bash
pip install -r requirements.txt
python scripts/00_download_data.py
```

R analyses require R >= 4.2 with the packages listed in each script header. Random seeds are fixed; the access
date of every download is written to the provenance log. Controlled-access CLCA data cannot be redistributed
and must be obtained through the GSA process.

## Citation

See `CITATION.cff`. The version 0.2.0 release is archived on Zenodo with a permanent DOI:

> Zhang, Z. (2026). Compartmentalized lipid-rich immune exclusion and LCN2/SPP1/CAF-linked stromal barriers
> in HCC: reproducible analysis package (v0.2.0). Zenodo. https://doi.org/10.5281/zenodo.25144957

- Version DOI (this release): https://doi.org/10.5281/zenodo.25144957
- Concept DOI (all versions, always resolves to latest): https://doi.org/10.5281/zenodo.25144956
- Record page: https://zenodo.org/records/25144957
