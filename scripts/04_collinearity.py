#!/usr/bin/env python3
"""Program-score correlation matrix and VIF, with a shared-gene sensitivity analysis.

Inputs: a samples x programs matrix of standardized rank scores (CSV), e.g.
results/program_scores.csv. Outputs results/collinearity_*.csv.
"""
import os, sys
import numpy as np
import pandas as pd
from statsmodels.stats.outliers_influence import variance_inflation_factor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
scores = pd.read_csv(os.path.join(REPO, "results", "program_scores.csv"), index_col=0)

# FABP5_TAM and LCN2_BARRIER share SPP1 by construction; flag this explicitly.
SHARED = {"SPP1": ["FABP5_TAM", "LCN2_BARRIER"]}

def vif_table(df):
    X = df.values
    out = pd.DataFrame({
        "program": df.columns,
        "VIF": [variance_inflation_factor(X, i) for i in range(X.shape[1])],
    })
    return out

corr = scores.corr(method="spearman")
corr.to_csv(os.path.join(REPO, "results", "collinearity_correlation.csv"))
vif = vif_table(scores.dropna())
vif.to_csv(os.path.join(REPO, "results", "collinearity_vif.csv"), index=False)

# Sensitivity: recompute after removing shared genes (handled upstream by rebuilding
# program_scores_sensitivity.csv with the shared genes excluded), then re-estimate VIF.
sens_path = os.path.join(REPO, "results", "program_scores_sensitivity.csv")
if os.path.exists(sens_path):
    sens = pd.read_csv(sens_path, index_col=0)
    vif_table(sens.dropna()).to_csv(
        os.path.join(REPO, "results", "collinearity_vif_sensitivity.csv"), index=False)

flag = vif[vif["VIF"] > 5]
print("VIF > 5 (not interpreted as independent effects):")
print(flag.to_string(index=False) if not flag.empty else "none")
if (vif["VIF"] > 10).any():
    print("VIF > 10: merge programs or use ridge-penalized estimation.")
print("shared genes by construction:", SHARED)
