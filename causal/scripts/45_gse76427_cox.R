# -*- coding: utf-8 -*-
# GSE76427 independent TTE validation (tumor only, n=115). Frozen programs and
# directions, no re-selection. Score = rank^0.25 -> column mean -> z-scale.
# Endpoints OS and RFS (time in years). Models M0 univariable, M1 +age+sex,
# M2 +age+sex+TNM stage.
suppressPackageStartupMessages(library(survival))
set.seed(20261216)

.args <- commandArgs(trailingOnly = FALSE)
.file_arg <- sub("^--file=", "", .args[grep("^--file=", .args)])
ROOTC <- normalizePath(file.path(dirname(.file_arg[1]), ".."), mustWork = FALSE)
PROC <- file.path(ROOTC, "data", "gse76427", "processed")
RESDIR <- file.path(ROOTC, "results", "gse76427")
dir.create(RESDIR, recursive = TRUE, showWarnings = FALSE)

SETS <- list(
  LIPID_CORE = c("APOC1", "SCD", "CD36", "PLIN2", "DGAT2", "CYP2E1", "AKR1B10"),
  CD8_CYTOTOXIC = c("CD8A", "CD8B", "PRF1", "GZMA", "GZMB", "CCL5"),
  LCN2_BARRIER = c("LCN2", "SPP1", "POSTN", "FAP", "COL1A1", "COL3A1",
                   "TGFB1", "LOX", "MMP2")
)

expr <- as.matrix(read.delim(file.path(PROC, "gse76427_gene_tumor.tsv"),
                             row.names = 1, check.names = FALSE))
clin <- read.delim(file.path(PROC, "gse76427_clinical_tumor.tsv"),
                   check.names = FALSE)
rownames(clin) <- clin$GSM
stopifnot(identical(colnames(expr), clin$GSM))

score_set <- function(mat, genes) {
  genes <- intersect(genes, rownames(mat))
  ranks <- apply(mat, 2, rank, ties.method = "average")^0.25
  as.numeric(scale(colMeans(ranks[genes, , drop = FALSE], na.rm = TRUE)))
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

dat$AGE <- as.numeric(dat$Age)
dat$MALE <- ifelse(dat$Gender_code == 1, 1L, 0L)
tnm <- toupper(trimws(as.character(dat$TNM)))
dat$TNM_NUM <- NA_real_
dat$TNM_NUM[tnm == "I"] <- 1
dat$TNM_NUM[tnm == "II"] <- 2
dat$TNM_NUM[tnm %in% c("IIIA", "IIIB")] <- 3
dat$TNM_NUM[tnm %in% c("IVA", "IVB")] <- 4

run_cox <- function(df, time_var, event_var, component, model) {
  d <- df[!is.na(df[[time_var]]) & !is.na(df[[event_var]]), ]
  if (model == "M1") d <- d[!is.na(d$AGE) & !is.na(d$MALE), ]
  if (model == "M2") d <- d[!is.na(d$AGE) & !is.na(d$MALE) & !is.na(d$TNM_NUM), ]
  cov <- switch(model, M0 = "", M1 = " + AGE + MALE",
                M2 = " + AGE + MALE + TNM_NUM")
  form <- as.formula(paste0("Surv(", time_var, ", ", event_var, ") ~ ",
                            component, cov))
  fit <- coxph(form, data = d)
  s <- summary(fit)$coefficients
  ci <- summary(fit)$conf.int
  data.frame(
    endpoint = if (event_var == "RFS_status") "RFS" else "OS",
    component = component, model = model, n = nrow(d),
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
for (ev in list(c("RFS_years", "RFS_status"), c("OS_years", "OS_status"))) {
  for (comp in c("LIPID_EXCLUSION", "LCN2_BARRIER")) {
    for (m in c("M0", "M1", "M2")) {
      rows[[length(rows) + 1]] <- run_cox(dat, ev[1], ev[2], comp, m)
    }
  }
}
out <- do.call(rbind, rows)
write.table(out, file.path(RESDIR, "gse76427_cox_validation.tsv"),
            sep = "\t", quote = FALSE, row.names = FALSE)
print(out, digits = 4)
