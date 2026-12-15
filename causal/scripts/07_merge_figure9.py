# -*- coding: utf-8 -*-
"""Merge the three causal-evidence figures into one 3-panel Figure 9."""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIG = os.path.join(ROOT, "results", "figures")

files = ["causal_mr_forest.png", "causal_coloc.png", "causal_mediation.png"]
imgs = [Image.open(os.path.join(FIG, f)).convert("RGB") for f in files]

TARGET_W = 2200
pad = 30
label_w = 90
resized = []
for im in imgs:
    scale = TARGET_W / im.width
    nh = int(im.height * scale)
    resized.append(im.resize((TARGET_W, nh), Image.LANCZOS))

total_h = sum(im.height for im in resized) + pad * (len(resized) + 1)
canvas = Image.new("RGB", (TARGET_W + label_w, total_h), "white")
draw = ImageDraw.Draw(canvas)
try:
    font = ImageFont.truetype("arialbd.ttf", 56)
except Exception:
    font = ImageFont.load_default()

y = pad
for k, im in enumerate(resized):
    canvas.paste(im, (label_w, y))
    draw.text((18, y + 6), chr(65 + k), fill="black", font=font)
    y += im.height + pad

out = os.path.join(FIG, "Figure9_causal_panels.png")
canvas.save(out, dpi=(300, 300))
print("saved", out, canvas.size)
