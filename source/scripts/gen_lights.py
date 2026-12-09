import json, sys, random
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

mode = sys.argv[1]  # P or L
rng = random.Random(7 if mode == 'P' else 11)
A = '/home/claude/site/assets/'
if mode == 'P':
    names = ['far', 'midfar', 'mid', 'near']
    files = {n: n + '_p.png' for n in names}
    base = json.load(open('/home/claude/windows_p_base.json'))
    out = A + 'windows_p.json'
    shift = {'far': -84, 'midfar': -20, 'mid': 60, 'near': 0}   # px, +down
    # per layer: count of window clusters, window w,h, neon count, brightness
    cfg = {'far': dict(n=26, w=3, h=4, neon=4, b=.85, nl=(10, 22)),
           'midfar': dict(n=24, w=4, h=5, neon=5, b=.95, nl=(14, 30)),
           'mid': dict(n=22, w=5, h=6, neon=5, b=1, nl=(18, 40)),
           'near': dict(n=8, w=5, h=7, neon=2, b=1, nl=(20, 36))}
    detective = lambda x, y, W, H: ((x >= .52 * W) & (y >= .52 * H)) | ((x >= 235) & (x <= 335) & (y >= 790) & (y <= 925))
    gap = 4
else:
    names = ['far', 'midfar', 'mid', 'near']
    files = {n: n + '.png' for n in names}
    base = json.load(open('/home/claude/windows_base.json'))
    out = A + 'windows.json'
    shift = {'far': -120, 'midfar': 0, 'mid': 0, 'near': 0}
    cfg = {'far': dict(n=40, w=2, h=2, neon=0, b=.85, nl=(6, 12)),
           'midfar': dict(n=44, w=3, h=3, neon=0, b=.95, nl=(8, 16)),
           'mid': dict(n=24, w=4, h=4, neon=0, b=1, nl=(10, 20)),
           'near': dict(n=0, w=4, h=5, neon=0, b=1, nl=(10, 20))}
    detective = lambda x, y, W, H: (x >= .62 * W) & (y >= .45 * H)
    gap = 2

PAL = [('#ffb347', .34), ('#ff8a2b', .10), ('#2cf2ff', .20), ('#ff2d95', .22), ('#5dff9a', .06), ('#9a6bff', .05), ('#ff4b3a', .03)]
def pick():
    r = rng.random() * sum(p for _, p in PAL); a = 0
    for c, p in PAL:
        a += p
        if r <= a: return c
    return PAL[0][0]
def dim(c, b):
    v = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(int(min(255, x * b)) for x in v)

alpha = {}
for n in names:
    alpha[n] = np.array(Image.open(A + files[n]).convert('RGBA'))[..., 3] > 128
H, W = alpha['far'].shape

def shifted(a, dy):
    out = np.zeros_like(a)
    if dy >= 0: out[dy:] = a[:H - dy] if dy else a
    else: out[:H + dy] = a[-dy:]
    return out

screen = {n: shifted(alpha[n], shift[n]) for n in names}
res = {}
for i, n in enumerate(names):
    later = np.zeros((H, W), bool)
    for m in names[i + 1:]: later |= screen[m]
    vis_screen = screen[n] & ~later
    vis_screen = ndi.binary_erosion(vis_screen, iterations=gap + 2)
    # to layer coords
    vis = shifted(vis_screen, -shift[n])
    # mask existing windows
    occ = np.zeros((H, W), bool)
    for w in base[n]:
        for x, y in w['p']: occ[y, x] = True
    occ = ndi.binary_dilation(occ, iterations=gap)
    # detective area (screen coords)
    yy, xx = np.mgrid[0:H, 0:W]
    det = detective(xx, yy + shift[n], W, H)
    free = vis & ~occ & ~det
    if mode == 'P' and n == 'mid': free[610:750, 240:315] = False
    c = cfg[n]
    new = []
    taken = np.zeros((H, W), bool)
    def fits(x, y, w, h):
        if x < 0 or y < 0 or x + w >= W or y + h >= H: return False
        return free[y:y + h, x:x + w].all() and not taken[max(0, y - gap):y + h + gap, max(0, x - gap):x + w + gap].any()
    ys, xs = np.where(free)
    idx = list(range(len(ys))); rng.shuffle(idx)
    cnt = 0; tries = 0
    for k in idx:
        if cnt >= c['n']: break
        x, y = int(xs[k]), int(ys[k]); w, h = c['w'], c['h']
        col = dim(pick(), c['b'])
        rows = rng.choice([1, 2, 2, 3, 4]); cols = rng.choice([1, 1, 2])
        pts = []; ok = True
        cells = []
        for r in range(rows):
            for q in range(cols):
                cx, cy = x + q * (w + gap), y + r * (h + gap)
                if fits(cx, cy, w, h): cells.append((cx, cy))
        if not cells: continue
        for cx, cy in cells:
            taken[cy:cy + h, cx:cx + w] = True
            ws = [[cx + dx, cy + dy] for dy in range(h) for dx in range(w)]
            # some cells in the cluster are other colours / dim, for a messy look
            cc = col
            new.append({'c': cc, 'p': ws, 'k': 'w'}); cnt += 1
    # neon signs
    nn = 0
    for k in idx:
        if nn >= c['neon']: break
        x, y = int(xs[k]), int(ys[k])
        col = dim(rng.choice(['#ff2d95', '#2cf2ff', '#ff2d95', '#5dff9a', '#9a6bff', '#ff4b3a']), 1.0)
        if rng.random() < .3:
            L = rng.randint(*c['nl']); wd = 1 if n in ('far', 'midfar') else 2
            if not fits(x, y, wd, L): continue
            pts = [[x + dx, y + dy] for dy in range(L) for dx in range(wd)]
            taken[y:y + L, x:x + wd] = True
        else:
            L = rng.randint(*c['nl']); hh = 2
            if not fits(x, y, L, hh): continue
            pts = [[x + dx, y + dy] for dy in range(hh) for dx in range(L)]
            taken[y:y + hh, x:x + L] = True
        new.append({'c': col, 'p': pts, 'k': 'n'}); nn += 1
    print(n, 'added windows', cnt, 'neon', nn, 'free px', int(free.sum()))
    res[n] = base[n] + new
json.dump(res, open(out, 'w'), separators=(',', ':'))
