# -*- coding: utf-8 -*-
# Forward two-sample cis-MR: GTEx Liver eQTL (exposure) -> FinnGen R12 HCC (outcome)
# Primary analysis: one independent lead cis-eQTL SNP per gene (Wald ratio).
# GPX4 additionally receives a multi-SNP sensitivity panel (IVW / Egger /
# weighted median / heterogeneity / pleiotropy / leave-one-out).

suppressPackageStartupMessages({
  library(data.table)
  library(TwoSampleMR)
})

.args <- commandArgs(trailingOnly = FALSE)
.file_arg <- sub("^--file=", "", .args[grep("^--file=", .args)])
SCRIPT <- normalizePath(.file_arg[1], mustWork = FALSE)
ROOT <- normalizePath(file.path(dirname(SCRIPT), ".."), mustWork = FALSE)

GENES <- c("FABP5", "LCN2", "SLC7A11", "GPX4")
NEQTL <- 208          # GTEx Liver sample size
NCASES <- 947         # FinnGen R12 HCC cases (manifest C3_HEPATOCELLU_CARC_EXALLC)
NCONTROLS <- 378749   # FinnGen R12 HCC controls
NGWAS <- NCASES + NCONTROLS  # 379696 total

read_eq <- function(g) {
  d <- fread(file.path(ROOT, "data", "cis_eqtl", paste0(g, "_cis_eQTL.tsv")))
  d
}
read_fg <- function(g) {
  d <- fread(file.path(ROOT, "data", "finngen_regions", paste0(g, "_finngen.tsv")))
  d
}

# instrument strength and explained variance for a single SNP
f_stats <- function(bx, sx) (bx / sx)^2
r2_x <- function(bx, sx, eaf) {
  # approximate R^2 of a single biallelic variant on a standardized exposure
  2 * eaf * (1 - eaf) * bx^2
}

all_primary <- list()
steiger_rows <- list()

for (g in GENES) {
  eq <- read_eq(g)
  fg <- read_fg(g)
  setorder(eq, pvalue)
  lead <- eq[1]

  exposure_dat <- data.frame(
    SNP = lead$rsid,
    beta.exposure = lead$beta,
    se.exposure = lead$se,
    effect_allele.exposure = lead$alt,
    other_allele.exposure = lead$ref,
    eaf.exposure = lead$maf,
    pval.exposure = lead$pvalue,
    chr.exposure = as.integer(lead$chromosome),
    pos.exposure = lead$position,
    id.exposure = paste0("EQ-", g),
    exposure = g,
    samplesize.exposure = NEQTL,
    stringsAsFactors = FALSE
  )
  outcome_dat <- data.frame(
    SNP = fg$rsids,
    beta.outcome = fg$beta,
    se.outcome = fg$sebeta,
    effect_allele.outcome = fg$alt,
    other_allele.outcome = fg$ref,
    eaf.outcome = fg$af_alt,
    pval.outcome = fg$pval,
    id.outcome = "FG-HCC",
    outcome = "HCC",
    samplesize.outcome = NGWAS,
    stringsAsFactors = FALSE
  )
  harm <- harmonise_data(exposure_dat, outcome_dat, action = 2)
  stopifnot(nrow(harm) >= 1)
  res <- mr(harm, method_list = c("mr_wald_ratio", "mr_ivw"))
  res <- generate_odds_ratios(res)

  F <- f_stats(lead$beta, lead$se)
  R2 <- r2_x(lead$beta, lead$se, lead$maf)
  res$gene <- g
  res$nSNP <- 1
  res$F <- F
  res$R2_exposure <- R2
  res$instrument <- lead$rsid
  res$eqtl_p <- lead$pvalue
  all_primary[[g]] <- res

  # Steiger directionality, computed manually (binary outcome needs r from log-OR)
  r_exp <- get_r_from_pn(harm$pval.exposure, NEQTL)
  r_out <- get_r_from_lor(lor = harm$beta.outcome, af = harm$eaf.outcome,
                          ncase = NCASES, ncontrol = NCONTROLS,
                          prevalence = NCASES / NGWAS)
  st <- mr_steiger2(r_exp, r_out, NEQTL, NGWAS)
  steiger_rows[[g]] <- data.frame(
    gene = g, SNP = lead$rsid,
    r2_exposure = r_exp^2,
    r2_outcome = r_out^2,
    correct_causal_direction = st$correct_causal_direction,
    steiger_p = st$steiger_test,
    stringsAsFactors = FALSE
  )
}

