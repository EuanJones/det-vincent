import json, sys, random
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

mode = sys.argv[1]
rng = random.Random(21 if mode == 'P' else 33)
A = '/home/claude/site/assets/'
names = ['far', 'midfar', 'mid', 'near']
if mode == 'P':
    files = {n: n + '_p.png' for n in names}
    base = json.load(open('/home/claude/windows_p_base.json'))
    out = A + 'windows_p.json'
    shift = {'far': -84, 'midfar': -20, 'mid': 60, 'near': 0}
    cfg = {'far': dict(n=12, w=3, h=4, gx=3, gy=4, neon=1),
           'midfar': dict(n=14, w=4, h=5, gx=4, gy=5, neon=2),
           'mid': dict(n=8, w=5, h=6, gx=5, gy=6, neon=1),
           'near': dict(n=0, w=5, h=7, gx=5, gy=6, neon=0)}
    def excl(x, y, W, H):
        return (((x >= .52 * W) & (y >= .52 * H)) | ((x >= 205) & (x <= 307) & (y >= 790) & (y <= 925)))
    margin = 6
else:
    files = {n: n + '.png' for n in names}
    base = json.load(open('/home/claude/windows_base.json'))
    out = A + 'windows.json'
    shift = {'far': -120, 'midfar': 0, 'mid': 0, 'near': 0}
    cfg = {'far': dict(n=14, w=2, h=2, gx=2, gy=3, neon=0),
           'midfar': dict(n=16, w=3, h=3, gx=2, gy=3, neon=0),
           'mid': dict(n=8, w=4, h=4, gx=3, gy=4, neon=0),
           'near': dict(n=0, w=4, h=5, gx=3, gy=4, neon=0)}
    def excl(x, y, W, H):
        return (x >= .62 * W) & (y >= .45 * H)
    margin = 3

AMBER, CYAN, MAG = '#ffb347', '#6fe3ee', '#ff3d9a'
alpha = {n: np.array(Image.open(A + files[n]).convert('RGBA'))[..., 3] > 128 for n in names}
H, W = alpha['far'].shape

def shifted(a, dy):
    o = np.zeros_like(a)
    if dy == 0: return a.copy()
    if dy > 0: o[dy:] = a[:H - dy]
    else: o[:H + dy] = a[-dy:]
    return o

screen = {n: shifted(alpha[n], shift[n]) for n in names}
res = {}
SLOPES = []
for i, n in enumerate(names):
    c = cfg[n]
    later = np.zeros((H, W), bool)
    for m in names[i + 1:]: later |= screen[m]
    vis = shifted(ndi.binary_erosion(screen[n] & ~later, iterations=3), -shift[n])
    occ = np.zeros((H, W), bool)
    for w in base[n]:
        for x, y in w['p']: occ[y, x] = True
    occ = ndi.binary_dilation(occ, iterations=3)
    yy, xx = np.mgrid[0:H, 0:W]
    free = vis & ~occ & ~excl(xx, yy + shift[n], W, H)
    if mode == 'P' and n == 'mid': free[600:760, 235:320] = False
    # building segmentation from roofline
    a = alpha[n]
    top = np.where(a.any(0), a.argmax(0), H).astype(float)
    ts = ndi.median_filter(top, size=15 if mode == 'P' else 9, mode='nearest')
    cuts = [0] + [x for x in range(1, W) if abs(ts[x] - ts[x - 1]) > (4 if mode == 'P' else 2)] + [W]
    segs = []
    for xa, xb in zip(cuts[:-1], cuts[1:]):
        if segs and xb - xa < (14 if mode == 'P' else 7): segs[-1][1] = xb
        else: segs.append([xa, xb])
    new = []; cnt = 0; nn = 0
    order = list(range(len(segs))); rng.shuffle(order)
    w_, h_, gx, gy = c['w'], c['h'], c['gx'], c['gy']
    px_, py_ = w_ + gx, h_ + gy
    # pass 1: window blocks, one building = one colour, aligned to the building's own lattice
    for si in order:
        if cnt >= c['n']: break
        xa, xb = segs[si]
        if xb - xa < px_ * 2 + 2 * margin: continue
        col = CYAN if rng.random() < .22 else AMBER
        xs_ = np.arange(xa + 3, xb - 3)
        if len(xs_) >= 6:
            bb, aa = np.polyfit(xs_, ts[xs_], 1)
            resid = np.abs(ts[xs_] - (aa + bb * xs_)).mean()
            if abs(bb) < .10 or resid > 3.5: bb, aa = 0.0, float(np.median(ts[xa:xb]))
        else:
            bb, aa = 0.0, float(np.median(ts[xa:xb]))
        SLOPES.append((n, xa, xb, round(bb, 2)))
        ncols_av = (xb - xa - 2 * margin) // px_
        cols = list(range(ncols_av)); nrows_av = 12
        cells = []
        for r in range(nrows_av):
            for q in cols:
                cx = xa + margin + q * px_
                cy = int(round(aa + bb * cx)) + margin * 2 + r * py_
                if cx + w_ >= W or cy + h_ >= H: continue
                if free[cy:cy + h_, cx:cx + w_].all(): cells.append((q, r, cx, cy))
        if len(cells) < 3: continue
        # choose a contiguous block of columns/rows
        q0, r0 = rng.choice(cells)[:2]
        nq = rng.choice([1, 2, 2, 3]); nr = rng.choice([2, 3, 3, 4])
        blk = [(q, r, cx, cy) for (q, r, cx, cy) in cells if q0 <= q < q0 + nq and r0 <= r < r0 + nr]
        lit = [b for b in blk if rng.random() < .8]
        if len(lit) < 2: continue
        for q, r, cx, cy in lit:
            new.append({'c': col, 'p': [[cx + dx, cy + dy] for dy in range(h_) for dx in range(w_)], 'k': 'w'}); cnt += 1
            free[max(0, cy - gy):cy + h_ + gy, max(0, cx - gx):cx + w_ + gx] = False
    # pass 2: neon signs, magenta only, hugging building edge
    for si in order:
        if nn >= c['neon']: break
        xa, xb = segs[si]
        if xb - xa < 18: continue
        y0 = int(np.median(ts[xa:xb])) + 14
        if rng.random() < .5:
            L = rng.randint(14, 26); x = xa + 3
            if y0 + L < H and free[y0:y0 + L, x:x + 2].all():
                new.append({'c': MAG, 'p': [[x + dx, y0 + dy] for dy in range(L) for dx in range(2)], 'k': 'n'}); nn += 1
        else:
            L = rng.randint(10, 16); x = xa + (xb - xa - L) // 2
            if y0 + 2 < H and free[y0:y0 + 2, x:x + L].all():
                new.append({'c': MAG, 'p': [[x + dx, y0 + dy] for dy in range(2) for dx in range(L)], 'k': 'n'}); nn += 1
    print(n, 'segments', len(segs), 'windows', cnt, 'neon', nn)
    res[n] = base[n] + new
json.dump(res, open(out, 'w'), separators=(',', ':'))
print([x for x in SLOPES if x[3] != 0])
