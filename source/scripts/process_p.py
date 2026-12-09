import json, sys, colorsys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

W, H = 144, 257
SRC = '/home/claude/assets/'
OUT = '/home/claude/site/assets/'
import os; os.makedirs(OUT, exist_ok=True)

def hsv_arr(rgb):
    r, g, b = [rgb[..., i] / 255.0 for i in range(3)]
    mx = np.maximum(np.maximum(r, g), b); mn = np.minimum(np.minimum(r, g), b)
    d = mx - mn + 1e-9
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    s = np.where(mx > 0, d / (mx + 1e-9), 0)
    return h, s, mx

def cellmean(x):  # x: (752,1344[,c]) -> (H,W[,c]) area mean
    sh = x.shape
    ys = np.linspace(0, sh[0], H + 1).astype(int); xs = np.linspace(0, sh[1], W + 1).astype(int)
    r = np.add.reduceat(x, ys[:-1], axis=0)
    r = np.add.reduceat(r, xs[:-1], axis=1)
    cnt = np.outer(np.diff(ys), np.diff(xs)).astype(float)
    if x.ndim == 3: cnt = cnt[..., None]
    return r / cnt

def layer(name, ncolors, key=False):
    im = Image.open(SRC + name + '_raw.png').convert('RGBA')
    a = np.array(im).astype(float)
    if key:
        bgk = (a[..., 1] > np.maximum(a[..., 0], a[..., 2]) + 40)
        bgk = ndi.binary_dilation(bgk, iterations=2)
        a[..., 3] = np.where(bgk, 0, a[..., 3])
        cap = (a[..., 0] + a[..., 2]) / 2 + 12
        a[..., 1] = np.minimum(a[..., 1], cap)
    rgb, al = a[..., :3], a[..., 3] / 255.0
    h, s, v = hsv_arr(rgb)
    amber = (h > 18) & (h < 58) & (s > 0.5) & (v > 0.55)
    cyan = (h > 160) & (h < 195) & (s > 0.3) & (v > 0.72)
    L = (amber | cyan) & (al > 0.6)
    solid = al > 0.5
    body_w = (solid & ~L).astype(float)
    # alpha per cell
    cov = cellmean(al)
    opaque = cov >= 0.5
    # body colour (weighted, excluding lights)
    num = cellmean(rgb * body_w[..., None]); den = cellmean(body_w)[..., None]
    body = np.where(den > 1e-3, num / np.maximum(den, 1e-3), 0)
    valid = (den[..., 0] > 0.05) & opaque
    # fill cells without body colour from nearest valid cell
    idx = ndi.distance_transform_edt(~valid, return_distances=False, return_indices=True)
    body = body[idx[0], idx[1]]
    # light cells
    lfrac = cellmean(L.astype(float)) / np.maximum(cov, 1e-3)
    lightc = opaque & (lfrac >= 0.30)
    lnum = cellmean(rgb * L[..., None]); lden = cellmean(L.astype(float))[..., None]
    lcol = np.where(lden > 1e-3, lnum / np.maximum(lden, 1e-3), 0)
    # unlit window = darker body
    body = np.where(lightc[..., None], body * 0.8, body)
    # quantise body palette
    img = Image.fromarray(body.clip(0, 255).astype('uint8'))
    q = img.quantize(colors=ncolors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
    out = np.dstack([np.array(q), (opaque * 255).astype('uint8')])
    Image.fromarray(out, 'RGBA').save(OUT + name + '_p.png', optimize=True)
    # windows: connected components of light cells by colour class
    hh, ss, vv = hsv_arr(lcol)
    iscyan = (hh > 150) & (hh < 200)
    wins = []
    for cls, mask in (('c', lightc & iscyan), ('a', lightc & ~iscyan)):
        lab, n = ndi.label(mask)
        for i in range(1, n + 1):
            ys, xs = np.where(lab == i)
            col = lcol[ys, xs].mean(0)
            # fill bounding box so partially-covered windows become clean rectangles
            gy, gx = np.mgrid[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            ys, xs = gy.ravel(), gx.ravel()
            col = np.clip(col * 1.08, 0, 255).astype(int)
            wins.append({'c': '#%02x%02x%02x' % tuple(col), 'p': [[int(x), int(y)] for x, y in zip(xs, ys)], 'k': cls})
    print(name, 'windows', len(wins), 'cells', int(lightc.sum()))
    return wins, out


wins = {}
for n, c, k in (('far', 22, False), ('midfar', 26, True), ('mid', 22, False), ('near', 14, False)):
    wins[n], _ = layer(n + '_p', c, k)
json.dump(wins, open(OUT + 'windows_p.json', 'w'), separators=(',', ':'))
sky = Image.open(SRC + 'sky_p_raw.png').convert('RGB').resize((W, H), Image.BOX)
sky.quantize(colors=40, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB').save(OUT + 'sky_p.png', optimize=True)
fog = Image.open(SRC + 'fog_p_raw.png').convert('RGB'); fog = fog.resize((376, 672), Image.LANCZOS)
fog.save(OUT + 'fog_p.jpg', quality=82, optimize=True)
