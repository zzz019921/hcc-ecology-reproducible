# -*- coding: utf-8 -*-
# Incremental predictive value of the frozen programs over a clinical base model
# (age + sex + TNM stage). Reports Harrell C-index (and delta), time-dependent
# AUC (timeROC), and integrated NRI/IDI (survIDINRI) with perturbation CIs.
suppressPackageStartupMessages({
  library(survival); library(timeROC); library(survIDINRI)
})
set.seed(20261216)

.args <- commandArgs(trailingOnly = FALSE)
.file_arg <- sub("^--file=", "", .args[grep("^--file=", .args)])
ROOTC <- normalizePath(file.path(dirname(.file_arg[1]), ".."), mustWork = FALSE)
RESDIR <- file.path(ROOTC, "results", "incremental")
dir.create(RESDIR, recursive = TRUE, showWarnings = FALSE)

SETS <- list(
  LIPID_CORE = c("APOC1", "SCD", "CD36", "PLIN2", "DGAT2", "CYP2E1", "AKR1B10"),
  CD8_CYTOTOXIC = c("CD8A", "CD8B", "PRF1", "GZMA", "GZMB", "CCL5"),
  LCN2_BARRIER = c("LCN2", "SPP1", "POSTN", "FAP", "COL1A1", "COL3A1",
                   "TGFB1", "LOX", "MMP2")
)

score_set <- function(mat, genes) {
  genes <- intersect(genes, rownames(mat))
  ranks <- apply(mat, 2, rank, ties.method = "average")^0.25
  as.numeric(scale(colMeans(ranks[genes, , drop = FALSE], na.rm = TRUE)))
}

# Robust extraction that tolerates matrix (rows x 4) or named-vector result shapes
pick <- function(m, idx) {
  if (is.null(m)) return(NA_real_)
  if (is.matrix(m)) {
    if (nrow(m) >= 1 && ncol(m) >= idx) return(m[1, idx])
    return(NA_real_)
  }
  if (is.vector(m) && length(m) >= idx) return(as.numeric(m[idx]))
  NA_real_
}

build_dat <- function(proc_dir, cohort, time_unit_months) {
  expr <- as.matrix(read.delim(file.path(ROOTC, "data", proc_dir,
                                         if (cohort == "GSE14520")
                                           "gse14520_gene_tumor.tsv"
                                         else "gse76427_gene_tumor.tsv"),
                               row.names = 1, check.names = FALSE))
  clin <- read.delim(file.path(ROOTC, "data", proc_dir,
                               if (cohort == "GSE14520")
                                 "gse14520_clinical_tumor.tsv"
                               else "gse76427_clinical_tumor.tsv"),
                     check.names = FALSE)
  rownames(clin) <- clin$GSM
  stopifnot(identical(colnames(expr), clin$GSM))
  lipid <- score_set(expr, SETS$LIPID_CORE)
  cd8 <- score_set(expr, SETS$CD8_CYTOTOXIC)
  lcn2 <- score_set(expr, SETS$LCN2_BARRIER)
  d <- data.frame(
    GSM = colnames(expr),
    LIPID_EXCLUSION = as.numeric(scale(lipid - cd8)),
    LCN2_BARRIER = lcn2, stringsAsFactors = FALSE)
  d <- merge(d, clin, by = "GSM")
  d
}

