# A primary lipid-mediated immune-exclusion axis and a heterogeneous LCN2/SPP1/CAF stromal state in hepatocellular carcinoma

Reproducible analysis package for the manuscript. Every anchor gene is used as a member of a
**multi-gene program or ecological state, never as a cell-type-specific single-gene marker**.
Gene-level expression and program-level enrichment are reported separately. The lipid-exclusion
program is the primary, best-replicated axis; the LCN2/SPP1/CAF stromal state is a secondary,
cohort-heterogeneous axis. The two are never presented as equally strong.

## Data resources

| Resource | Accession | Access |
|---|---|---|
| TCGA-LIHC expression (STAR-Counts) | GDC via UCSC Xena (371 primary / 50 normal / 3 recurrent) | open |
| TCGA PanCanAtlas endpoints (PFI/OS/DSS/DFI) | TCGA-CDR, Liu et al. Cell 2018 | open |
| CLCA | GSA BioProject PRJCA002666 (HRA000169 / HRA001185) | controlled (DAC HDAC000104) |
| Paired primary/recurrent Visium | E-MTAB-15756 / ERP182302 | open |
| Human HCC/ICC scRNA | GSE125449 | open |
| Multi-region spatial validation | GSE281759, 4 patients / 17 regions / 27,224 spots | open |
| Independent TTE cohorts | GSE14520 (HBV), GSE76427 (mixed), GSE10141 (HCV) | open |
| Independent scRNA | GSE149614, 10 patients / 71,915 cells | open |
| Neoadjuvant cabozantinib + nivolumab | GSE238264 (4 responders / 3 non-responders) | open |
| Mouse MASLD-HCC atlas | GSE232182 (24,298 QC cells after re-analysis) | open |

Accessions, reference builds, software versions and access dates are in `results/data_provenance.csv`
and the per-region logs. The controlled-access workflow is in `docs/CLCA_controlled_access_guide.md`.

## Program definitions (frozen across bulk and spatial analyses)

- **LIPID_CORE / LIPID_EXCLUSION:** APOC1, SCD, CD36, PLIN2, DGAT2, CYP2E1, AKR1B10
- **CD8_CYTOTOXIC:** CD8A, CD8B, PRF1, GZMA, GZMB, CCL5
- **FABP5_TAM:** FABP5, SPP1, TREM2, APOE, C1QA, C1QB, C1QC, FOLR2, CD163, MRC1
- **LCN2_BARRIER:** LCN2, SPP1, POSTN, FAP, COL1A1, COL3A1, TGFB1, LOX, MMP2
- **SLC7A11_MYELOID:** SLC7A11, MPO, ELANE, S100A8, S100A9, S100A12, FCGR3B, CSF3R, CXCR2
- **GPX4_REDOX:** GPX4, GCLC, GCLM, GSS, NQO1, TXNRD1, HMOX1

Bulk score: per-sample ranks (average ties) raised to 0.25, averaged within the gene set and z-scaled;
`LIPID_EXCLUSION = z(LIPID_CORE_score − CD8_score)`. The spatial Python build uses the same rank-based
set aggregation without the 0.25 power; this cross-platform difference and its negligible impact are
documented in `docs/CODE_AUDIT.md`.

## Pipeline map

### Foundation (`scripts/`) — TCGA, CLCA, paired Visium, mouse

- `00_download_data.py`, `download_*.py`, `parallel_download.py` — resumable GEO/ENA/GDC/Xena downloads
- `01_wgcna.R` — signed WGCNA, soft-threshold selection, TOM, module–trait correlations
- `02_cox_models.R`, `tcga_os_cox.R` — Cox models, Efron ties, Schoenfeld PH diagnostics
- `03_logistic_models.R` — complete-case and Firth logistic models (CLCA recurrence / MVI)
- `04_collinearity.py`, `vif_analysis.py` — program correlation matrix and VIF
- `05_spatial_analysis.py`, `spatial_analysis.py` — Visium program scores, Moran's I, neighbourhood enrichment
- `mouse_cluster.py`, `add_scd1.py` — mouse QC, clustering, annotation and ortholog program scores
- `make_figures.py`, `forest_endpoint_four.py` — main and endpoint-specific figure rendering

