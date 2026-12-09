"""
Re-pixelate Det. Vincent background layers onto an exact, uniform grid.

Grid rule: character cell = 1 unit (68x136 sprite). Background cell = 1/2 unit.
  desktop scene 384x216 units -> background grid 768x432 cells
  portrait scene 144x257 units -> background grid 288x514 cells
"""
import json, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SRC = "src"
OUT = "out"
import os
os.makedirs(OUT, exist_ok=True)

BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.5


def load(name):
    return np.array(Image.open(f"{SRC}/{name}.png").convert("RGBA")).astype(np.float64)


def down2(a):
    """2x box downsample, premultiplied-alpha correct. a: HxWx4 (0-255)"""
    h, w = a.shape[:2]
    h2, w2 = h // 2, w // 2
    a = a[: h2 * 2, : w2 * 2]
    al = a[..., 3:] / 255.0
    pm = np.concatenate([a[..., :3] * al, a[..., 3:]], axis=2)
    s = pm.reshape(h2, 2, w2, 2, 4).mean((1, 3))
    alpha = s[..., 3:]
    rgb = np.where(alpha > 1e-6, s[..., :3] / np.maximum(alpha / 255.0, 1e-6), 0)
    return np.concatenate([np.clip(rgb, 0, 255), alpha], axis=2)


def kmeanspp(px, k, iters=18, seed=3):
    rng = np.random.default_rng(seed)
    n = len(px)
    if n > 120000:
        px = px[rng.choice(n, 120000, replace=False)]
        n = len(px)
    cent = [px[rng.integers(n)]]
    d2 = ((px - cent[0]) ** 2).sum(1)
    for _ in range(1, k):
        if d2.sum() <= 0:
            break
        p = d2 / d2.sum()
        c = px[rng.choice(n, p=p)]
        cent.append(c)
        d2 = np.minimum(d2, ((px - c) ** 2).sum(1))
    cent = np.array(cent)
    k = len(cent)
    for _ in range(iters):
        d = ((px[:, None, :] - cent[None]) ** 2).sum(2)
        lab = d.argmin(1)
        for i in range(k):
            m = lab == i
            if m.any():
                cent[i] = px[m].mean(0)
    return np.round(cent)


def nearest(rgb, pal, offset=None):
    flat = rgb.reshape(-1, 3)
    if offset is not None:
        flat = flat + offset.reshape(-1, 1)
    out = np.empty(len(flat), dtype=np.int32)
    step = 200000
    for i in range(0, len(flat), step):
        d = ((flat[i : i + step, None, :] - pal[None]) ** 2).sum(2)
        out[i : i + step] = d.argmin(1)
    return out.reshape(rgb.shape[:2])


def fill_fringe(rgb, a, solid):
    """colour of partially transparent edge cells <- nearest solid cell colour (kills matte halos)"""
    idx = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True)
    return rgb[idx[0], idx[1]]


def nearest_sq(rgb, pal):
    return nearest(np.sqrt(rgb / 255.0) * 255.0, np.sqrt(pal / 255.0) * 255.0)


def despeckle_idx(idx, opaque, pal=None, rounds=2, maxd=26.0):
    h, w = idx.shape
    for _ in range(rounds):
        pad = np.pad(idx, 1, constant_values=-1)
        op = np.pad(opaque, 1, constant_values=False)
        same4 = np.zeros((h, w), bool)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = pad[1 + dy : 1 + dy + h, 1 + dx : 1 + dx + w]
            nbo = op[1 + dy : 1 + dy + h, 1 + dx : 1 + dx + w]
            same4 |= (nb == idx) & nbo
        orphan = opaque & ~same4
        if not orphan.any():
            break
        ys, xs = np.nonzero(orphan)
        for y, x in zip(ys, xs):
            win = pad[y : y + 3, x : x + 3].ravel()
            wo = op[y : y + 3, x : x + 3].ravel()
            vals = win[wo & (np.arange(9) != 4)]
            if len(vals) >= 3:
                b = np.bincount(vals)
                m = b.argmax()
                if b[m] >= 3 and (pal is None or np.abs(pal[m] - pal[idx[y, x]]).max() <= maxd):
                    idx[y, x] = m
    return idx


def clean_alpha(mask, min_comp=5, min_hole=3):
    lab, n = ndi.label(mask, structure=np.ones((3, 3)))
    if n:
        sizes = ndi.sum(mask, lab, range(1, n + 1))
        for i, s in enumerate(sizes, 1):
            if s < min_comp:
                mask[lab == i] = False
    inv = ~mask
    lab, n = ndi.label(inv)
    if n:
        sizes = ndi.sum(inv, lab, range(1, n + 1))
        for i, s in enumerate(sizes, 1):
            if s < min_hole:
                mask[lab == i] = True
    return mask


def process_layer(name, portrait, ncol, out_name):
    a = load(name)
    if portrait:
        a = down2(a)
    rgb, alpha = a[..., :3], a[..., 3] / 255.0
    mask = alpha >= 0.5
    mask = clean_alpha(mask)
    solid = alpha >= 0.92
    solid &= mask
    rgb = fill_fringe(rgb, alpha, solid) if solid.any() else rgb
    pal = kmeans_pal(rgb[mask], ncol)
    idx = nearest_sq(rgb, pal)
    idx = despeckle_idx(idx, mask, pal)
    out = np.zeros(idx.shape + (4,), np.uint8)
    out[..., :3] = pal[idx].astype(np.uint8)
    out[..., 3] = np.where(mask, 255, 0)
    out[~mask, :3] = 0
    Image.fromarray(out, "RGBA").save(f"{OUT}/{out_name}.png", optimize=True)
    return out.shape, len(pal)


def kmeans_pal(px, k):
    # cluster in sqrt-compressed space so subtle dark tones (window frames, mortar lines) keep their own colour
    c = kmeanspp(np.sqrt(px / 255.0) * 255.0, k)
    return np.round((c / 255.0) ** 2 * 255.0)


def process_sky(name, portrait, ncol, out_name, spread=9.0):
    a = load(name)
    if portrait:
        a = down2(a)
    rgb = a[..., :3]
    pal = kmeanspp(rgb.reshape(-1, 3), ncol)
    h, w = rgb.shape[:2]
    by = np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    idx = nearest(rgb, pal, offset=by * spread)
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = pal[idx].astype(np.uint8)
    out[..., 3] = 255
    Image.fromarray(out, "RGBA").save(f"{OUT}/{out_name}.png", optimize=True)
    return out.shape, len(pal)


if __name__ == "__main__":
    cfg = {"far": 32, "midfar": 56, "mid": 56, "near": 40}
    for portrait in (False, True):
        sfx = "_p" if portrait else ""
        for n, k in cfg.items():
            print(n + sfx, process_layer(n + sfx, portrait, k, n + sfx))
        print("sky" + sfx, process_sky("sky" + sfx, portrait, 28, "sky" + sfx))