primary <- rbindlist(all_primary, fill = TRUE)
fwrite(primary, file.path(ROOT, "results", "mr_primary_wald.tsv"), sep = "\t")
steiger <- rbindlist(steiger_rows, fill = TRUE)
fwrite(steiger, file.path(ROOT, "results", "mr_steiger.tsv"), sep = "\t")

cat("\n=== Primary forward cis-MR (Wald ratio, OR per 1-unit higher expression) ===\n")
print(primary[, .(gene, instrument, nSNP, b, se, pval, or, or_lci95, or_uci95,
                  F, R2_exposure, eqtl_p)])
cat("\n=== Steiger directionality ===\n")
print(steiger)

# ---------------------------------------------------------------------------
# GPX4 multi-SNP sensitivity (all p<5e-8 cis-eQTL SNPs; one SuSiE credible set)
# ---------------------------------------------------------------------------
g <- "GPX4"
eq <- read_eq(g); fg <- read_fg(g)
snp_set <- eq[pvalue < 5e-8]
exp_dat <- data.frame(
  SNP = snp_set$rsid, beta.exposure = snp_set$beta, se.exposure = snp_set$se,
  effect_allele.exposure = snp_set$alt, other_allele.exposure = snp_set$ref,
  eaf.exposure = snp_set$maf, pval.exposure = snp_set$pvalue,
  chr.exposure = as.integer(snp_set$chromosome), pos.exposure = snp_set$position,
  id.exposure = "EQ-GPX4", exposure = "GPX4",
  samplesize.exposure = NEQTL, stringsAsFactors = FALSE
)
out_dat <- data.frame(
  SNP = fg$rsids, beta.outcome = fg$beta, se.outcome = fg$sebeta,
  effect_allele.outcome = fg$alt, other_allele.outcome = fg$ref,
  eaf.outcome = fg$af_alt, pval.outcome = fg$pval,
  id.outcome = "FG-HCC", outcome = "HCC",
  samplesize.outcome = NGWAS, stringsAsFactors = FALSE
)
h4 <- harmonise_data(exp_dat, out_dat, action = 2)
m4 <- mr(h4, method_list = c("mr_ivw", "mr_egger_regression",
                             "mr_weighted_median", "mr_weighted_mode",
                             "mr_two_sample_ml"))
m4 <- generate_odds_ratios(m4)
fwrite(m4, file.path(ROOT, "results", "mr_gpx4_multi_methods.tsv"), sep = "\t")

het <- mr_heterogeneity(h4)
pleio <- mr_pleiotropy_test(h4)
loo <- mr_leaveoneout(h4)
fwrite(het, file.path(ROOT, "results", "mr_gpx4_heterogeneity.tsv"), sep = "\t")
fwrite(pleio, file.path(ROOT, "results", "mr_gpx4_pleiotropy.tsv"), sep = "\t")
fwrite(loo, file.path(ROOT, "results", "mr_gpx4_leaveoneout.tsv"), sep = "\t")

cat("\n=== GPX4 multi-SNP methods (nSNP harmonised =", nrow(h4), ") ===\n")
print(as.data.table(m4)[, .(method, nsnp, b, se, pval, or, or_lci95, or_uci95)])
cat("\nHeterogeneity:\n"); print(het)
cat("\nPleiotropy (Egger intercept):\n"); print(pleio)
cat("\nLeave-one-out:\n"); print(as.data.table(loo)[, .(SNP, b, se, p)])
