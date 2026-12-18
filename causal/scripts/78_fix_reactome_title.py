# -*- coding: utf-8 -*-
# Fix the clipped Reactome title: keep the original plot area (all terms and
# values untouched) and rebuild a complete, centered title.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

SRC = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\_media_check\unzip\word\media\image16.png"
OUT = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\hcc-ecology-reproducible\causal\results\figures\FigureS1c_reactome_enrichment.png"

im = Image.open(SRC).convert("RGB")
plot = im.crop((0, 44, im.width, im.height))   # 1386 x 836
W, H = plot.size
title_px = 72
total_h = H + title_px

fig = plt.figure(figsize=(W / 100, total_h / 100), dpi=100)
ax = fig.add_axes([0, 0, 1, H / total_h])
ax.imshow(plot, aspect="auto")
ax.axis("off")
fig.text(0.5, 1 - title_px / total_h / 2, "Reactome enrichment of candidate genes",
         ha="center", va="center", fontsize=17, fontweight="bold", color="#111111")
fig.savefig(OUT, dpi=100, facecolor="white")
plt.close(fig)
print("saved", OUT, Image.open(OUT).size)