analyze <- function(d, time_var, event_var, comp, t_points, cohort, endpoint) {
  need <- c(time_var, event_var, "AGE", "MALE", "TNM_NUM", comp)
  x <- d[!is.na(d[[time_var]]) & !is.na(d[[event_var]]) &
         !is.na(d$AGE) & !is.na(d$MALE) & !is.na(d$TNM_NUM),
       c(time_var, event_var, "AGE", "MALE", "TNM_NUM", comp)]
  names(x)[1:2] <- c("time", "event")
  fbase <- coxph(Surv(time, event) ~ AGE + MALE + TNM_NUM, data = x, x = TRUE)
  fext <- coxph(as.formula(paste0("Surv(time, event) ~ AGE + MALE + TNM_NUM + ",
                                  comp)), data = x, x = TRUE)
  c_base <- summary(fbase)$concordance[1]
  c_ext <- summary(fext)$concordance[1]

  # time-dependent AUC
  roc_b <- timeROC(x$time, x$event, marker = fbase$linear.predictors,
                   cause = 1, times = t_points, iid = FALSE)
  roc_e <- timeROC(x$time, x$event, marker = fext$linear.predictors,
                   cause = 1, times = t_points, iid = FALSE)

  # integrated NRI / IDI at the last time point (2-column TTE data; design matrices)
  indata <- cbind(x$time, x$event)
  covs0 <- as.matrix(x[, c("AGE", "MALE", "TNM_NUM")])
  covs1 <- as.matrix(x[, c("AGE", "MALE", "TNM_NUM", comp)])
  idinri <- tryCatch(
    IDI.INF(indata, covs0 = covs0, covs1 = covs1,
            t0 = t_points[length(t_points)], npert = 500, seed1 = 20261216),
    error = function(e) NULL)

  rows <- list()
  for (j in seq_along(t_points)) {
    rows[[length(rows) + 1]] <- data.frame(
      cohort = cohort, endpoint = endpoint, component = comp,
      t = t_points[j], n = nrow(x), events = sum(x$event == 1),
      C_base = c_base, C_ext = c_ext, delta_C = c_ext - c_base,
      AUC_base = roc_b$AUC[j], AUC_ext = roc_e$AUC[j],
      delta_AUC = roc_e$AUC[j] - roc_b$AUC[j],
      NRI = pick(idinri$m2, 1), NRI_p = pick(idinri$m2, 4),
      IDI = pick(idinri$m1, 1), IDI_p = pick(idinri$m1, 4),
      row.names = NULL)
  }
  do.call(rbind, rows)
}

all_rows <- list()

# GSE14520 (months): complete-case age/sex/TNM coding
d1 <- build_dat("gse14520/processed", "GSE14520", TRUE)
d1$AGE <- as.numeric(d1$Age); d1$MALE <- ifelse(d1$Gender == "M", 1L, 0L)
tnm <- toupper(d1$TNM); d1$TNM_NUM <- NA_real_
d1$TNM_NUM[tnm == "I"] <- 1; d1$TNM_NUM[tnm == "II"] <- 2
d1$TNM_NUM[tnm %in% c("III", "III-IV")] <- 3; d1$TNM_NUM[tnm == "IV"] <- 4
for (comp in c("LIPID_EXCLUSION", "LCN2_BARRIER")) {
  all_rows[[length(all_rows) + 1]] <- analyze(
    d1, "RFS_months", "RFS_status", comp, c(12, 24, 36), "GSE14520", "RFS")
  all_rows[[length(all_rows) + 1]] <- analyze(
    d1, "OS_months", "OS_status", comp, c(12, 24, 36), "GSE14520", "OS")
}

# GSE76427 (years -> months)
d2 <- build_dat("gse76427/processed", "GSE76427", FALSE)
d2$AGE <- as.numeric(d2$Age); d2$MALE <- ifelse(d2$Gender_code == 1, 1L, 0L)
d2$RFS_months <- d2$RFS_years * 12; d2$OS_months <- d2$OS_years * 12
tnm2 <- toupper(trimws(d2$TNM)); d2$TNM_NUM <- NA_real_
d2$TNM_NUM[tnm2 == "I"] <- 1; d2$TNM_NUM[tnm2 == "II"] <- 2
d2$TNM_NUM[tnm2 %in% c("IIIA", "IIIB")] <- 3
d2$TNM_NUM[tnm2 %in% c("IVA", "IVB")] <- 4
for (comp in c("LIPID_EXCLUSION", "LCN2_BARRIER")) {
  all_rows[[length(all_rows) + 1]] <- analyze(
    d2, "RFS_months", "RFS_status", comp, c(12, 24, 36), "GSE76427", "RFS")
  all_rows[[length(all_rows) + 1]] <- analyze(
    d2, "OS_months", "OS_status", comp, c(12, 24, 36), "GSE76427", "OS")
}

out <- do.call(rbind, all_rows)
write.table(out, file.path(RESDIR, "incremental_metrics.tsv"), sep = "\t",
            quote = FALSE, row.names = FALSE)
print(out, digits = 3)
