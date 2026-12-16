# -*- coding: utf-8 -*-
# Minimal repro for ID.INRI to see the real error and correct the call.
suppressPackageStartupMessages({library(survival); library(survIDINRI)})
set.seed(20261216)

.args <- commandArgs(trailingOnly = FALSE)
.file_arg <- sub("^--file=", "", .args[grep("^--file=", .args)])
ROOTC <- normalizePath(file.path(dirname(.file_arg[1]), ".."), mustWork = FALSE)

proc <- file.path(ROOTC, "data", "gse14520", "processed")
expr <- as.matrix(read.delim(file.path(proc, "gse14520_gene_tumor.tsv"),
                             row.names = 1, check.names = FALSE))
clin <- read.delim(file.path(proc, "gse14520_clinical_tumor.tsv"),
                   check.names = FALSE)
rownames(clin) <- clin$GSM

# simple synthetic standardized predictor for the call mechanics
x <- data.frame(time = clin$RFS_months, event = clin$RFS_status,
                AGE = as.numeric(clin$Age),
                MALE = ifelse(clin$Gender == "M", 1, 0))
x <- x[complete.cases(x), ]
x$z <- rnorm(nrow(x))
fbase <- coxph(Surv(time, event) ~ AGE + MALE, data = x, x = TRUE)
fext <- coxph(Surv(time, event) ~ AGE + MALE + z, data = x, x = TRUE)
print(t0 <- quantile(x$time[x$event == 1], .5))
indata <- cbind(x$time, x$event)
cat("--- IDI.INF with covariate matrices ---\n")
cov0 <- as.matrix(x[, c("AGE", "MALE")])
cov1 <- as.matrix(x[, c("AGE", "MALE", "z")])
res <- tryCatch(
  IDI.INF(indata, covs0 = cov0, covs1 = cov1, t0 = as.numeric(t0),
          npert = 300, seed1 = 20261216),
  error = function(e) paste("ERROR:", conditionMessage(e)))
print(class(res))
if (is.character(res)) {
  print(res)
} else {
  print(names(res))
  print(res$m1)
  print(res$m2)
}
