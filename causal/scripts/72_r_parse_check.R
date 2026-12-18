root <- commandArgs(trailingOnly = TRUE)[1]
files <- list.files(root, pattern = "\\.R$", recursive = TRUE, full.names = TRUE)
files <- files[!grepl("node_modules", files)]
bad <- 0
for (f in files) {
  out <- tryCatch(parse(f), error = function(e) e)
  if (inherits(out, "error")) {
    bad <- bad + 1
    cat("R FAIL:", basename(f), "-", conditionMessage(out), "\n")
  }
}
cat("R files checked:", length(files), "failures:", bad, "\n")
