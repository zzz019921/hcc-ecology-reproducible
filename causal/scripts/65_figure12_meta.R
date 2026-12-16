# -*- coding: utf-8 -*-
# Figure 12: 2x2 meta-analysis forest panels (OS/RFS x LIPID/LCN2), univariable.
suppressPackageStartupMessages(library(metafor))
set.seed(20261216)

.args <- commandArgs(trailingOnly = FALSE)
.file_arg <- sub("^--file=", "", .args[grep("^--file=", .args)])
ROOTC <- normalizePath(file.path(dirname(.file_arg[1]), ".."), mustWork = FALSE)
RESDIR <- file.path(ROOTC, "results", "meta")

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
d <- d[d$model %in% c("univariable", "M0"), ]
d$yi <- log(d$HR)
d$sei <- (log(d$upper95) - log(d$lower95)) / (2 * qnorm(.975))

png(file.path(RESDIR, "Figure12_meta_forest_2x2.png"),
    width = 3000, height = 2600, res = 300)
par(mfrow = c(2, 2), mar = c(4.5, 7, 4, 2), oma = c(0, 0, 2, 0))
panels <- list(c("OS", "LIPID_EXCLUSION"), c("OS", "LCN2_BARRIER"),
               c("RFS", "LIPID_EXCLUSION"), c("RFS", "LCN2_BARRIER"))
for (sp in panels) {
  sub <- d[d$endpoint == sp[1] & d$component == sp[2], ]
  sub <- sub[order(sub$HR), ]
  re <- rma(yi = sub$yi, sei = sub$sei, method = "DL")
  forest(re, transf = exp, slab = sub$cohort, xlab = "Hazard ratio (per 1 SD)",
         mlab = "Pooled (RE)", cex = .9, header = "Cohort")
  title(main = paste0(sp[1], " — ", sp[2]), cex.main = 1.05)
}
mtext("Multi-cohort random-effects meta-analysis (univariable)", outer = TRUE,
      cex = 1.15, font = 2)
dev.off()
cat("DONE\n")
