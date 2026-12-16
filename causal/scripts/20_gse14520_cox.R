# -*- coding: utf-8 -*-
# Independent time-to-event validation in GSE14520 (tumor only).
# Frozen programs/directions; no re-selection. Replicates the bulk score_set
# (rank^0.25, column means, z-scale). Endpoints: RFS (recurrence) and OS.
suppressPackageStartupMessages({
  library(survival)
  library(readr)
})
set.seed(20261216)

.args <- commandArgs(trailingOnly = FALSE)
.file_arg <- sub("^--file=", "", .args[grep("^--file=", .args)])
ROOTC <- normalizePath(file.path(dirname(.file_arg[1]), ".."), mustWork = FALSE)
PROC <- file.path(ROOTC, "data", "gse14520", "processed")
RESDIR <- file.path(ROOTC, "results", "gse14520")
dir.create(RESDIR, recursive = TRUE, showWarnings = FALSE)

SETS <- list(
  LIPID_CORE = c("APOC1", "SCD", "CD36", "PLIN2", "DGAT2", "CYP2E1", "AKR1B10"),
  CD8_CYTOTOXIC = c("CD8A", "CD8B", "PRF1", "GZMA", "GZMB", "CCL5"),
  LCN2_BARRIER = c("LCN2", "SPP1", "POSTN", "FAP", "COL1A1", "COL3A1",
                   "TGFB1", "LOX", "MMP2")
)

expr <- as.matrix(read.delim(file.path(PROC, "gse14520_gene_tumor.tsv"),
                             row.names = 1, check.names = FALSE))
clin <- read.delim(file.path(PROC, "gse14520_clinical_tumor.tsv"),
                   check.names = FALSE)
rownames(clin) <- clin$GSM
stopifnot(identical(colnames(expr), clin$GSM))

score_set <- function(mat, genes) {
  genes <- intersect(genes, rownames(mat))
  ranks <- apply(mat, 2, rank, ties.method = "average")^0.25
  value <- colMeans(ranks[genes, , drop = FALSE], na.rm = TRUE)
  as.numeric(scale(value))
}

lipid <- score_set(expr, SETS$LIPID_CORE)
cd8 <- score_set(expr, SETS$CD8_CYTOTOXIC)
lcn2 <- score_set(expr, SETS$LCN2_BARRIER)
dat <- data.frame(
  GSM = colnames(expr),
  LIPID_EXCLUSION = as.numeric(scale(lipid - cd8)),
  LCN2_BARRIER = lcn2,
  stringsAsFactors = FALSE
)
dat <- merge(dat, clin, by = "GSM")

# Covariate coding
dat$AGE <- as.numeric(dat$Age)
dat$MALE <- ifelse(dat$Gender == "M", 1L, 0L)
tnm <- toupper(dat$TNM)
dat$TNM_NUM <- NA_real_
dat$TNM_NUM[tnm == "I"] <- 1
dat$TNM_NUM[tnm == "II"] <- 2
dat$TNM_NUM[tnm %in% c("III", "III-IV")] <- 3
dat$TNM_NUM[tnm == "IV"] <- 4

run_cox <- function(df, time_var, event_var, component, adjusted = FALSE) {
  d <- df[!is.na(df[[time_var]]) & !is.na(df[[event_var]]), ]
  if (adjusted) {
    d <- d[!is.na(d$AGE) & !is.na(d$MALE) & !is.na(d$TNM_NUM), ]
    form <- as.formula(paste0("Surv(", time_var, ", ", event_var,
                              ") ~ ", component, " + AGE + MALE + TNM_NUM"))
  } else {
    form <- as.formula(paste0("Surv(", time_var, ", ", event_var,
                              ") ~ ", component))
  }
  fit <- coxph(form, data = d)
  s <- summary(fit)$coefficients
  ci <- summary(fit)$conf.int
  data.frame(
    endpoint = if (event_var == "RFS_status") "RFS" else "OS",
    component = component,
    model = if (adjusted) "adjusted" else "univariable",
    n = nrow(d),
    events = sum(d[[event_var]] == 1),
    HR = ci[component, "exp(coef)"],
    lower95 = ci[component, "lower .95"],
    upper95 = ci[component, "upper .95"],
    p = s[component, "Pr(>|z|)"],
    zph_p = tryCatch(cox.zph(fit)$table[component, "p"],
                     error = function(e) NA_real_),
    row.names = NULL
  )
}

rows <- list()
for (ev in list(c("RFS_months", "RFS_status"), c("OS_months", "OS_status"))) {
  for (comp in c("LIPID_EXCLUSION", "LCN2_BARRIER")) {
    rows[[length(rows) + 1]] <- run_cox(dat, ev[1], ev[2], comp, FALSE)
    rows[[length(rows) + 1]] <- run_cox(dat, ev[1], ev[2], comp, TRUE)
  }
}
out <- do.call(rbind, rows)
write_tsv(out, file.path(RESDIR, "gse14520_cox_validation.tsv"))
print(out, digits = 4)
