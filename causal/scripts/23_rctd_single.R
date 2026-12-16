# -*- coding: utf-8 -*-
# Build a spacexr Reference from GSE125449 and run RCTD on one Visium region.
suppressPackageStartupMessages({
  library(spacexr)
  library(Matrix)
})
set.seed(20261216)

.args <- commandArgs(trailingOnly = FALSE)
.file_arg <- sub("^--file=", "", .args[grep("^--file=", .args)])
ROOTC <- normalizePath(file.path(dirname(.file_arg[1]), ".."), mustWork = FALSE)
DATA125 <- file.path(ROOTC, "..", "..", "data", "GSE125449")
DATA281 <- file.path(ROOTC, "..", "..", "data", "GSE281759")
DATA125 <- normalizePath(DATA125, mustWork = FALSE)
DATA281 <- normalizePath(DATA281, mustWork = FALSE)

read_10x <- function(matrix_f, feature_f, barcode_f) {
  mat <- readMM(matrix_f)
  feats <- read.delim(feature_f, header = FALSE, sep = "\t",
                      quote = "", comment.char = "")
  barc <- read.delim(barcode_f, header = FALSE, sep = "\t",
                     quote = "", comment.char = "")[[1]]
  # mtx is features x barcodes; ensure orientation
  if (nrow(mat) != nrow(feats)) mat <- t(mat)
  rownames(mat) <- feats[[2]]   # gene symbols
  colnames(mat) <- make.unique(as.character(barc))
  mat <- as(mat, "CsparseMatrix")
  # collapse duplicate gene symbols (sum counts)
  f <- factor(rownames(mat), levels = unique(rownames(mat)))
  out <- rowsum(as.matrix(mat), f)
  as(as.matrix(out), "CsparseMatrix")
}

# ---- Reference from both GSE125449 sets ----
build_ref <- function() {
  pieces <- list()
  types_all <- c()
  for (setn in c("Set1", "Set2")) {
    m <- read_10x(
      file.path(DATA125, paste0("GSE125449_", setn, "_matrix.mtx.gz")),
      file.path(DATA125, paste0("GSE125449_", setn, "_genes.tsv.gz")),
      file.path(DATA125, paste0("GSE125449_", setn, "_barcodes.tsv.gz"))
    )
    samp <- read.delim(file.path(DATA125, paste0("GSE125449_", setn,
                    "_samples.txt.gz")), sep = "\t", quote = "")
    stopifnot(nrow(samp) == ncol(m))
    keep <- samp$Type != "unclassified"
    m <- m[, keep, drop = FALSE]
    types <- as.character(samp$Type[keep])
    colnames(m) <- paste(setn, colnames(m), sep = "_")
    names(types) <- colnames(m)
    pieces[[setn]] <- m
    types_all <- c(types_all, types)
  }
  # align to common genes across the two sets, then combine
  g_common <- Reduce(intersect, lapply(pieces, rownames))
  pieces <- lapply(pieces, function(m) m[g_common, , drop = FALSE])
  counts <- do.call(cbind, pieces)
  nUMI <- colSums(counts)
  keepu <- nUMI >= 100
  counts <- counts[, keepu]
  types_all <- factor(types_all[keepu])
  cat("reference genes:", nrow(counts), "cells:", ncol(counts),
      "cell types:", paste(levels(types_all), collapse = ", "), "\n")
  Reference(counts, types_all, nUMI = colSums(counts))
}

# rowsum-based collapse of duplicated gene symbols
rowsam <- function(mat) {
  f <- factor(rownames(mat), levels = unique(rownames(mat)))
  out <- rowsum(as.matrix(mat), f)
  as(as.matrix(out), "CsparseMatrix")
}

reference <- build_ref()

# ---- One Visium region ----
region <- "A009T1"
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
sp <- sp[, common]
pos <- pos[common, ]
coords <- data.frame(x = pos$pxl_col, y = pos$pxl_row, row.names = pos$barcode)
spatial <- SpatialRNA(coords, as(rowsam(sp), "CsparseMatrix"),
                      nUMI = colSums(sp))
cat("spatial region", region, "spots:", length(common),
    "genes:", nrow(sp), "\n")

t0 <- Sys.time()
rctd <- create.RCTD(spatial, reference, max_cores = 4, UMI_min = 100)
rctd <- run.RCTD(rctd, doublet_mode = "full")
cat("RCTD elapsed:", round(as.numeric(Sys.time() - t0, units = "secs"), 1),
    "seconds\n")
w <- rctd@results$weights
cat("weights dim:", paste(dim(w), collapse = " x "), "\n")
print(head(as.matrix(w)))
