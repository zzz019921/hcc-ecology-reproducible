# -*- coding: utf-8 -*-
"""Formal patient-level statistics for GSE281759.

This is the canonical patient-level output (distinct from the sensitivity
folder). It recomputes everything from the in-tissue spot scores so the
numbers are fully reproducible, and reports:
  - patient_level_profile.csv      one row per patient x program (two weighting
                                   schemes, region counts, patient Moran's I)
  - patient_recurrence_contrast.csv exact 1-vs-3 permutation contrast
  - patient_direction_by_patient.csv each recurrent patient versus the single
                                   non-recurrent patient, with sign and a
                                   direction-concordance count
  - patient_level_summary.txt      human-readable summary
All values are computed from data; nothing is estimated or hard-coded.
"""
import os
import sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "sensitivity"))
import sens_common as sc  # noqa: E402

OUT = sc.OUT  # results/GSE281759
big = sc.add_program_scores(sc.build_big(), "global")
print("in-tissue spots:", len(big), "patients:", big.patient.nunique())

# region-level means / Moran needed for region-equal aggregation
region_rows = []
for region, s in big.groupby("region"):
    s = s.reset_index(drop=True)
    coords = s[["x", "y"]].values
    rec = {"region": region, "patient": sc.META[region][0],
           "recurrence": sc.META[region][2], "n_spots": len(s)}
    for pname in sc.PROGRAM_NAMES:
        rec[pname + "_mean"] = s[pname].mean()
        st = sc.moran_full(s[pname].values, coords, k=6)
        rec[pname + "_moranI"] = st["moranI"]
    region_rows.append(rec)
reg_df = pd.DataFrame(region_rows)

# ---------- 1. canonical patient-level profile (long) ----------
profile_rows = []
for patient, dp in big.groupby("patient"):
    recurrence = int(dp.recurrence.iloc[0])
    n_regions = dp.region.nunique()
    n_spots = len(dp)
    for pname in sc.PROGRAM_NAMES:
        spot_w = dp[pname].mean()
        region_eq = dp.groupby("region")[pname].mean().mean()
        pat_moran = reg_df[reg_df.patient == patient][pname + "_moranI"].mean()
        profile_rows.append({
            "patient": patient, "recurrence": recurrence,
            "n_regions": n_regions, "n_spots": n_spots, "program": pname,
            "pseudobulk_spot_weighted": spot_w,
            "pseudobulk_region_equal": region_eq,
            "patient_moranI_region_equal": pat_moran})
profile = pd.DataFrame(profile_rows)
profile.to_csv(os.path.join(OUT, "patient_level_profile.csv"), index=False)

# ---------- 2. exact 1-vs-3 permutation contrast ----------
patients = sorted(big.patient.unique())
contrast_rows = []
for pname in sc.PROGRAM_NAMES:
    d = profile[profile.program == pname].set_index("patient")
    for weight_col, tag in [("pseudobulk_spot_weighted", "spot_weighted"),
                           ("pseudobulk_region_equal", "region_equal")]:
        vals = d[weight_col]
        rec_flag = d.recurrence
        obs = vals[rec_flag == 1].mean() - vals[rec_flag == 0].mean()
        diffs = []
        for ctrl in patients:
            diffs.append(vals[[p for p in patients if p != ctrl]].mean() - vals[ctrl])
        p_perm = float(np.mean(np.abs(diffs) >= np.abs(obs) - 1e-12))
        contrast_rows.append({"program": pname, "weighting": tag,
                              "recurrent_minus_nonrecurrent": obs,
                              "permutation_p": p_perm,
                              "n_patients": len(patients),
                              "n_recurrent": int((rec_flag == 1).sum())})
contrast = pd.DataFrame(contrast_rows)
contrast.to_csv(os.path.join(OUT, "patient_recurrence_contrast.csv"), index=False)

# ---------- 3. per-patient direction versus the single non-recurrent patient ----------
nr_patient = patients[[i for i, p in enumerate(patients)
                       if int(profile[profile.patient == p].recurrence.iloc[0]) == 0][0]]
dir_rows = []
for pname in sc.PROGRAM_NAMES:
    base = profile[(profile.patient == nr_patient) &
                   (profile.program == pname)].pseudobulk_region_equal.iloc[0]
    n_concordant = 0
    for patient in patients:
        if patient == nr_patient:
            continue
        v = profile[(profile.patient == patient) &
                    (profile.program == pname)].pseudobulk_region_equal.iloc[0]
        delta = v - base
        sign = "higher" if delta > 0 else "lower"
        if delta > 0:
            n_concordant += 1
        dir_rows.append({"program": pname, "reference_nonrecurrent": nr_patient,
                         "recurrent_patient": patient,
                         "delta_region_equal": delta, "direction": sign})
    n_rec = len(patients) - 1
    dir_rows.append({"program": pname, "reference_nonrecurrent": nr_patient,
                     "recurrent_patient": "CONCORDANCE",
                     "delta_region_equal": n_concordant / n_rec,
                     "direction": "%d/%d recurrent patients higher" % (n_concordant, n_rec)})
direction = pd.DataFrame(dir_rows)
direction.to_csv(os.path.join(OUT, "patient_direction_by_patient.csv"), index=False)

# ---------- 4. summary ----------
with open(os.path.join(OUT, "patient_level_summary.txt"), "w", encoding="utf-8") as fh:
    fh.write("patients: %d (non-recurrent: %d, recurrent: %d)\n"
             % (len(patients), 1, len(patients) - 1))
    fh.write("total in-tissue spots: %d\n" % len(big))
    wmax = (profile.pseudobulk_spot_weighted - profile.pseudobulk_region_equal).abs().max()
    fh.write("max abs difference between weighting schemes: %.6f\n" % wmax)
    fh.write("\nExact 1-vs-3 permutation contrast (region-equal):\n")
    for _, r in contrast[contrast.weighting == "region_equal"].iterrows():
        fh.write("  %s: effect=%+.4f, permutation_p=%.3f\n"
                 % (r.program, r.recurrent_minus_nonrecurrent, r.permutation_p))
    fh.write("\nDirection concordance (recurrent patients higher than %s):\n" % nr_patient)
    for pname in sc.PROGRAM_NAMES:
        rec = direction[(direction.program == pname) &
                        (direction.recurrent_patient == "CONCORDANCE")].direction.iloc[0]
        fh.write("  %s: %s\n" % (pname, rec))
print("PATIENT-LEVEL OUTPUTS SAVED to", OUT)
