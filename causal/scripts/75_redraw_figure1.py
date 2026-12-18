# -*- coding: utf-8 -*-
# Redraw Figure 1 (conceptual model). The lipid-exclusion program is shown as the
# PRIMARY, externally robust axis and the LCN2/SPP1/CAF program as a SECONDARY,
# heterogeneous state. All numeric labels are the real manuscript values.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\hcc-ecology-reproducible\causal\results\figures\Figure1_concept_model.png"

fig, ax = plt.subplots(figsize=(13.5, 10.2), dpi=300)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")

# palette
C_P1, C_P2, C_P3 = "#E8A33D", "#F2C078", "#DD6B20"      # primary lipid (warm)
C_S1, C_S2, C_S3 = "#6C93B8", "#9CC2E0", "#3F9D89"      # secondary stromal (muted blue/green)
C_GREY = "#7C828C"

def box(x, y, w, h, fc, title, sub, tc="white", ts=9.5, ss=7.3, ec="none"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.4",
                                linewidth=0, facecolor=fc, edgecolor=ec))
    ax.text(x + w / 2, y + h * 0.62, title, ha="center", va="center",
            color=tc, fontsize=ts, fontweight="bold")
    ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center",
            color=tc, fontsize=ss)

def arrow(x1, x2, y, color):
    ax.add_patch(FancyArrowPatch((x1, y), (x2, y), arrowstyle="-|>",
                                 mutation_scale=16, linewidth=2, color=color))

# ---- Title ----
ax.text(50, 96.5, "Compartmentalized HCC ecological states",
        ha="center", va="center", fontsize=19, fontweight="bold", color="#1F2933")
ax.text(50, 92.6, "a primary lipid-exclusion axis and a secondary, heterogeneous stromal state",
        ha="center", va="center", fontsize=12.5, color="#4A5159")
ax.text(50, 88.6, "A single composite EcoScore failed externally: recurrence AUC = 0.562; MVI AUC = 0.567",
        ha="center", va="center", fontsize=10, color="#9C3D2E", style="italic")

# ---- PRIMARY axis ----
ax.text(5, 82.5, "PRIMARY AXIS", ha="left", va="center", fontsize=11.5,
        fontweight="bold", color=C_P3)
ax.text(20.5, 82.5, "externally robust, low between-cohort heterogeneity",
        ha="left", va="center", fontsize=9, color=C_GREY, style="italic")
y1 = 71.5
box(5, y1, 26, 9.5, C_P1, "APOC1/SCD-high", "Lipid-rich, CD8-low niche")
box(37, y1, 26, 9.5, C_P2, "CD8 exclusion", "Low cytotoxic co-localization", tc="#5A4A2E")
box(69, y1, 26, 9.5, C_P3, "Poor PFI", "TCGA multivariable HR 1.28 (1.04-1.56); P = 0.018")
arrow(31.3, 36.6, y1 + 4.75, C_P3)
ax.text(34, y1 + 6.4, "spatial exclusion", ha="center", fontsize=6.6, color="#5A4A2E")
arrow(63.3, 68.6, y1 + 4.75, C_P3)
ax.text(66, y1 + 6.4, "clinical association", ha="center", fontsize=6.6, color="#5A4A2E")

# ---- SECONDARY state ----
ax.text(5, 63.5, "SECONDARY STATE", ha="left", va="center", fontsize=11.5,
        fontweight="bold", color="#3A6B8F")
ax.text(22.5, 63.5, "heterogeneous; cohort- and possibly etiology-specific",
        ha="left", va="center", fontsize=9, color=C_GREY, style="italic")
y2 = 52.5
box(5, y2, 26, 9.5, C_S1, "LCN2/SPP1/CAF", "Matrix-remodeled barrier")
box(37, y2, 26, 9.5, C_S2, "Recurrent interface", "TLS/stromal boundary remodeling", tc="#2E4A63")
box(69, y2, 26, 9.5, C_S3, "Recurrence", "CLCA adjusted OR 1.72 (1.23-2.47); q = 0.01")
arrow(31.3, 36.6, y2 + 4.75, "#3A6B8F")
ax.text(34, y2 + 6.4, "ECM/TLS remodeling", ha="center", fontsize=6.6, color="#2E4A63")
arrow(63.3, 68.6, y2 + 4.75, "#3A6B8F")
ax.text(66, y2 + 6.4, "external recurrence signal", ha="center", fontsize=6.6, color="#2E4A63")

# ---- Context modules ----
ax.text(5, 45.5, "Context modules", ha="left", va="center", fontsize=11.5,
        fontweight="bold", color="#4A5159")
ax.text(20, 45.5, "hypothesis-generating; not additive clinical scores",
        ha="left", va="center", fontsize=9, color=C_GREY, style="italic")
y3 = 35
box(5, y3, 28, 8.5, "#B583B0", "FABP5_TAM myeloid program", "TAM-enriched; candidate ICI combination axis")
box(36, y3, 28, 8.5, "#9C7CC0", "SLC7A11-associated myeloid", "Sparse transcript; redox-risk context")
box(67, y3, 28, 8.5, "#7E8896", "GPX4 redox-defense background", "Broad ferroptosis tolerance; not an independent axis")

# ---- Validation ladder ----
ax.text(5, 28.5, "Validation ladder", ha="left", va="center", fontsize=11.5,
        fontweight="bold", color="#4A5159")
ax.text(20.5, 28.5, "association -> spatial reproducibility -> causality",
        ha="left", va="center", fontsize=9, color=C_GREY, style="italic")
y4 = 17
box(5, y4, 21, 8, "#2FA889", "GSE125449 human scRNA", "Completed: 3,821 HCC cells", ts=8.8, ss=6.8)
box(27.5, y4, 21, 8, "#E0A93B", "GSE281759 multi-patient Visium", "Metadata locked; matrix pending", ts=8.8, ss=6.8)
box(50, y4, 21, 8, "#8A929E", "20-40 paired HCC mIF", "Protocol ready", ts=8.8, ss=6.8)
box(72.5, y4, 22.5, 8, "#8A929E", "FABP5 TAM-T cell co-culture", "Protocol ready", ts=8.8, ss=6.8)

plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
plt.savefig(OUT, dpi=300, facecolor="white")
print("saved", OUT)
