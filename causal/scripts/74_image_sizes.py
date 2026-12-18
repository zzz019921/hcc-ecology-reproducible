# -*- coding: utf-8 -*-
import os
from PIL import Image

MEDIA = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\_media_check\unzip\word\media"
SMALL = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\_media_check\small"
os.makedirs(SMALL, exist_ok=True)

for i in range(1, 23):
    name = f"image{i}.png"
    p = os.path.join(MEDIA, name)
    with Image.open(p) as im:
        w, h = im.size
        note = ""
        if max(w, h) > 6000:
            scale = 5500 / max(w, h)
            nw, nh = int(w * scale), int(h * scale)
            im.resize((nw, nh), Image.LANCZOS).save(os.path.join(SMALL, name))
            note = f" -> resized {nw}x{nh}"
        print(f"{name}: {w}x{h}{note}")
