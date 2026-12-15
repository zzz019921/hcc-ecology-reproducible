# -*- coding: utf-8 -*-
# Counterfactual mediation (g-computation) for a time-to-event endpoint.
# Exposure A = LIPID_CORE program; mediator M = CD8_CYTOTOXIC program (lower M =
# immune exclusion); outcome Y = TCGA PFI; covariates age/sex/stage/grade.
# Natural direct/indirect effects on the log-HR scale with bootstrap CIs.

suppressPackageStartupMessages({
  library(survival)
  library(readr)
  library(dplyr)
})
set.seed(20261215)

.args <- commandArgs(trailingOnly = FALSE)
.file_arg <- sub("^--file=", "", .args[grep("^--file=", .args)])
ROOTC <- normalizePath(file.path(dirname(.file_arg[1]), ".."), mustWork = FALSE)

BASE <- "C:/Users/26476/Documents/Codex/2026-12-12/hcc-x20-wgcna-ppi-cytohubba-hcc/work/hcc_steatosis_axis"
OUT <- file.path(ROOTC, "results")

SETS <- list(
  LIPID_CORE = c("APOC1", "SCD", "CD36", "PLIN2", "DGAT2", "CYP2E1", "AKR1B10"),
  CD8_CYTOTOXIC = c("CD8A", "CD8B", "PRF1", "GZMA", "GZMB", "CCL5")
)

score_set <- function(expr, genes) {
  genes <- intersect(genes, rownames(expr))
  ranks <- apply(expr, 2, rank, ties.method = "average")^0.25
  as.numeric(scale(colMeans(ranks[genes, , drop = FALSE], na.rm = TRUE)))
}

expr <- as.matrix(read.delim(file.path(BASE, "data/processed/TCGA-LIHC_expression_immuneext.tsv.gz"),
                             row.names  = 1, check.names = FALSE))
expr[is.na(expr)] <- 0
expr <- log2(expr + 1)

dat <- data.frame(
  sampleId = colnames(expr),
  A = score_set(expr, SETS$LIPID_CORE),
  M = score_set(expr, SETS$CD8_CYTOTOXIC)
)

sample_clin <- read.delim(file.path(BASE, "data/metadata/TCGA-LIHC_clinical_sample_api.tsv"),
                          check.names = FALSE)
patient <- read.delim(file.path(BASE, "data/metadata/TCGA-LIHC_clinical_patient_api.tsv"),
                      check.names = FALSE)
parse_status <- function(x) ifelse(grepl("^1:", x), 1L, ifelse(grepl("^0:", x), 0L, NA_integer_))
parse_stage <- function(x) {
  x <- toupper(ifelse(is.na(x), "", x))
  o <- rep(NA_real_, length(x))
  o[grepl("STAGE I$", x)] <- 1; o[grepl("STAGE II$", x)] <- 2
  o[grepl("STAGE III", x)] <- 3; o[grepl("STAGE IV", x)] <- 4
  o
}
dat <- dat %>%
  merge(sample_clin[, c("sampleId", "GRADE")], by = "sampleId") %>%
  transform(patientId = sub("-[0-9]+$", "", sampleId)) %>%
  merge(patient, by = "patientId") %>%
  transform(
    event = parse_status(PFS_STATUS), time = as.numeric(PFS_MONTHS),
    AGE = as.numeric(AGE), SEX = as.integer(SEX == "Male"),
    STAGE = parse_stage(AJCC_PATHOLOGIC_TUMOR_STAGE),
    GRADE = as.numeric(sub("^G", "", GRADE))
  )
cc <- dat[complete.cases(dat[, c("A", "M", "event", "time", "AGE", "SEX", "STAGE", "GRADE")]), ]
cat("complete cases:", nrow(cc), "events:", sum(cc$event), "\n")

# g-computation on log-HR scale; contrast a1 = +1 SD vs a0 = 0 (A is z-scaled)
gcomp <- function(d, a1 = 1, a0 = 0) {
  mfit <- lm(M ~ A + AGE + SEX + STAGE + GRADE, data = d)
  yfit <- coxph(Surv(time, event) ~ A + M + AGE + SEX + STAGE + GRADE,
                data = d, ties = "efron")
  d0 <- d; d0$A <- a0
  d1 <- d; d1$A <- a1
  M0 <- predict(mfit, newdata = d0)
  M1 <- predict(mfit, newdata = d1)

  lp <- function(Aval, Mval) {
    nd <- d; nd$A <- Aval; nd$M <- Mval
    predict(yfit, newdata = nd, type = "lp")
  }
  lp11 <- lp(a1, M1)   # exposed, mediator under exposure
  lp10 <- lp(a1, M0)   # exposed, mediator held at unexposed level
  lp00 <- lp(a0, M0)   # unexposed
  NDE <- mean(lp10 - lp00)
  NIE <- mean(lp11 - lp10)
  c(NDE = NDE, NIE = NIE, TE = NDE + NIE,
    alpha = coef(mfit)["A"], theta_M = coef(yfit)["M"], theta_A = coef(yfit)["A"])
}

point <- gcomp(cc)
B <- 1000
boots <- matrix(NA_real_, nrow = B, ncol = length(point))
colnames(boots) <- names(point)
for (b in seq_len(B)) {
  idx <- sample(seq_len(nrow(cc)), replace = TRUE)
  boots[b, ] <- gcomp(cc[idx, ])
}
ci <- apply(boots, 2, quantile, probs = c(.025, .975), na.rm = TRUE)

tab <- data.frame(
  effect = names(point), estimate = point,
  lower95 = ci[1, ], upper95 = ci[2, ], row.names = NULL
)
# HR versions and mediated proportion
eff <- tab
hr <- eff[eff$effect %in% c("NDE", "NIE", "TE"), ]
hr_out <- data.frame(
  effect = hr$effect, HR = exp(hr$estimate),
  HR_lower95 = exp(hr$lower95), HR_upper95 = exp(hr$upper95)
)
pm <- point[["NIE"]] / point[["TE"]]
pm_ci <- quantile(boots[, "NIE"] / boots[, "TE"], c(.025, .975), na.rm = TRUE)

write_tsv(hr_out, file.path(OUT, "mediation_effects.tsv"))
write_tsv(tab, file.path(OUT, "mediation_loghr.tsv"))
write_tsv(data.frame(mediated_proportion = pm, lower95 = pm_ci[1], upper95 = pm_ci[2]),
          file.path(OUT, "mediation_proportion.tsv"))

cat("\n=== Path coefficients ===\n")
print(point[c("alpha", "theta_A", "theta_M")])
cat("\n=== Effects (HR per +1 SD LIPID_CORE) ===\n")
print(hr_out, row.names = FALSE)
cat(sprintf("\nMediated proportion: %.3f (95%% CI %.3f to %.3f)\n",
            pm, pm_ci[1], pm_ci[2]))
