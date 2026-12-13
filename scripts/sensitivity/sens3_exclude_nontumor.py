# -*- coding: utf-8 -*-
"""Sensitivity 3: drop the A009N non-tumor region.

Re-ranks genes globally on the remaining 16 regions and recomputes per-region
means/Moran and patient pseudobulk, then tests whether rankings and effect
directions survive removal of the only non-tumor region.
"""
import os
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import sens_common as sc

OUT = sc.SENS_OUT
regions16 = [r for r in sc.META if r != "A009N"]

base = sc.add_program_scores(sc.build_big(), "global")
excl = sc.add_program_scores(sc.build_big(regions16), "global")
print("baseline spots:", len(base), "| excluding A009N spots:", len(excl))

base_reg = sc.region_program_table(base).set_index("region")
excl_reg = sc.region_program_table(excl).set_index("region")

rows = []
for region in regions16:
    for pname in sc.PROGRAM_NAMES:
        rows.append({
            "region": region, "program": pname,
            "baseline_mean": base_reg.loc[region, pname + "_mean"],
            "excluded_mean": excl_reg.loc[region, pname + "_mean"],
            "baseline_moranI": base_reg.loc[region, pname + "_moranI"],
            "excluded_moranI": excl_reg.loc[region, pname + "_moranI"],
            "baseline_p": base_reg.loc[region, pname + "_moran_p"],
            "excluded_p": excl_reg.loc[region, pname + "_moran_p"]})
reg_df = pd.DataFrame(rows)
reg_df.to_csv(os.path.join(OUT, "sens3_exclude_nontumor_region.csv"), index=False)

# patient pseudobulk comparison
def patient_pb(big):
    return big.groupby(["patient", "recurrence"])[sc.PROGRAM_NAMES].mean().reset_index()

pb0 = patient_pb(base).set_index("patient")
pb1 = patient_pb(excl).set_index("patient")
prows = []
for patient in sorted(base.patient.unique()):
    for pname in sc.PROGRAM_NAMES:
        prows.append({"patient": patient, "program": pname,
                      "baseline": pb0.loc[patient, pname],
                      "excluded": pb1.loc[patient, pname]})
pat_df = pd.DataFrame(prows)
pat_df.to_csv(os.path.join(OUT, "sens3_patient.csv"), index=False)

# ranking concordance per program across the 16 retained regions
rank_rows = []
for pname in sc.PROGRAM_NAMES:
    sub = reg_df[reg_df.program == pname]
    r_mean, _ = spearmanr(sub.baseline_mean, sub.excluded_mean)
    r_moran, _ = spearmanr(sub.baseline_moranI, sub.excluded_moranI)
    rank_rows.append({"program": pname, "spearman_region_mean": r_mean,
                      "spearman_moranI": r_moran})
rank_df = pd.DataFrame(rank_rows)
rank_df.to_csv(os.path.join(OUT, "sens3_ranking_concordance.csv"), index=False)

reg_df["mean_abs_diff"] = (reg_df.baseline_mean - reg_df.excluded_mean).abs()
reg_df["moran_abs_diff"] = (reg_df.baseline_moranI - reg_df.excluded_moranI).abs()
with open(os.path.join(OUT, "sens3_summary.txt"), "w", encoding="utf-8") as fh:
    fh.write(f"retained regions: {len(regions16)}\n")
    fh.write(f"region-mean Spearman min: {rank_df.spearman_region_mean.min():.6f}\n")
    fh.write(f"Moran Spearman min: {rank_df.spearman_moranI.min():.6f}\n")
    fh.write(f"mean abs diff (region means) max: {reg_df.mean_abs_diff.max():.6f}\n")
    fh.write(f"moran abs diff max: {reg_df.moran_abs_diff.max():.6f}\n")
    fh.write("patient pseudobulk max abs change: "
             f"{(pat_df.baseline - pat_df.excluded).abs().max():.6f}\n")
print(rank_df.to_string(index=False))
print("SENS3 SAVED")
