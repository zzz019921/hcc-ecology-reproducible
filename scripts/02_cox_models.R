# Cox models for the TCGA PFI endpoint, with z-scaling, Efron ties and PH diagnostics.
# Required packages: survival, survminer
library(survival)

dat <- read.csv("results/tcga_analysis_table.csv")
programs <- c("LIPID_EXCLUSION", "FABP5_TAM", "LCN2_BARRIER", "SLC7A11_MYELOID", "GPX4_REDOX")

# z-scale continuous predictors so HRs refer to one standard deviation.
for (v in c(programs, "age", "grade")) dat[[v]] <- as.numeric(scale(dat[[v]]))

# PFI: event = progression / locoregional recurrence / distant metastasis /
# new primary / death with tumor; censored = last contact or death without tumor.
cat("events:", sum(dat$pfi_event), "censored:", sum(dat$pfi_event == 0), "\n")

uni <- lapply(programs, function(p) {
  fit <- coxph(as.formula(paste("Surv(pfi_time, pfi_event) ~", p)), data = dat, ties = "efron")
  s <- summary(fit)$conf.int
  data.frame(program = p, HR = s[1, 1], LCI = s[1, 3], UCI = s[1, 4],
             p = summary(fit)$coefficients[1, 5])
})
write.csv(do.call(rbind, uni), "results/cox_univariable.csv", row.names = FALSE)

multi <- coxph(Surv(pfi_time, pfi_event) ~ age + sex + stage + grade +
                 LIPID_EXCLUSION + FABP5_TAM + LCN2_BARRIER + SLC7A11_MYELOID + GPX4_REDOX,
               data = dat, ties = "efron")
write.csv(summary(multi)$coefficients, "results/cox_multivariable.csv")

# Proportional hazards assumption via scaled Schoenfeld residuals.
ph <- coxph.zph(multi)
print(ph)
pdf("figures/schoenfeld_diagnostics.pdf"); print(ph); dev.off()
# Any violation (p < 0.05) -> time-transformed covariate or stratification:
# dat$p_lipid <- tt(dat$LIPID_EXCLUSION); coxph(..., tt = function(x, t, ...) x * log(t))
