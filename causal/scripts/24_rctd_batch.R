# -*- coding: utf-8 -*-
# Batch RCTD (full mode) over all 17 GSE281759 Visium regions, with per-region
# checkpointing so a restart skips completed regions.
suppressPackageStartupMessages({
  library(spacexr)
  library(Matrix)
})
set.seed(20261216)

.args <- commandArgs(trailingOnly = FALSE)
.file_arg <- sub("^--file=", "", .args[grep("^--file=", .args)])
ROOTC <- normalizePath(file.path(dirname(.file_arg[1]), ".."), mustWork = FALSE)
DATA125 <- normalizePath(file.path(ROOTC, "..", "..", "data", "GSE125449"),
                         mustWork = FALSE)
DATA281 <- normalizePath(file.path(ROOTC, "..", "..", "data", "GSE281759"),
                         mustWork = FALSE)
SCORE281 <- normalizePath(file.path(ROOTC, "..", "results", "GSE281759"),
                          mustWork = FALSE)
OUTDIR <- file.path(SCORE281, "rctd")
dir.create(OUTDIR, recursive = TRUE, showWarnings = FALSE)

read_10x <- function(matrix_f, feature_f, barcode_f) {
  mat <- readMM(matrix_f)
  feats <- read.delim(feature_f, header = FALSE, sep = "\t",
                      quote = "", comment.char = "")
  barc <- read.delim(barcode_f, header = FALSE, sep = "\t",
                     quote = "", comment.char = "")[[1]]
  if (nrow(mat) != nrow(feats)) mat <- t(mat)
  rownames(mat) <- feats[[2]]
  colnames(mat) <- make.unique(as.character(barc))
  mat <- as(mat, "CsparseMatrix")
  f <- factor(rownames(mat), levels = unique(rownames(mat)))
  as(as.matrix(rowsum(as.matrix(mat), f)), "CsparseMatrix")
}

build_reference <- function() {
  pieces <- list(); types_all <- c()
  for (setn in c("Set1", "Set2")) {
    m <- read_10x(
      file.path(DATA125, paste0("GSE125449_", setn, "_matrix.mtx.gz")),
      file.path(DATA125, paste0("GSE125449_", setn, "_genes.tsv.gz")),
      file.path(DATA125, paste0("GSE125449_", setn, "_barcodes.tsv.gz"))
    )
    samp <- read.delim(file.path(DATA125, paste0("GSE125449_", setn,
                    "_samples.txt.gz")), sep = "\t", quote = "")
    keep <- samp$Type != "unclassified"
    m <- m[, keep, drop = FALSE]
    types <- as.character(samp$Type[keep])
    colnames(m) <- paste(setn, colnames(m), sep = "_")
    names(types) <- colnames(m)
    pieces[[setn]] <- m
    types_all <- c(types_all, types)
  }
  g_common <- Reduce(intersect, lapply(pieces, rownames))
  counts <- do.call(cbind, lapply(pieces, function(m) m[g_common, , drop = FALSE]))
  nUMI <- colSums(counts)
  keepu <- nUMI >= 100
  Reference(counts[, keepu], factor(types_all[keepu]),
            nUMI = colSums(counts[, keepu]))
}

# region -> patient map from the existing spot score files
score_files <- list.files(SCORE281, pattern = "_spot_scores.csv$",
                         full.names = TRUE)
region_patient <- list()
for (sf in score_files) {
  d <- read.csv(sf)
  region_patient[[d$region[1]]] <- as.character(d$patient[1])
}
regions <- names(region_patient)
cat("regions to process:", length(regions), "\n")

reference <- build_reference()

for (region in regions) {
  ckpt <- file.path(OUTDIR, paste0(region, "_rctd_weights.csv"))
  if (file.exists(ckpt)) {
    cat("skip (done):", region, "\n"); next
  }
  sp <- read_10x(
    file.path(DATA281, paste0(region, "_matrix.mtx.gz")),
    file.path(DATA281, paste0(region, "_features.tsv.gz")),
    file.path(DATA281, paste0(region, "_barcodes.tsv.gz"))
  )
  pos <- read.csv(file.path(DATA281, paste0(region,
                   "_tissue_positions_list.csv.gz")), header = FALSE)
  colnames(pos) <- c("barcode", "in_tissue", "array_row", "array_col",
                     "pxl_row", "pxl_col")
  rownames(pos) <- pos$barcode
  common <- intersect(colnames(sp), pos$barcode)
  sp <- sp[, common]; pos <- pos[common, ]
  coords <- data.frame(x = pos$pxl_col, y = pos$pxl_row,
                       row.names = pos$barcode)
  spatial <- SpatialRNA(coords, sp, nUMI = colSums(sp))
  t0 <- Sys.time()
  rctd <- run.RCTD(create.RCTD(spatial, reference, max_cores = 4,
                                UMI_min = 100), doublet_mode = "full")
  w <- as.data.frame(as.matrix(rctd@results$weights))
  w$barcode <- rownames(w)
  w$region <- region
  w$patient <- region_patient[[region]]
  write.csv(w, ckpt, row.names = FALSE)
  cat("done:", region, "spots:", nrow(w),
      "elapsed:", round(as.numeric(Sys.time() - t0, units = "secs"), 1), "s\n")
}
cat("ALL REGIONS COMPLETE\n")
