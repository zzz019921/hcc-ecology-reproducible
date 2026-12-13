# -*- coding: utf-8 -*-
"""Sensitivity 2: patient-level pseudobulk and hierarchical models.

Aggregates spot scores to the patient (region-equal and spot-count-weighted)
and re-fits the recurrence contrast with (a) naive OLS, (b) patient-cluster-
robust OLS and (c) a linear mixed model with a patient random intercept (and a
region-nested variance component where it converges). With only four patients
and a single non-recurrent patient these models are reported as robustness
checks, not as stand-alone inference.
"""
import os
import warnings
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

import sens_common as sc

OUT = sc.SENS_OUT
big = sc.add_program_scores(sc.build_big(), "global")
print("tissue spots:", len(big))

# ---- patient pseudobulk: spot-weighted vs region-equal ----
pb_rows = []
for patient, dp in big.groupby("patient"):
    rec = int(dp.recurrence.iloc[0])
    n_regions = dp.region.nunique()
    n_spots = len(dp)
    for pname in sc.PROGRAM_NAMES:
        spot_w = dp[pname].mean()
        region_eq = dp.groupby("region")[pname].mean().mean()
        pb_rows.append({"patient": patient, "recurrence": rec, "program": pname,
                        "spot_weighted": spot_w, "region_equal": region_eq,
                        "n_regions": n_regions, "n_spots": n_spots})
pb = pd.DataFrame(pb_rows)
pb.to_csv(os.path.join(OUT, "sens2_patient_pseudobulk.csv"), index=False)

# ---- exact patient-level permutation contrast (1 vs 3) ----
perm_rows = []
patients = sorted(big.patient.unique())
for pname in sc.PROGRAM_NAMES:
    vals = pb[pb.program == pname].set_index("patient").spot_weighted
    rec_flag = pb[pb.program == pname].set_index("patient").recurrence
    obs = vals[rec_flag == 1].mean() - vals[rec_flag == 0].mean()
    diffs = []
    for ctrl in patients:  # each patient in turn acts as the sole non-recurrent
        d = vals[[p for p in patients if p != ctrl]].mean() - vals[ctrl]
        diffs.append(d)
    p_perm = float(np.mean(np.abs(diffs) >= np.abs(obs) - 1e-12))
    perm_rows.append({"program": pname, "recurrent_minus_nonrecurrent": obs,
                      "permutation_p": p_perm, "n_patients": len(patients)})
perm_df = pd.DataFrame(perm_rows)
perm_df.to_csv(os.path.join(OUT, "sens2_patient_permutation.csv"), index=False)

# ---- spot-level models ----
model_rows = []
for pname in sc.PROGRAM_NAMES:
    d = big[["patient", "region", "recurrence", pname]].copy()
    d = d.rename(columns={pname: "score"})
    # naive OLS
    ols = smf.ols("score ~ recurrence", d).fit()
    model_rows.append({"program": pname, "model": "OLS_naive",
                       "recurrence_coef": ols.params["recurrence"],
                       "recurrence_se": ols.bse["recurrence"],
                       "p_value": ols.pvalues["recurrence"], "note": "converged"})
    # cluster-robust OLS (clusters = patients)
    ols_c = smf.ols("score ~ recurrence", d).fit(
        cov_type="cluster", cov_kwds={"groups": d["patient"]})
    model_rows.append({"program": pname, "model": "OLS_cluster_patient",
                       "recurrence_coef": ols_c.params["recurrence"],
                       "recurrence_se": ols_c.bse["recurrence"],
                       "p_value": ols_c.pvalues["recurrence"], "note": "converged"})
    # mixed model: patient random intercept
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            mlm = smf.mixedlm("score ~ recurrence", d,
                              groups=d["patient"]).fit(reml=True)
        model_rows.append({"program": pname, "model": "LMM_patient_intercept",
                           "recurrence_coef": mlm.params["recurrence"],
                           "recurrence_se": mlm.bse["recurrence"],
                           "p_value": mlm.pvalues["recurrence"],
                           "note": f"converged; patient_var={mlm.cov_re.iloc[0, 0]:.6g}"})
    except Exception as e:
        model_rows.append({"program": pname, "model": "LMM_patient_intercept",
                           "recurrence_coef": np.nan, "recurrence_se": np.nan,
                           "p_value": np.nan, "note": f"failed: {type(e).__name__}"})
    # mixed model: patient intercept + region-nested variance component
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            mlm2 = smf.mixedlm(
                "score ~ recurrence", d, groups=d["patient"],
                vc_formula={"region": "0 + C(region)"}).fit(reml=True)
        model_rows.append({"program": pname, "model": "LMM_patient_region_nested",
                           "recurrence_coef": mlm2.params["recurrence"],
                           "recurrence_se": mlm2.bse["recurrence"],
                           "p_value": mlm2.pvalues["recurrence"],
                           "note": "converged"})
    except Exception as e:
        model_rows.append({"program": pname, "model": "LMM_patient_region_nested",
                           "recurrence_coef": np.nan, "recurrence_se": np.nan,
                           "p_value": np.nan, "note": f"failed: {type(e).__name__}"})
    print("modelled", pname)

models = pd.DataFrame(model_rows)
models.to_csv(os.path.join(OUT, "sens2_mixed_models.csv"), index=False)

with open(os.path.join(OUT, "sens2_summary.txt"), "w", encoding="utf-8") as fh:
    fh.write("pseudobulk weighting max abs difference (spot_weighted vs region_equal): "
             f"{(pb.spot_weighted - pb.region_equal).abs().max():.6f}\n")
    fh.write("patients: %d; non-recurrent patients: %d\n"
             % (len(patients), int((pb.groupby('patient').recurrence.first() == 0).sum())))
    for _, r in perm_df.iterrows():
        fh.write(f"{r.program}: effect={r.recurrent_minus_nonrecurrent:.6f}, "
                 f"permutation_p={r.permutation_p}\n")
print("SENS2 SAVED")
