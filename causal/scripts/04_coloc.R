# -*- coding: utf-8 -*-
# Bayesian colocalisation (coloc.abf) between GTEx Liver cis-eQTL and FinnGen HCC
# within each gene's cis window. PP.H4 = shared causal variant; PP.H3 = two
# distinct causal variants. Datasets are aligned on chr:pos:ref:alt.

suppressPackageStartupMessages({
  library(data.table)
  library(coloc)
})

.args <- commandArgs(trailingOnly = FALSE)
.file_arg <- sub("^--file=", "", .args[grep("^--file=", .args)])
ROOT <- normalizePath(file.path(dirname(.file_arg[1]), ".."), mustWork = FALSE)

GENES <- c("FABP5", "LCN2", "SLC7A11", "GPX4")
NCASES <- 947
NCONTROLS <- 378749
NGWAS <- NCASES + NCONTROLS
NEQTL <- 208

results <- list()
for (g in GENES) {
  eq <- fread(file.path(ROOT, "data", "cis_eqtl", paste0(g, "_cis_eQTL.tsv")))
  fg <- fread(file.path(ROOT, "data", "finngen_regions", paste0(g, "_finngen.tsv")))

  eq[, vid := paste("chr", chromosome, "_", position, "_", ref, "_", alt, sep = "")]
  fg[, vid := paste("chr", chrom, "_", pos, "_", ref, "_", alt, sep = "")]

  # keep first rsid when multiple are listed
  fg[, rsid1 := sub(",.*", "", rsids)]
  eq[, rsid1 := rsid]

  m <- merge(eq, fg, by = "vid", suffixes = c(".eq", ".fg"))
  m <- m[!is.na(beta.eq) & !is.na(se) & !is.na(beta.fg) & !is.na(sebeta)]
  m <- m[!is.na(rsid) & rsid != ""]
  m <- m[!duplicated(vid)]
  m <- m[maf > 0 & af_alt > 0 & maf < 1 & af_alt < 1]

  ds1 <- list(
    pvalues = m$pvalue, beta = m$beta.eq, varbeta = m$se^2,
    snp = m$rsid, MAF = m$maf, type = "quant", N = NEQTL
  )
  ds2 <- list(
    pvalues = m$pval, beta = m$beta.fg, varbeta = m$sebeta^2,
    snp = m$rsid, MAF = m$af_alt, type = "cc",
    s = NCASES / NGWAS, N = NGWAS
  )
  co <- coloc.abf(ds1, ds2)
  pp <- co$summary
  rows <- data.frame(
    gene = g,
    n_snp_aligned = nrow(m),
    PP.H0 = pp["PP.H0.abf"], PP.H1 = pp["PP.H1.abf"],
    PP.H2 = pp["PP.H2.abf"], PP.H3 = pp["PP.H3.abf"],
    PP.H4 = pp["PP.H4.abf"],
    top_eqtl_snp = m[which.min(pvalue), rsid],
    top_gwas_snp = m[which.min(pval), rsid]
  )
  results[[g]] <- rows
  cat("\n====", g, " n aligned =", nrow(m), "====\n")
  print(pp)
}

out <- rbindlist(results)
fwrite(out, file.path(ROOT, "results", "coloc_summary.tsv"), sep = "\t")
cat("\n=== Colocalisation summary ===\n")
print(out)
