# -*- coding: utf-8 -*-
# GSE10141 (HCV-majority, n=80, OS) independent validation. Frozen programs;
# DASL panel covers LIPID 4/7 (intersect), CD8 6/6, LCN2 9/9. No age/sex fields,
# so adjustment uses the available microvascular-invasion indicator.
suppressPackageStartupMessages(library(survival))
set.seed(20261216)

.args <- commandArgs(trailingOnly = FALSE)
.file_arg <- sub("^--file=", "", .args[grep("^--file=", .args)])
ROOTC <- normalizePath(file.path(dirname(.file_arg[1]), ".."), mustWork = FALSE)
PROC <- file.path(ROOTC, "data", "gse10141", "processed")
RESDIR <- file.path(ROOTC, "results", "gse10141")
dir.create(RESDIR, recursive = TRUE, showWarnings = FALSE)

SETS <- list(
  LIPID_CORE = c("APOC1", "SCD", "CD36", "PLIN2", "DGAT2", "CYP2E1", "AKR1B10"),
  CD8_CYTOTOXIC = c("CD8A", "CD8B", "PRF1", "GZMA", "GZMB", "CCL5"),
  LCN2_BARRIER = c("LCN2", "SPP1", "POSTN", "FAP", "COL1A1", "COL3A1",
                   "TGFB1", "LOX", "MMP2")
)

expr <- as.matrix(read.delim(file.path(PROC, "gse10141_gene_tumor.tsv"),
                             row.names = 1, check.names = FALSE))
clin <- read.delim(file.path(PROC, "gse10141_clinical_tumor.tsv"),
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
dat$MVI_POS <- ifelse(trimws(as.character(dat$MVI)) == "positive", 1L,
                      ifelse(trimws(as.character(dat$MVI)) == "negative", 0L,
                             NA_integer_))

run_cox <- function(df, component, adjusted) {
  d <- df[!is.na(df$OS_days) & !is.na(df$OS_status), ]
  cov <- ""
  if (adjusted) {
    d <- d[!is.na(d$MVI_POS), ]
    cov <- " + MVI_POS"
  }
  form <- as.formula(paste0("Surv(OS_days, OS_status) ~ ", component, cov))
  fit <- coxph(form, data = d)
  s <- summary(fit)$coefficients
  ci <- summary(fit)$conf.int
  data.frame(endpoint = "OS", component = component,
             model = if (adjusted) "adjusted_MVI" else "univariable",
             n = nrow(d), events = sum(d$OS_status == 1),
             HR = ci[component, "exp(coef)"],
             lower95 = ci[component, "lower .95"],
             upper95 = ci[component, "upper .95"],
             p = s[component, "Pr(>|z|)"],
             zph_p = tryCatch(cox.zph(fit)$table[component, "p"],
                              error = function(e) NA_real_),
             row.names = NULL)
}

rows <- list()
for (comp in c("LIPID_EXCLUSION", "LCN2_BARRIER")) {
  rows[[length(rows) + 1]] <- run_cox(dat, comp, FALSE)
  rows[[length(rows) + 1]] <- run_cox(dat, comp, TRUE)
}
out <- do.call(rbind, rows)
write.table(out, file.path(RESDIR, "gse10141_cox_validation.tsv"),
            sep = "\t", quote = FALSE, row.names = FALSE)
print(out, digits = 4)
