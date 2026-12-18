# -*- coding: utf-8 -*-
# Rebuild the paired primary-recurrent niche map so the two panels share an
# identical geometry: equal panel width/height and aligned top, bottom, left and
# right edges. Tissue pixels are reused from the checked image; only the right
# tile is shifted by one pixel, so no data value or color changes.
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from PIL import Image

MEDIA = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\_media_check\unzip\word\media"
SRC = os.path.join(MEDIA, "image10.png")

# exact point-center colors (0-1)
C_BLUE = (141 / 255, 160 / 255, 203 / 255)
C_ORANGE = (252 / 255, 141 / 255, 98 / 255)
C_GREEN = (102 / 255, 194 / 255, 165 / 255)

im = Image.open(SRC).convert("RGB")
a = np.asarray(im)
nw = (a.sum(axis=2) < 740)

def tissue_bbox(x0, x1):
    sub = nw[140:800, x0:x1]
    xs = np.where(sub.sum(axis=0) > 0)[0]
    ys = np.where(sub.sum(axis=1) > 0)[0]
    return (x0 + int(xs.min()), x0 + int(xs.max()),
            140 + int(ys.min()), 140 + int(ys.max()))

lb = tissue_bbox(0, 693)
rb = tissue_bbox(693, 1386)
tile_l = im.crop((lb[0], lb[2], lb[1] + 1, lb[3] + 1))
tile_r = im.crop((rb[0], rb[2], rb[1] + 1, rb[3] + 1))

# unify both tiles to one rectangle (max width; heights are equal)
uw = max(tile_l.width, tile_r.width)
uh = max(tile_l.height, tile_r.height)
tile_l = tile_l.resize((uw, uh), Image.LANCZOS)
tile_r = tile_r.resize((uw, uh), Image.LANCZOS)
print("unified tile size:", uw, "x", uh)

fig = plt.figure(figsize=(13.86, 8.8), dpi=100)
fig.suptitle("Spatial niches in primary and recurrent HCC", fontsize=15, y=0.975)

w_frac = uw / 1386
h_frac = uh / 880
top_frac = (880 - lb[2]) / 880
bottom_frac = top_frac - h_frac
left1 = lb[0] / 1386
left2 = rb[0] / 1386

for left, tile, title in ((left1, tile_l, "Primary"),
                          (left2, tile_r, "Recurrent")):
    ax = fig.add_axes([left, bottom_frac, w_frac, h_frac])
    ax.imshow(np.asarray(tile), aspect="auto")
    ax.set_title(title, fontsize=13, pad=12)
    ax.axis("off")

handles = [
    Line2D([0], [0], marker="o", color="w", markerfacecolor=C_GREEN,
           markersize=7, label="Immune-exhausted/TLS hotspot"),
    Line2D([0], [0], marker="o", color="w", markerfacecolor=C_ORANGE,
           markersize=7, label="Immune-mixed interface"),
    Line2D([0], [0], marker="o", color="w", markerfacecolor=C_BLUE,
           markersize=7, label="Lipid-myeloid-stromal"),
]
fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False,
           fontsize=11, bbox_to_anchor=(0.5, 0.02))

fig.savefig(SRC, dpi=100, facecolor="white")
plt.close(fig)
print("rebuilt aligned image10:", SRC)
