# -*- coding: utf-8 -*-
# Merge verified panels into the final main figures (vertical stack with A/B labels).
# Source images are the already-checked figures; no data value is changed.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.image import imread
import os

MEDIA = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\_media_check\unzip\word\media"
OUTDIR = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\hcc-ecology-reproducible\causal\results\figures"
os.makedirs(OUTDIR, exist_ok=True)

def stack(paths, labels, out, target_w=13.0, gap=0.18):
    imgs = [imread(p) for p in paths]
    # heights in inches for a common width
    heights = [target_w * im.shape[0] / im.shape[1] for im in imgs]
    total_h = sum(heights) + gap * (len(imgs) - 1)
    fig = plt.figure(figsize=(target_w, total_h), dpi=300)
    y = 1.0
    for im, h, lab in zip(imgs, heights, labels):
        ax_h = h / total_h
        y -= ax_h
        ax = fig.add_axes([0.0, y, 1.0, ax_h])
        ax.imshow(im, aspect="auto")
        ax.axis("off")
        ax.text(0.012, 0.985, lab, transform=ax.transAxes, fontsize=16,
                fontweight="bold", va="top", ha="left",
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.85))
        y -= gap / total_h
    fig.savefig(os.path.join(OUTDIR, out), dpi=300, facecolor="white")
    plt.close(fig)
    print("saved", out)

# Figure 2: TME class heatmap (A) + PFS Kaplan-Meier (B)
stack([os.path.join(MEDIA, "image7.png"), os.path.join(MEDIA, "image8.png")],
      ["A", "B"], "Figure2_tme_classes.png")

# Figure 4: spatial niches (A) + bivariate spatial correlation (B)
stack([os.path.join(MEDIA, "image10.png"), os.path.join(MEDIA, "image11.png")],
      ["A", "B"], "Figure4_paired_spatial.png")

# Figure 5: human scRNA focus genes (A) + program scores (B)
stack([os.path.join(MEDIA, "image12.png"), os.path.join(MEDIA, "image13.png")],
      ["A", "B"], "Figure5_human_scrna.png")
