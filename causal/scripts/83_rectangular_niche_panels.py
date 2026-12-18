# -*- coding: utf-8 -*-
# Render the paired primary/recurrent niche panels as two regular, identical
# rectangles. Each panel gets a full axis frame (four spines, no ticks) with a
# uniform white margin inside the frame. Tissue pixels are cropped from the
# clean pre-alignment Figure 4 (titles and legend excluded); no data value or
# color is changed. The two frames are equal in width/height and symmetric
# about the figure centre. Output replaces the working image10 (1386 x 880).
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from PIL import Image, ImageOps

ROOT = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6"
CLEAN = os.path.join(ROOT, "_fig4_orig.png")
MEDIA = os.path.join(ROOT, "_media_check", "unzip", "word", "media")
SRC = os.path.join(MEDIA, "image10.png")

# exact point-center colors (0-1)
C_BLUE = (141 / 255, 160 / 255, 203 / 255)
C_ORANGE = (252 / 255, 141 / 255, 98 / 255)
C_GREEN = (102 / 255, 194 / 255, 165 / 255)

big = Image.open(CLEAN).convert("RGB")
ba = np.asarray(big)
nw = (ba.sum(axis=2) < 740)

# detect tissue bbox inside region A only; y 420-2350 skips titles and legend
y0, y1 = 420, 2350
half = big.width // 2

def tissue_bbox(x0, x1):
    sub = nw[y0:y1, x0:x1]
    xs = np.where(sub.sum(axis=0) > 0)[0]
    ys = np.where(sub.sum(axis=1) > 0)[0]
    return (x0 + int(xs.min()), x0 + int(xs.max()),
            y0 + int(ys.min()), y0 + int(ys.max()))

lb = tissue_bbox(0, half)
rb = tissue_bbox(half, big.width)
tile_l = big.crop((lb[0], lb[2], lb[1] + 1, lb[3] + 1))
tile_r = big.crop((rb[0], rb[2], rb[1] + 1, rb[3] + 1))

# bring both high-res tiles to one common display size (preserves aspect ratio)
DW, DH = 463, 625
tile_l = tile_l.resize((DW, DH), Image.LANCZOS)
tile_r = tile_r.resize((DW, DH), Image.LANCZOS)

# uniform white margin inside each rectangular frame
PAD = 18
tile_l = ImageOps.expand(tile_l, border=PAD, fill="white")
tile_r = ImageOps.expand(tile_r, border=PAD, fill="white")
pw, ph = tile_l.size
print("display tile:", DW, "x", DH, "| padded:", pw, "x", ph)

FIG_W, FIG_H = 13.86, 8.8
fig = plt.figure(figsize=(FIG_W, FIG_H), dpi=100)
fig.suptitle("Spatial niches in primary and recurrent HCC", fontsize=15, y=0.965)

# axes inch aspect ratio matches the padded tile ratio so pixels are not distorted
r = pw / ph
h_frac = 0.66
bottom = 0.13
w_frac = r * h_frac * (FIG_H / FIG_W)
gap = 0.13
side = (1 - 2 * w_frac - gap) / 2
left1 = side
left2 = side + w_frac + gap
print("frame w_frac=%.4f h_frac=%.4f left1=%.4f left2=%.4f" % (w_frac, h_frac, left1, left2))

for left, tile, title in ((left1, tile_l, "Primary"),
                          (left2, tile_r, "Recurrent")):
    ax = fig.add_axes([left, bottom, w_frac, h_frac])
    ax.imshow(np.asarray(tile), aspect="auto")
    ax.set_title(title, fontsize=13, pad=10)
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(True)
        sp.set_linewidth(1.2)
        sp.set_color("#222222")

handles = [
    Line2D([0], [0], marker="o", color="w", markerfacecolor=C_GREEN,
           markersize=7, label="Immune-exhausted/TLS hotspot"),
    Line2D([0], [0], marker="o", color="w", markerfacecolor=C_ORANGE,
           markersize=7, label="Immune-mixed interface"),
    Line2D([0], [0], marker="o", color="w", markerfacecolor=C_BLUE,
           markersize=7, label="Lipid-myeloid-stromal"),
]
fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False,
           fontsize=11, bbox_to_anchor=(0.5, 0.03))

fig.savefig(SRC, dpi=100, facecolor="white")
plt.close(fig)
print("rebuilt rectangular image10:", SRC)
