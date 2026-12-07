"""Tira o fundo branco de uma figura (flood-fill a partir das bordas) e salva <nome>_rgba.png."""
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageFilter


def recorta(path, tol=28):
    im = Image.open(path).convert("RGB")
    a = np.array(im).astype(int)
    h, w, _ = a.shape
    fundo = (a.min(axis=2) > 255 - tol)
    vis = np.zeros((h, w), bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if fundo[y, x] and not vis[y, x]:
                vis[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if fundo[y, x] and not vis[y, x]:
                vis[y, x] = True
                q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and fundo[ny, nx] and not vis[ny, nx]:
                vis[ny, nx] = True
                q.append((ny, nx))
    alpha = Image.fromarray(np.where(vis, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    out = im.convert("RGBA")
    out.putalpha(alpha)
    bb = out.getbbox()
    return out.crop(bb) if bb else out


if __name__ == "__main__":
    for p in sys.argv[1:]:
        recorta(p).save(p.rsplit(".", 1)[0] + "_rgba.png")
