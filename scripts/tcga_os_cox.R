suppressPackageStartupMessages({
  library(survival); library(dplyr); library(readr)
})
set.seed(20261212)

BASE <- "C:/Users/26476/Documents/Codex/2026-12-12/hcc-x20-wgcna-ppi-cytohubba-hcc/work/hcc_steatosis_axis"
OUT <- "C:/Users/26476/Doubao/chats/2026-12-12/new-chat-6/hcc-ecology-reproducible/results/bulk"
dir.create(OUT, recursive = TRUE, showWarnings = FALSE)

SETS <- list(
  LIPID_CORE = c("APOC1","SCD","CD36","PLIN2","DGAT2","CYP2E1","AKR1B10"),
  CD8_CYTOTOXIC = c("CD8A","CD8B","PRF1","GZMA","GZMB","CCL5"),
  FABP5_TAM = c("FABP5","SPP1","TREM2","APOE","C1QA","C1QB","C1QC","FOLR2","CD163","MRC1"),
  LCN2_BARRIER = c("LCN2","SPP1","POSTN","FAP","COL1A1","COL3A1","TGFB1","LOX","MMP2"),
  SLC7A11_MYELOID = c("SLC7A11","MPO","ELANE","S100A8","S100A9","S100A12","FCGR3B","CSF3R","CXCR2"),
  GPX4_REDOX = c("GPX4","GCLC","GCLM","GSS","NQO1","TXNRD1","HMOX1")
)

score_set <- function(expr, genes) {
  genes <- intersect(genes, rownames(expr))
  ranks <- apply(expr, 2, rank, ties.method = "average")^0.25
  as.numeric(scale(colMeans(ranks[genes, , drop = FALSE], na.rm = TRUE)))
}
load_expr <- function(name) {
  expr <- as.matrix(read.delim(file.path(BASE, "data/processed", name),
                               row.names = 1, check.names = FALSE))
  expr[is.na(expr)] <- 0
  log2(expr + 1)
}
build_components <- function(expr) {
  raw <- lapply(SETS, function(g) score_set(expr, g))
  data.frame(
    sampleId = colnames(expr),
    LIPID_EXCLUSION = scale(raw$LIPID_CORE - raw$CD8_CYTOTOXIC)[, 1],
    FABP5_TAM = raw$FABP5_TAM,
    LCN2_BARRIER = raw$LCN2_BARRIER,
    SLC7A11_MYELOID = raw$SLC7A11_MYELOID,
    GPX4_REDOX = raw$GPX4_REDOX
  )
}

component_cols <- c("LIPID_EXCLUSION","FABP5_TAM","LCN2_BARRIER",
                    "SLC7A11_MYELOID","GPX4_REDOX")

tcga <- load_expr("TCGA-LIHC_expression_immuneext.tsv.gz")
comp <- build_components(tcga)

sample_clin <- read.delim(file.path(BASE,"data/metadata/TCGA-LIHC_clinical_sample_api.tsv"),
                          check.names = FALSE)
patient <- read.delim(file.path(BASE,"data/metadata/TCGA-LIHC_clinical_patient_api.tsv"),
                      check.names = FALSE)
parse_status <- function(x) ifelse(grepl("^1:", x), 1L, ifelse(grepl("^0:", x), 0L, NA_integer_))
parse_stage <- function(x) {
  x <- toupper(ifelse(is.na(x), "", x))
  o <- rep(NA_real_, length(x))
  o[grepl("STAGE I$", x)] <- 1
  o[grepl("STAGE II$", x)] <- 2
  o[grepl("STAGE III", x)] <- 3
  o[grepl("STAGE IV", x)] <- 4
  o
}

clin <- comp %>%
  left_join(sample_clin %>% select(sampleId, GRADE), by = "sampleId") %>%
  mutate(patientId = sub("-[0-9]+$", "", sampleId)) %>%
  left_join(patient, by = "patientId") %>%
  mutate(
    OS = parse_status(OS_STATUS), OS_MONTHS = as.numeric(OS_MONTHS),
    PFS = parse_status(PFS_STATUS), PFS_MONTHS = as.numeric(PFS_MONTHS),
    AGE = as.numeric(AGE), SEX_MALE = as.integer(SEX == "Male"),
    STAGE = parse_stage(AJCC_PATHOLOGIC_TUMOR_STAGE),
    GRADE = as.numeric(sub("^G", "", GRADE))
  )

run_endpoint <- function(d, time, event) {
  uni <- list()
  for (cc in component_cols) {
    f <- as.formula(paste0("Surv(", time, ",", event, ") ~ ", cc,
                           " + AGE + SEX_MALE + STAGE + GRADE"))
    fit <- coxph(f, data = d)
    s <- summary(fit)$coefficients; ci <- summary(fit)$conf.int
    uni[[cc]] <- data.frame(component = cc, HR = s[cc, "exp(coef)"],
                            lower95 = ci[cc, "lower .95"], upper95 = ci[cc, "upper .95"],
                            p = s[cc, "Pr(>|z|)"], n = nobs(fit),
                            events = fit$nevent)
  }
  fm <- as.formula(paste0("Surv(", time, ",", event, ") ~ ",
                          paste(component_cols, collapse = " + "),
                          " + AGE + SEX_MALE + STAGE + GRADE"))
  mfit <- coxph(fm, data = d)
  ms <- summary(mfit)
  multi <- data.frame(component = rownames(ms$coefficients),
                      HR = ms$coefficients[, "exp(coef)"],
                      lower95 = ms$conf.int[, "lower .95"],
                      upper95 = ms$conf.int[, "upper .95"],
                      p = ms$coefficients[, "Pr(>|z|)"])
  list(uni = bind_rows(uni), multi = multi, n = nobs(mfit), events = mfit$nevent)
}

pfs <- run_endpoint(clin, "PFS_MONTHS", "PFS")
os <- run_endpoint(clin, "OS_MONTHS", "OS")

write_tsv(pfs$uni, file.path(OUT, "tcga_pfs_univariable.tsv"))
write_tsv(pfs$multi, file.path(OUT, "tcga_pfs_multivariable.tsv"))
write_tsv(os$uni, file.path(OUT, "tcga_os_univariable.tsv"))
write_tsv(os$multi, file.path(OUT, "tcga_os_multivariable.tsv"))

cat("PFS self-check (multivariable): n =", pfs$n, "events =", pfs$events, "\n")
print(pfs$multi %>% filter(component %in% component_cols), row.names = FALSE)
cat("\nOS (adjusted univariable): n =", os$n, "events =", os$events, "\n")
print(os$uni, row.names = FALSE)
cat("\nOS multivariable (programs):\n")
print(os$multi %>% filter(component %in% component_cols), row.names = FALSE)
