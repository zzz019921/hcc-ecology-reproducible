# -*- coding: utf-8 -*-
# Diagnostic: per-gene univariable Cox direction in GSE76427, to verify whether
# the barrier program is genuinely reversed (cohort heterogeneity) rather than
# a mapping/scoring error. Not used as single-gene claims.
suppressPackageStartupMessages(library(survival))

.args <- commandArgs(trailingOnly = FALSE)
.file_arg <- sub("^--file=", "", .args[grep("^--file=", .args)])
ROOTC <- normalizePath(file.path(dirname(.file_arg[1]), ".."), mustWork = FALSE)
PROC <- file.path(ROOTC, "data", "gse76427", "processed")
RESDIR <- file.path(ROOTC, "results", "gse76427")

expr <- as.matrix(read.delim(file.path(PROC, "gse76427_gene_tumor.tsv"),
                             row.names = 1, check.names = FALSE))
clin <- read.delim(file.path(PROC, "gse76427_clinical_tumor.tsv"),
                   check.names = FALSE)
rownames(clin) <- clin$GSM
stopifnot(identical(colnames(expr), clin$GSM))

GENES <- c("APOC1", "SCD", "CD36", "PLIN2", "DGAT2", "CYP2E1", "AKR1B10",
           "LCN2", "SPP1", "POSTN", "FAP", "COL1A1", "COL3A1", "TGFB1",
           "LOX", "MMP2", "CD8A", "GZMB", "PRF1")

one <- function(g, time_var, event_var, label) {
  d <- data.frame(t = as.numeric(clin[[time_var]]),
                  e = as.numeric(clin[[event_var]]), x = as.numeric(scale(expr[g, ])))
  d <- d[!is.na(d$t) & !is.na(d$e), ]
  fit <- coxph(Surv(t, e) ~ x, data = d)
  ci <- summary(fit)$conf.int
  data.frame(gene = g, endpoint = label, HR = ci[1, "exp(coef)"],
             lower = ci[1, "lower .95"], upper = ci[1, "upper .95"],
             p = summary(fit)$coefficients[1, "Pr(>|z|)"], row.names = NULL)
}

rows <- list()
for (g in GENES) {
  rows[[length(rows) + 1]] <- one(g, "RFS_years", "RFS_status", "RFS")
  rows[[length(rows) + 1]] <- one(g, "OS_years", "OS_status", "OS")
}
out <- do.call(rbind, rows)
write.table(out, file.path(RESDIR, "gse76427_pergene_diagnostic.tsv"),
            sep = "\t", quote = FALSE, row.names = FALSE)
print(out, digits = 3)
