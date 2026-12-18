# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np

p = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\_media_check\unzip\word\media\image16.png"
im = Image.open(p).convert("RGB")
a = np.asarray(im)
# rows that contain any non-white pixel
nonwhite = (a < 245).any(axis=2)
rows = np.where(nonwhite.any(axis=1))[0]
print("shape", a.shape)
print("first non-white row:", rows[0], "last:", rows[-1])
# find the gap separating the title (top) from the plot: scan the first 90 rows
for y in range(0, 90):
    cnt = int(nonwhite[y].sum())
    if cnt:
        print(y, cnt)
