# Complete-case and Firth logistic models for CLCA recurrence and MVI.
# Required packages: logistf
library(logistf)

dat <- read.csv("results/clca_analysis_table.csv")
programs <- c("LIPID_EXCLUSION", "FABP5_TAM", "LCN2_BARRIER", "SLC7A11_MYELOID", "GPX4_REDOX")
for (p in programs) dat[[p]] <- as.numeric(scale(dat[[p]]))

run_model <- function(outcome) {
  form <- as.formula(paste(outcome, "~ age + sex + stage +", paste(programs, collapse = "+")))
  cc <- dat[complete.cases(dat[, all.vars(form)]), ]           # complete-case, no imputation
  cat(outcome, "complete-case n =", nrow(cc),
      "excluded =", nrow(dat) - nrow(cc), "\n")
  # Firth penalized fit when events are sparse or separation is detected.
  fit <- logistf(form, data = cc)
  data.frame(outcome = outcome,
             program = rownames(coef(fit)),
             OR = exp(coef(fit)),
             LCI = exp(confint(fit))[, 1],
             UCI = exp(confint(fit))[, 2],
             p = fit$prob)
}

res <- rbind(run_model("recurrence"), run_model("mvi"))
write.csv(res, "results/logistic_clca.csv", row.names = FALSE)
# recurrence is binary here; if a time-to-recurrence exists, use coxph on that
# variable instead of dichotomizing (see manuscript prespecified follow-up).
