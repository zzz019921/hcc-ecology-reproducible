# -*- coding: utf-8 -*-
# Random- and fixed-effects meta-analysis of per-1-SD hazard ratios across the
# independent HCC tumor cohorts (frozen programs). Inverse-variance pooling on
# log(HR); reports pooled HR, Cochran Q, tau^2 and I^2. No fabricated inputs.
suppressPackageStartupMessages({library(metafor); library(ggplot2)})
set.seed(20261216)

.args <- commandArgs(trailingOnly = FALSE)
.file_arg <- sub("^--file=", "", .args[grep("^--file=", .args)])
ROOTC <- normalizePath(file.path(dirname(.file_arg[1]), ".."), mustWork = FALSE)
RESDIR <- file.path(ROOTC, "results", "meta")
dir.create(RESDIR, recursive = TRUE, showWarnings = FALSE)

read_cox <- function(path, cohort) {
  d <- read.delim(path, check.names = FALSE)
  d$cohort <- cohort
  d
}
d <- do.call(rbind, list(
  read_cox(file.path(ROOTC, "results", "gse14520", "gse14520_cox_validation.tsv"),
           "GSE14520 (HBV)"),
  read_cox(file.path(ROOTC, "results", "gse76427", "gse76427_cox_validation.tsv"),
           "GSE76427 (mixed)"),
  read_cox(file.path(ROOTC, "results", "gse10141", "gse10141_cox_validation.tsv"),
           "GSE10141 (HCV)")
))
# normalize model labels
d$model_class <- ifelse(d$model %in% c("univariable", "M0"), "univariable",
                 ifelse(d$model %in% c("adjusted", "M2"), "adjusted_age_sex_stage",
                 ifelse(d$model == "M1", "adjusted_age_sex",
                 ifelse(d$model == "adjusted_MVI", "adjusted_MVI", d$model))))
d$yi <- log(d$HR)
d$sei <- (log(d$upper95) - log(d$lower95)) / (2 * qnorm(.975))

pool_one <- function(sub, label) {
  sub <- sub[order(sub$cohort), ]
  re <- rma(yi = sub$yi, sei = sub$sei, method = "DL", knha = FALSE)
  fe <- rma(yi = sub$yi, sei = sub$sei, method = "FE")
  data.frame(
    stratum = label, k = nrow(sub),
    RE_HR = exp(re$b), RE_lower = exp(re$ci.lb), RE_upper = exp(re$ci.ub),
    RE_p = re$pval, tau2 = re$tau2, I2 = re$I2, Q = re$QE, Qp = re$QEp,
    FE_HR = exp(fe$b), FE_lower = exp(fe$ci.lb), FE_upper = exp(fe$ci.ub),
    FE_p = fe$pval, row.names = NULL)
}

specs <- list(
  c("OS", "LIPID_EXCLUSION", "univariable"),
  c("OS", "LCN2_BARRIER", "univariable"),
  c("RFS", "LIPID_EXCLUSION", "univariable"),
  c("RFS", "LCN2_BARRIER", "univariable"),
  c("OS", "LIPID_EXCLUSION", "adjusted_age_sex_stage"),
  c("OS", "LCN2_BARRIER", "adjusted_age_sex_stage"),
  c("RFS", "LIPID_EXCLUSION", "adjusted_age_sex_stage"),
  c("RFS", "LCN2_BARRIER", "adjusted_age_sex_stage")
)
rows <- list()
for (sp in specs) {
  sub <- d[d$endpoint == sp[1] & d$component == sp[2] &
           d$model_class == sp[3], ]
  if (nrow(sub) >= 2) {
    rows[[length(rows) + 1]] <- pool_one(sub, paste(sp, collapse = " | "))
  }
}
out <- do.call(rbind, rows)
write.table(out, file.path(RESDIR, "meta_summary.tsv"), sep = "\t",
            quote = FALSE, row.names = FALSE)
print(out, digits = 4)

# Forest plot: univariable OS, both components (all three cohorts)
make_forest <- function(endpoint, comp, fname) {
  sub <- d[d$endpoint == endpoint & d$component == comp &
           d$model_class == "univariable", ]
  re <- rma(yi = sub$yi, sei = sub$sei, method = "DL")
  png(file.path(RESDIR, fname), width = 2400, height = 1500, res = 300)
  par(mar = c(4, 4, 3, 2))
  forest(re, transf = exp, slab = sub$cohort, xlab = "Hazard ratio (per 1 SD)",
         mlab = "Random-effects pooled estimate",
         header = "Cohort", cex = .9,
         order = order(sub$HR))
  title(main = paste0(endpoint, " — ", comp, " (univariable)"), cex.main = 1.0)
  dev.off()
}
make_forest("OS", "LIPID_EXCLUSION", "meta_forest_OS_LIPID.png")
make_forest("OS", "LCN2_BARRIER", "meta_forest_OS_LCN2.png")
make_forest("RFS", "LIPID_EXCLUSION", "meta_forest_RFS_LIPID.png")
make_forest("RFS", "LCN2_BARRIER", "meta_forest_RFS_LCN2.png")
cat("DONE\n")
