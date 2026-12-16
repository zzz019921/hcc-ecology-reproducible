# -*- coding: utf-8 -*-
# Power calculation for a continuous standardized predictor in a Cox model
# (Schoenfeld 1983): required events E = (z_{1-a/2} + z_{1-b})^2 / (log HR)^2.
# Grounded in observed meta/cohort HRs; no fabricated effects. Also back-calculates
# the power available at current event counts.
set.seed(20261216)

.args <- commandArgs(trailingOnly = FALSE)
.file_arg <- sub("^--file=", "", .args[grep("^--file=", .args)])
ROOTC <- normalizePath(file.path(dirname(.file_arg[1]), ".."), mustWork = FALSE)
RESDIR <- file.path(ROOTC, "results", "power")
dir.create(RESDIR, recursive = TRUE, showWarnings = FALSE)

za <- qnorm(.975)                      # 1.96
zb <- qnorm(.80)                       # 0.8416

# observed HRs (from results/meta/meta_summary.tsv) and current independent events
scenarios <- data.frame(
  endpoint = c("OS", "OS", "RFS", "RFS", "OS", "OS", "RFS", "RFS"),
  component = c("LIPID_EXCLUSION", "LCN2_BARRIER", "LIPID_EXCLUSION",
                "LCN2_BARRIER", "LIPID_EXCLUSION", "LCN2_BARRIER",
                "LIPID_EXCLUSION", "LCN2_BARRIER"),
  model = c(rep("univariable", 4), rep("adjusted_age_sex_stage", 4)),
  HR = c(1.234, 1.008, 1.272, 1.099, 1.113, 1.136, 1.140, 1.100),
  current_events = c(110, 110, 135, 135, 78, 78, 135, 135)
)
# adjusted complete-case events: OS GSE14520 55 + GSE76427 23 = 78; RFS uses
# GSE14520 88 + GSE76427 47 = 135 (approximate pooled independent events)

req_events <- function(hr, alpha = .05, power = .8) {
  (qnorm(1 - alpha / 2) + qnorm(power))^2 / (log(hr))^2
}
current_power <- function(hr, events, alpha = .05) {
  z <- sqrt(events) * log(hr) - qnorm(1 - alpha / 2)
  pnorm(z)
}
scenarios$events_needed_80pct <- req_events(scenarios$HR)
scenarios$power_at_current <- current_power(scenarios$HR, scenarios$current_events)
scenarios$extra_events_to_80 <- pmax(0,
  ceiling(scenarios$events_needed_80pct) - scenarios$current_events)

write.table(scenarios, file.path(RESDIR, "power_calculation.tsv"),
            sep = "\t", quote = FALSE, row.names = FALSE)
print(scenarios, digits = 4)
