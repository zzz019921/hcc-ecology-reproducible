# -*- coding: utf-8 -*-
"""Endpoint-stratified forest plot for the bulk clinical associations.

Reads the already-computed, recorded effect estimates from the manuscript's
formal Table 2 (the only local record; bulk/CLCA raw data are not stored in
the repository), parses point estimates and 95% confidence intervals, and
renders two panels: TCGA PFI hazard ratios and CLCA recurrence odds ratios.
TCGA OS and CLCA MVI had no significant associations and are stated as text
rather than assigned fabricated point estimates.
"""
import os
import re
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCX = r"C:\Users\26476\Desktop\HCC_SCI_Manuscript_Revised_20261213.docx"

# ---- locate formal Table 2 (first column header 'Program') ----
table = None
for tb in Document(DOCX).tables:
    if tb.rows[0].cells[0].text.strip() == "Program":
        table = tb
        break
if table is None:
    raise RuntimeError("formal Table 2 not found")

pat = re.compile(r"([0-9.]+)\s*\(([0-9.]+)-([0-9.]+)\)")

def parse(cell):
    m = pat.search(cell.text.strip())
    return float(m.group(1)), float(m.group(2)), float(m.group(3))

records = []
for r in table.rows[1:]:
    prog = r.cells[0].text.strip()
    hr, hr_lo, hr_hi = parse(r.cells[1])
    orr, or_lo, or_hi = parse(r.cells[3])
    p_pfs = float(r.cells[2].text.strip())
    p_rec = float(r.cells[4].text.strip())
    records.append({"program": prog,
                    "hr": hr, "hr_lo": hr_lo, "hr_hi": hr_hi, "p_pfs": p_pfs,
                    "or": orr, "or_lo": or_lo, "or_hi": or_hi, "p_rec": p_rec})

# ---- export canonical numeric table ----
os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
with open(os.path.join(ROOT, "results", "endpoint_effects.csv"), "w",
          newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(records[0].keys()))
    w.writeheader()
    w.writerows(records)

# ---- forest plot ----
progs = [r["program"] for r in records]
y = list(range(len(progs)))[::-1]
fig, axes = plt.subplots(1, 2, figsize=(11, 5.2), sharey=True)

def draw(ax, key, lo, hi, pkey, title, null=1.0):
    for yi, r in zip(y, records):
        sig = r[pkey] < 0.05
        color = "#1f4e79" if sig else "#7f7f7f"
        ax.plot([r[lo], r[hi]], [yi, yi], color=color, lw=2)
        ax.plot(r[key], yi, marker="o", ms=9,
                mfc=color if sig else "white", mec=color, mew=1.8)
    ax.axvline(null, color="black", ls="--", lw=1)
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.grid(axis="x", ls=":", alpha=0.5)

draw(axes[0], "hr", "hr_lo", "hr_hi", "p_pfs", "TCGA PFI (hazard ratio)")
draw(axes[1], "or", "or_lo", "or_hi", "p_rec", "CLCA recurrence (odds ratio)")
axes[0].set_yticks(y)
axes[0].set_yticklabels(progs)
axes[0].set_xlabel("HR per 1 SD (95% CI)")
axes[1].set_xlabel("OR per 1 SD (95% CI)")

fig.suptitle("Endpoint-specific clinical associations (no unified risk model)",
             fontsize=13, fontweight="bold")
fig.text(0.5, 0.005,
         "TCGA overall survival showed no significant between-class difference; "
         "no program was independently associated with CLCA MVI after adjustment.",
         ha="center", fontsize=9.5, style="italic")
fig.tight_layout(rect=[0, 0.05, 1, 0.95])

figdir = os.path.join(ROOT, "results", "figures")
os.makedirs(figdir, exist_ok=True)
out = os.path.join(figdir, "endpoint_forest.png")
fig.savefig(out, dpi=300, bbox_inches="tight")
print("saved", out)
print("records:", len(records))
