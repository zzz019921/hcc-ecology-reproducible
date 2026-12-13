# -*- coding: utf-8 -*-
"""Sensitivity 5: region-size weighting and neighbourhood definition.

Part A compares unweighted (region-equal) and spot-count-weighted aggregation.
Part B recomputes Moran's I under k-NN graphs with k = 4, 6, 8, 12 and under a
data-derived fixed-distance (hex-grid) neighbour graph, addressing the concern
that a forced 6-NN graph may be inappropriate at region boundaries.
"""
import os
import numpy as np
import pandas as pd
from esda.moran import Moran

import sens_common as sc

OUT = sc.SENS_OUT
big = sc.add_program_scores(sc.build_big(), "global")
print("tissue spots:", len(big))

# ---- Part A: weighting ----
wrows = []
for pname in sc.PROGRAM_NAMES:
    region_means = big.groupby("region")[pname].mean()
    wrows.append({
        "program": pname,
        "unweighted_region_equal": region_means.mean(),
        "spot_count_weighted": big[pname].mean(),
        "abs_difference": abs(region_means.mean() - big[pname].mean())})
weight_df = pd.DataFrame(wrows)
weight_df.to_csv(os.path.join(OUT, "sens5_weighting.csv"), index=False)

# patient-level weighting
prows = []
for patient, dp in big.groupby("patient"):
    for pname in sc.PROGRAM_NAMES:
        eq = dp.groupby("region")[pname].mean().mean()
        sw = dp[pname].mean()
        prows.append({"patient": patient, "program": pname,
                      "region_equal": eq, "spot_weighted": sw,
                      "abs_difference": abs(eq - sw)})
pat_weight = pd.DataFrame(prows)
pat_weight.to_csv(os.path.join(OUT, "sens5_patient_weighting.csv"), index=False)

# ---- Part B: neighbourhood schemes ----
K_VALUES = [4, 6, 8, 12]
nrows = []
for region, s in big.groupby("region"):
    s = s.reset_index(drop=True)
    coords = s[["x", "y"]].values
    for pname in sc.PROGRAM_NAMES:
        y = s[pname].values
        for k in K_VALUES:
            w = sc.knn_weights(coords, k=k)
            mi = Moran(y, w, permutations=999)
            nrows.append({"region": region, "program": pname,
                          "scheme": f"knn_k{k}", "k": k,
                          "threshold": np.nan, "moranI": mi.I, "p_sim": mi.p_sim})
        wb, thr = sc.distance_band_weights(coords)
        mid = Moran(y, wb, permutations=999)
        nrows.append({"region": region, "program": pname,
                      "scheme": "distance_band", "k": np.nan,
                      "threshold": thr, "moranI": mid.I, "p_sim": mid.p_sim})
    print("neighbours done", region)
neigh = pd.DataFrame(nrows)
neigh.to_csv(os.path.join(OUT, "sens5_moran_by_neighbor.csv"), index=False)

# concordance across schemes: compare every scheme to the primary k=6 graph
piv = neigh.pivot_table(index=["region", "program"], columns="scheme",
                        values="moranI").reset_index()
schemes = [f"knn_k{k}" for k in K_VALUES] + ["distance_band"]
piv_d = neigh.pivot_table(index=["region", "program"], columns="scheme",
                          values="p_sim").reset_index()
with open(os.path.join(OUT, "sens5_summary.txt"), "w", encoding="utf-8") as fh:
    fh.write("weighting max abs difference (overall): "
             f"{weight_df.abs_difference.max():.6f}\n")
    fh.write("patient-level weighting max abs difference: "
             f"{pat_weight.abs_difference.max():.6f}\n")
    for sch in schemes:
        d = (piv[sch] - piv["knn_k6"]).abs()
        sign_agree = np.mean(np.sign(piv[sch]) == np.sign(piv["knn_k6"]))
        fh.write(f"{sch} vs knn_k6: Moran abs diff max={d.max():.6f}, "
                 f"sign agreement={sign_agree:.4f}\n")
    sig6 = piv_d["knn_k6"] < 0.05
    fh.write(f"primary k=6 significant (p<0.05) pairs: {int(sig6.sum())}/{len(piv_d)}\n")
print(weight_df.to_string(index=False))
print("SENS5 SAVED")
