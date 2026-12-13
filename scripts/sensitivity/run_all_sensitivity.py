# -*- coding: utf-8 -*-
"""Run all five GSE281759 spatial unit-of-analysis sensitivity analyses in order.

Each child script writes its own tables and a *_summary.txt under
results/GSE281759/sensitivity. Run from any working directory; paths are resolved
relative to the repository root.
"""
import runpy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
STEPS = [
    "sens1_within_region.py",
    "sens2_patient_mixed.py",
    "sens3_exclude_nontumor.py",
    "sens4_lopo.py",
    "sens5_weighting_knn.py",
]
for step in STEPS:
    print("\n================ RUNNING", step, "================")
    runpy.run_path(os.path.join(HERE, step), run_name="__main__")
print("\nALL SENSITIVITY ANALYSES COMPLETE")