### Spatial robustness (`scripts/sensitivity/`) — five pre-specified checks on GSE281759

- `00_sensitivity_download.py`, `sens_common.py`, `run_all_sensitivity.py`
- `sens1` within-region normalisation · `sens2` patient pseudobulk/mixed model · `sens3` exclude non-tumor
- `sens4` leave-one-patient-out · `sens5` region-size weighting and kNN settings

### Causal inference (`causal/scripts/01–13`) — all negative or uncertain, reported honestly

- `01/02` cis-eQTL and FinnGen extraction · `03_mr_forward.R` two-sample and multivariable MR
- `04_coloc.R` coloc.abf · `05_mediation.R` counterfactual mediation · `09–13` OpenTargets and DepMap CRISPR

### Stage A external validation (`causal/scripts/16–35`)

- GSE14520 download/preprocess (`16–19`) and Cox (`20`, forest `21`)
- RCTD deconvolution of GSE281759 (`23/24`, integrated `32`)
- GSE149614 scRNA (`25/26/28–30`) and GSE238264 ICI response (`27/31`)
- Stage A four-panel figure (`35`)

### Multi-cohort synthesis and power (`causal/scripts/37–69`)

- GSE76427 and GSE10141 platform parsing, preprocess and Cox (`37–58`)
- `59_meta_hcc.R` random/fixed-effects pooling · `60_incremental.R` C-index, AUC, NRI/IDI
- `61` IDI/NRI test · `63_power_calc.R` Schoenfeld power · `65_figure12_meta.R` synthesis figure
- `66/67` backfill and verify · `68/69` narrative audit and synchronisation

### Audit helpers (`causal/scripts/70–72`)

- `70_full_inventory.py`, `71_image_map.py`, `72_r_parse_check.R`

## Headline results (script-generated, not estimated)

- **TCGA PFS:** LIPID univariable HR 1.304 (1.082–1.570), p = 0.0052; multivariable HR 1.277 (1.043–1.565), p = 0.0180.
- **CLCA recurrence:** LCN2_BARRIER OR 1.723 (1.232–2.465), BH q = 0.01; LIPID not significant.
- **Multi-cohort univariable pooling:** LIPID OS RE HR 1.234 (1.009–1.509), RFS RE HR 1.272 (1.056–1.532);
  LCN2 pooled effects near null with high between-cohort heterogeneity. After adjustment for age, sex and stage
  no pooled effect remains significant, and incremental C-index/AUC/NRI/IDI gains are negligible.
- **DepMap (25 liver lines):** GPX4 mean dependency −0.636, 15/25 lines dependent; LCN2 and SLC7A11 show no dependency.
- MR, colocalisation and mediation do not support a causal claim, so the manuscript restricts itself to association.

## Reproducibility

```bash
pip install -r requirements.txt
python scripts/00_download_data.py
```

R analyses require R ≥ 4.2 with the packages named in each script header. Seeds are fixed and outputs are
deterministic. Large raw/intermediate files are excluded via `.gitignore` and rebuilt locally; controlled CLCA
data must be obtained through GSA. A full static audit is provided in `docs/CODE_AUDIT.md`.

## Citation

See `CITATION.cff`. The archived releases carry permanent Zenodo DOIs:

- Latest version (v0.8.0) DOI: https://doi.org/10.5281/zenodo.25366492
- Concept DOI (always resolves to the latest version): https://doi.org/10.5281/zenodo.25144956
- Prior version DOI: https://doi.org/10.5281/zenodo.25144957

The v0.8.0 archive is stored as numbered parts. Download all `.partNN` files together
with `merge_parts.py` and run `python merge_parts.py` to reconstruct the full package.
