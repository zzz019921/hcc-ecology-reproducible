# -*- coding: utf-8 -*-
# Align Figure 5 panels A (dot plot) and B (heatmap) by column-only translation.
# No pixel is scaled and no data value changes; only horizontal margins are
# unified so plot left edges and colorbar left edges line up exactly.
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

MEDIA = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\_media_check\unzip\word\media"
OUTDIR = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\hcc-ecology-reproducible\causal\results\figures"
W = 1386

def load(name):
    return np.asarray(Image.open(os.path.join(MEDIA, name)).convert("RGB"))

def remap(src, segments, new_w=W):
    h = src.shape[0]
    out = np.full((h, new_w, 3), 255, dtype=np.uint8)
    for s0, s1, d0 in segments:
        width = s1 - s0
        out[:, d0:d0 + width] = src[:, s0:s1]
    return out

# --- Panel A (image12): text<=199, plot 200-1130, colorbar 1188-1308 ---
a_src = load("image12.png")
a = remap(a_src, [
    (0, 193, 0),        # labels only; label text ends at 184, axis ticks (193-199) dropped
    (200, 1131, 212),   # plot (axis box starts at 200) -> 212-1142
    (1188, 1309, 1200), # colorbar + labels -> 1200-1320
])

# --- Panel B (image13): text<=205, plot 222-1133, colorbar starts 1192 ---
b_src = load("image13.png")
nw_b = (b_src.sum(axis=2) < 720)
b_cols = [x for x in range(W) if nw_b[:, x].sum() > 0]
b_right = max(b_cols)
b = remap(b_src, [
    (0, 206, 0),        # labels (and Cell type title)
    (222, 1134, 212),   # plot -> 212-1123
    (1192, b_right + 1, 1200),  # colorbar + tick labels -> from 1200
])
print("B source rightmost nonwhite column:", b_right)

# --- verify alignment anchors ---
def left_edge(arr, x_search=(180, 260)):
    dark = (arr.sum(axis=2) < 720)
    cols = [x for x in range(*x_search) if dark[:, x].sum() > arr.shape[0] * 0.3]
    return min(cols) if cols else None

print("aligned plot left edges A/B:", left_edge(a), left_edge(b))

# --- vertical stack with A/B labels (common width, no scaling) ---
target_w = 13.0
gap = 0.18
heights = [target_w * im.shape[0] / im.shape[1] for im in (a, b)]
total_h = sum(heights) + gap
fig = plt.figure(figsize=(target_w, total_h), dpi=300)
y = 1.0
for im, h, lab in zip((a, b), heights, ("A", "B")):
    ax_h = h / total_h
    y -= ax_h
    ax = fig.add_axes([0.0, y, 1.0, ax_h])
    ax.imshow(im, aspect="auto")
    ax.axis("off")
    ax.text(0.012, 0.985, lab, transform=ax.transAxes, fontsize=16,
            fontweight="bold", va="top", ha="left",
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.85))
    y -= gap / total_h
out_path = os.path.join(OUTDIR, "Figure5_human_scrna.png")
fig.savefig(out_path, dpi=300, facecolor="white")
plt.close(fig)
print("saved", out_path)
