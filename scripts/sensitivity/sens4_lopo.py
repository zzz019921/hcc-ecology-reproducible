# -*- coding: utf-8 -*-
"""Sensitivity 4: leave-one-patient-out (LOPO).

For each of the four patients, all of its regions are removed and genes are
re-ranked globally on the remaining three patients. Per-region means/Moran and
patient pseudobulk are then compared across the baseline and every LOPO fold to
quantify dependence on any single patient.
"""
import os
import numpy as np
import pandas as pd

import sens_common as sc

OUT = sc.SENS_OUT
full_raw = sc.build_big()
patients = sorted(full_raw.patient.unique())

def scored(region_df):
    return sc.add_program_scores(region_df, "global")

# baseline + each fold, collect long-format region and patient statistics
region_long = []
patient_long = []
folds = [("none", None)] + [(f"drop_{p}", p) for p in patients]
for fold, held in folds:
    sub_raw = full_raw if held is None else full_raw[full_raw.patient != held]
    sub = scored(sub_raw)
    reg = sc.region_program_table(sub)
    for _, r in reg.iterrows():
        for pname in sc.PROGRAM_NAMES:
            region_long.append({"fold": fold, "held_out_patient": held,
                                "region": r["region"], "program": pname,
                                "mean": r[pname + "_mean"],
                                "moranI": r[pname + "_moranI"],
                                "moran_p": r[pname + "_moran_p"]})
    pb = sub.groupby(["patient", "recurrence"])[sc.PROGRAM_NAMES].mean().reset_index()
    for _, r in pb.iterrows():
        for pname in sc.PROGRAM_NAMES:
            patient_long.append({"fold": fold, "held_out_patient": held,
                                 "patient": r["patient"], "program": pname,
                                 "pseudobulk": r[pname]})
    print("fold", fold, "regions:", reg.shape[0])

rlong = pd.DataFrame(region_long)
plong = pd.DataFrame(patient_long)
rlong.to_csv(os.path.join(OUT, "sens4_lopo_region_long.csv"), index=False)
plong.to_csv(os.path.join(OUT, "sens4_lopo_patient_long.csv"), index=False)

# region stability across folds in which that region is retained (baseline + 3)
rstab = []
for region in sc.META:
    own = sc.META[region][0]
    sub = rlong[(rlong.region == region) &
                (rlong.held_out_patient != own)]
    for pname in sc.PROGRAM_NAMES:
        v = sub[sub.program == pname]
        rstab.append({"region": region, "program": pname, "n_folds": len(v),
                      "mean_min": v["mean"].min(), "mean_max": v["mean"].max(),
                      "mean_range": v["mean"].max() - v["mean"].min(),
                      "moran_min": v.moranI.min(), "moran_max": v.moranI.max(),
                      "moran_range": v.moranI.max() - v.moranI.min()})
rstab = pd.DataFrame(rstab)
rstab.to_csv(os.path.join(OUT, "sens4_region_stability.csv"), index=False)

# patient pseudobulk stability across folds where that patient is kept
pstab = []
for patient in patients:
    sub = plong[(plong.patient == patient) &
                (plong.held_out_patient != patient)]
    for pname in sc.PROGRAM_NAMES:
        v = sub[sub.program == pname]
        pstab.append({"patient": patient, "program": pname, "n_folds": len(v),
                      "pseudobulk_min": v.pseudobulk.min(),
                      "pseudobulk_max": v.pseudobulk.max(),
                      "pseudobulk_range": v.pseudobulk.max() - v.pseudobulk.min()})
pstab = pd.DataFrame(pstab)
pstab.to_csv(os.path.join(OUT, "sens4_patient_stability.csv"), index=False)

with open(os.path.join(OUT, "sens4_summary.txt"), "w", encoding="utf-8") as fh:
    fh.write(f"folds: {len(folds)} (baseline + {len(patients)} LOPO)\n")
    fh.write(f"region mean range max across folds: {rstab.mean_range.max():.6f}\n")
    fh.write(f"region Moran range max across folds: {rstab.moran_range.max():.6f}\n")
    fh.write("patient pseudobulk range max across folds: "
             f"{pstab.pseudobulk_range.max():.6f}\n")
    fh.write("note: dropping A009 leaves no non-recurrent patient, so the "
             "recurrence contrast is not estimable in that fold\n")
print("SENS4 SAVED")
