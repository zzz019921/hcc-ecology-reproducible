invisible(capture.output(source(
  "C:/Users/26476/Doubao/chats/2026-12-12/new-chat-6/hcc-ecology-reproducible/scripts/tcga_os_cox.R")))

cat("total samples with expression:", nrow(clin), "\n")
cat("PFS non-NA:", sum(!is.na(clin$PFS)),
    "events:", sum(clin$PFS == 1, na.rm = TRUE), "\n")
cat("OS non-NA:", sum(!is.na(clin$OS)),
    "events:", sum(clin$OS == 1, na.rm = TRUE), "\n")
for (v in c("AGE", "SEX_MALE", "STAGE", "GRADE"))
  cat(v, "missing:", sum(is.na(clin[[v]])), "\n")

cc_pfs <- complete.cases(clin[, c("PFS","PFS_MONTHS","AGE","SEX_MALE","STAGE","GRADE")])
cat("PFS adjusted complete cases:", sum(cc_pfs),
    "events:", sum(clin$PFS[cc_pfs] == 1),
    "censored:", sum(clin$PFS[cc_pfs] == 0), "\n")

cc_os <- complete.cases(clin[, c("OS","OS_MONTHS","AGE","SEX_MALE","STAGE","GRADE")])
cat("OS adjusted complete cases:", sum(cc_os),
    "events:", sum(clin$OS[cc_os] == 1),
    "censored:", sum(clin$OS[cc_os] == 0), "\n")
