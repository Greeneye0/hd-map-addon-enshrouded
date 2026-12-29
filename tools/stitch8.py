# The 8 px/m day map out of capture8.py's shots (2026-12-28).
#   python stitch8.py ref                 the released day pack at 1 px a metre -> world8/ref.npy (its light is the target:
#                                         base photos and the night pictures were matched to it)
#   python stitch8.py fit [i0 i1]         each new shot's light against it (only to find bad shots; the light itself: light8.py)
#   python stitch8.py chunks [cx cz ...]  the map in squares of 512 m, 4096 px -> world8/chunks/c_XX_ZZ.png
# Every pixel at its true ground place: the camera of each shot is known (straight down but for 0.0009 rad, the most the
# live view tilts), the ground's height from the game's voxels (heights8.py). A pixel comes from the shot whose middle is
# nearest, unless the ground lies too far below that camera; shots of single landmarks (l_*.png, "reach" metres in their json) win round their middle.
import sys, os, json, math, glob, time, struct, numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1)
E = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(E, 'world8'); S = os.path.join(D, 'shots'); F = os.path.join(D, 'fit'); C = os.path.join(D, 'chunks')
PACK = os.environ.get('HD8_PACK', 'hdworld.pak')
WORLD, PPM, CH, TILT, FEATHER = 10240, 8, 512, 1.5699, 4.0
H = np.load(os.path.join(D, 'heights.npy'), mmap_mode='r')
def ground(x0, z0, x1, z1, ppm):
    """heights for an output grid, rows from z1 (north) down"""
    a0, b0 = max(0, int(x0 * 2) - 2), max(0, int(z0 * 2) - 2)
    a = np.asarray(H[b0:int(z1 * 2) + 3, a0:int(x1 * 2) + 3], np.float32)
    xs = (np.arange(int(round((x1 - x0) * ppm))) + .5) / ppm + x0; zs = z1 - (np.arange(int(round((z1 - z0) * ppm))) + .5) / ppm
    mx, mz = np.meshgrid((xs * 2 - a0 - .5).astype(np.float32), (zs * 2 - b0 - .5).astype(np.float32))
    return cv2.remap(a, mx, mz, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), xs, zs
def project(m, h, xs, zs, w=2560, hh=1600):
    ct, st = math.cos(TILT), math.sin(TILT); dist = m['y'] - m['player'][1] - 1.5
    X, Y, Z = m['x'], m['y'] + 0.68, m['z'] - dist * ct
    f = hh / 2 / math.tan(math.radians(m['fov'] / 2)); dy = h - np.float32(Y); dz = (zs[:, None] - Z).astype(np.float32); dx = (xs[None, :] - X).astype(np.float32)
    deep = dz * np.float32(ct) - dy * np.float32(st)
    return w / 2 - .5 + f * dx / deep, hh / 2 - .5 - f * (dy * np.float32(ct) + dz * np.float32(st)) / deep
def load(n): return json.load(open(os.path.join(S, n + '.json'))), cv2.imread(os.path.join(S, n + '.png'))
def half(m): d = m['y'] - m.get('low', m['y'] - 1500.0); return 160.0, 100.0
def ref():
    f = open(PACK, 'rb'); assert f.read(4) == b'HDW2'; n = struct.unpack('<I', f.read(4))[0]; L = [struct.unpack('<2I', f.read(8)) for _ in range(n)]; print(L)
    T = [np.frombuffer(f.read(a * a * 8), np.uint32).reshape(a, a, 2) for _, a in L]
    k = [i for i, (p, a) in enumerate(L) if p == WORLD][0]; a = L[k][1]; out = np.zeros((WORLD, WORLD, 3), np.uint8)
    for ty in range(a):
        for tx in range(a):
            o, s = T[k][ty, tx]
            if not s: continue
            f.seek(int(o)); im = cv2.imdecode(np.frombuffer(f.read(int(s)), np.uint8), cv2.IMREAD_COLOR); y = (a - 1 - ty) * 256; out[y:y + 256, tx * 256:tx * 256 + 256] = im
    np.save(os.path.join(D, 'ref.npy'), out); cv2.imwrite(os.path.join(D, 'ref.jpg'), cv2.resize(out, (2048, 2048), interpolation=cv2.INTER_AREA)); print('ref', out.shape, 'empty', (out.max(2) == 0).mean())
G = 24   # the grid of the smooth part of the light: a point every G metres
def fit_one(n):
    o = os.path.join(F, n + '.npz')
    if os.path.exists(o): return None
    m, im = load(n); R = np.load(os.path.join(D, 'ref.npy'), mmap_mode='r')
    x0, x1, z0, z1 = max(0, m['x'] - 168), min(WORLD, m['x'] + 168), max(0, m['z'] - 112), min(WORLD, m['z'] + 112)
    h, xs, zs = ground(x0, z0, x1, z1, 1); u, v = project(m, h, xs, zs); ok = (u > 8) & (u < 2551) & (v > 8) & (v < 1591)
    a = cv2.remap(cv2.blur(im, (8, 8)), u, v, cv2.INTER_LINEAR).astype(np.float32); r = np.asarray(R[int(WORLD - z1):int(WORLD - z0), int(x0):int(x1)]).astype(np.float32); ok &= r.max(2) > 6
    if ok.sum() < 2000: np.savez(o, gain=np.ones(3), off=np.zeros(3), grid=np.zeros((2, 2, 3), np.float32), box=(x0, z0, x1, z1), err=99., n=int(ok.sum())); return n, 'no reference'
    k = ok.astype(np.float32); bl = lambda q, s: cv2.GaussianBlur(q * k[..., None], (0, 0), s) / np.maximum(cv2.GaussianBlur(k, (0, 0), s), 1e-3)[..., None]
    A, B = bl(a, 4), bl(r, 4); g, c = np.ones(3), np.zeros(3); t = ok.copy(); t[::, ::] &= True
    for ch in range(3):
        p, q = A[..., ch][ok], B[..., ch][ok]; w = np.ones(p.size)
        for _ in range(6):
            mp, mq = np.average(p, weights=w), np.average(q, weights=w); vp, vq = np.average((p - mp) ** 2, weights=w), np.average((q - mq) ** 2, weights=w); cv = np.average((p - mp) * (q - mq), weights=w)
            s = np.clip(math.sqrt(vq / max(vp, 1e-3)) if cv > 0.3 * math.sqrt(vp * vq) else 1.0, 0.5, 2.5); d = q - mq - s * (p - mp); e = max(np.median(np.abs(d)) * 1.5, 1.5); w = 1 / (1 + (d / e) ** 2)
        g[ch], c[ch] = s, mq - s * mp
    # one contrast for all three colours (their levels each for its own): a wash of colour is light, not paint
    s = float(np.clip(np.median(g), .5, 2.5)); g2 = np.clip(g, s * .85, s * 1.18)
    c = np.array([np.median(B[..., ch][ok] - g2[ch] * A[..., ch][ok]) for ch in range(3)])
    d = (B - (A * g2 + c)) * k[..., None]; kk = cv2.GaussianBlur(k, (0, 0), 30); e = cv2.GaussianBlur(np.clip(d, -40, 40), (0, 0), 30) / np.maximum(kk, .02)[..., None]
    gw, gh = max(2, int((x1 - x0) / G)), max(2, int((z1 - z0) / G)); e = cv2.resize(e.astype(np.float32), (gw, gh), interpolation=cv2.INTER_AREA)
    err = float(np.abs(d)[ok].mean()); np.savez(o, gain=g2, off=c, grid=e, box=(x0, z0, x1, z1), err=err, n=int(ok.sum())); return n, '%s %s %.1f' % (np.round(g2, 2), np.round(c), err)
def fit(names):
    os.makedirs(F, exist_ok=True); t = time.time()
    with ProcessPoolExecutor(10) as ex:
        r = [q for q in ex.map(fit_one, names, chunksize=8) if q]
    print('fitted', len(r), '%.0f s' % (time.time() - t)); return r
def names(): return sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(S, '*.json')))
LIGHT = {}
def lit(n, a, px=17):
    """a shot's own curve, then the world's tone (light8.py); px: about 2 m in this picture"""
    if not LIGHT:
        q = np.load(os.path.join(D, 'light.npz')); L = np.stack([tone_lut(*t) for t in q['tone']], 1); at = np.arange(4096) / 4.0; k = np.minimum(at.astype(int), 1023); k1 = np.minimum(k + 1, 1023); f = (np.minimum(at, 1023) - k)[:, None]
        LIGHT.update({'at': {str(k): i for i, k in enumerate(q['names'])}, 'p': q['p'], 'q': q['q'], 't': q['tint'].astype(np.float32), 'red': q['red'], 'lut': L, 'fine': (L[k] * (1 - f) + L[k1] * f).astype(np.float32)})
    i = LIGHT['at'].get(n); o = a.astype(np.float32)
    if i is not None: o = o + LIGHT['t'][i]; m = np.maximum(o.mean(-1), 2) / 128; o *= (cv2.pow(m, float(LIGHT['q'][i] - 1)) * np.float32(math.exp(LIGHT['p'][i])))[..., None]
    b = cv2.blur(o, (px, px)); w = np.clip((b[..., 2] / np.maximum(b[..., 1], 1) - 1.5) / .35, 0, 1)[..., None]      # the red Shroud: brought to the released map's red
    if w.any(): R = LIGHT['red']; o *= 1 + w * (LIGHT.setdefault('redk', np.array([inverse(LIGHT['lut'][:, c], R[c, 1]) / R[c, 0] for c in range(3)], np.float32)) - 1)
    k = np.clip(o * 16 + .5, 0, 4095).astype(np.uint16); F = LIGHT['fine']; return cv2.merge([F[:, c][k[..., c]] for c in range(3)])
def inverse(lut, y): return max(1.0, np.searchsorted(lut, y) / 4)
def tone_lut(x, y):
    from scipy.interpolate import PchipInterpolator
    x, k = np.unique(x, return_index=True); y = np.maximum.accumulate(y[k]); lo, hi = y[0] / max(x[0], 1), (255 - y[-1]) / max(255 - x[-1], 1)
    x, y = np.concatenate([[0], x, [255]]), np.concatenate([[0], y, [255]]); return PchipInterpolator(*(lambda u, i: (u, y[i]))(*np.unique(x, return_index=True)))(np.arange(1024) / 4).astype(np.float32)
HID = {}
def hidden(n, m):
    """the highest ground on each 8 x 8 px of a shot: what lies far lower on the same spot is behind it (sky islands, cliffs)"""
    if n not in HID:
        if len(HID) > 60: HID.clear()
        h, xs, zs = ground(max(0, m['x'] - 220), max(0, m['z'] - 140), min(WORLD, m['x'] + 220), min(WORLD, m['z'] + 140), 2); u, v = project(m, h, xs, zs); b = np.full((200, 320), -1e4, np.float32); k = (u >= 0) & (u < 2559) & (v >= 0) & (v < 1599)
        np.maximum.at(b, ((v[k] / 8).astype(int), (u[k] / 8).astype(int)), h[k]); HID[n] = cv2.dilate(cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)), np.ones((5, 5), np.uint8))   # (2 m more round it: rocks and plants the voxels do not have)
    return HID[n]
def matched(o, g, k, ppm, r):
    """what to multiply o by for the colours g has around it (their averages over r metres where k), and how far their tints are apart"""
    kf = k.astype(np.float32); e = 2 * ppm; sz = (max(1, k.shape[1] // e), max(1, k.shape[0] // e)); sm = lambda t: cv2.resize(t, sz, interpolation=cv2.INTER_AREA); a, b, kf = sm(o * kf[..., None]), sm(g * kf[..., None]), sm(kf); q = np.ones(a.shape, np.float32); done = np.zeros(kf.shape, np.float32)      # (cells of 2 m)
    for sg in (r / 2, r * 2):
        bl = lambda t: cv2.GaussianBlur(t, (0, 0), sg, borderType=cv2.BORDER_REFLECT); c = bl(kf); t = np.clip((bl(b) + 3 * c[..., None] + 1e-4) / (bl(a) + 3 * c[..., None] + 1e-4), .45, 2.2); w = np.clip(c / .15, 0, 1) * (1 - done); q += (t - 1) * w[..., None]; done += w
    up = lambda t: cv2.resize(t, (k.shape[1], k.shape[0]), interpolation=cv2.INTER_LINEAR); lq = np.log(q); return up(q), up(np.abs(lq - lq.mean(-1, keepdims=True)).max(-1))
SMALL = {}
def small(n, f):
    if (n, f) not in SMALL:
        if len(SMALL) > 90: SMALL.clear()
        im = SMALL.get((n, 1)); im = cv2.imread(os.path.join(S, n + '.png')) if im is None else im; SMALL[n, 1] = im; SMALL[n, f] = cv2.resize(im, (im.shape[1] // f, im.shape[0] // f), interpolation=cv2.INTER_AREA) if f > 1 else im
    return SMALL[n, f]
def lay(box, ppm=PPM, light=True, feather=FEATHER, only=None, rim=48):
    """the picture of a box (whole metres). Which shot shows which spot, and how the extra ones are matched, is worked out at 2 px a metre (at most) with
    a rim of 48 m round the box, so neighbouring boxes meet; then the chosen pieces in full."""
    x0, z0, x1, z1 = box; cp = min(ppm, 2); C = (max(0, x0 - rim), max(0, z0 - rim), min(WORLD, x1 + rim), min(WORLD, z1 + rim)); h, xs, zs = ground(*C, cp); near = []; light = light and os.path.exists(os.path.join(D, 'light.npz')); f = PPM // cp; px = max(3, 2 * cp + 1)
    for n in (only or names()):
        m = META.setdefault(n, None) or META.__setitem__(n, json.load(open(os.path.join(S, n + '.json')))) or META[n]
        if abs(m['x'] - (C[0] + C[2]) / 2) < (C[2] - C[0]) / 2 + 175 and abs(m['z'] - (C[1] + C[3]) / 2) < (C[3] - C[1]) / 2 + 115: near.append((n, m))
    A, B, bs = [], [], np.full(h.shape, 1e9, np.float32)             # the grid's shots, the extra ones; how well the grid sees each place
    for n, m in near:
        u, v = project(m, h, xs, zs); d = np.maximum(np.abs(xs[None, :] - m['x']) - 128, np.abs(zs[:, None] - m['z']) - 80).astype(np.float32)   # metres past its own cell (inside: less than 0)
        out = ~((u > 14) & (u < 2545) & (v > 14) & (v < 1585)); b = hidden(n, m); hid = b[np.clip(v / 8, 0, 199).astype(np.int32), np.clip(u / 8, 0, 319).astype(np.int32)] - h > 25
        sharp = 800 / math.tan(math.radians(m['fov'] / 2)) / np.maximum(m['y'] - h, 1); d += np.clip(6.8 / sharp - 1, 0, 3) * 400     # (ground far below the camera: another shot is better, extra8.py)
        if n[0] == 'x': d += 12                                       # an extra shot only where the grid's is short of detail
        if m.get('reach'):
            q = np.hypot(xs[None, :] - m['x'], zs[:, None] - m['z']); d = np.where(q < m['reach'], q - m['reach'] - 1000, 1e9).astype(np.float32)
        d[hid] += 600; d[out] = 1e9                                   # (behind something: only if no shot sees it)
        if n[0] == 's': bs = np.minimum(bs, d); A.append((n, d, u, v))
        else: B.append((n, d, u, v, 40 if m.get('reach') else 12))
    def rough(n, u, v): o = cv2.remap(small(n, f), (u + .5) / f - .5, (v + .5) / f - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return lit(n, o, px) if light else o.astype(np.float32)
    P = []; acc, ws = np.zeros(h.shape + (3,), np.float32), np.zeros(h.shape, np.float32)
    for n, d, u, v in A:
        w = np.clip(1 - (d - bs) / feather, 0, 1); w[d > 1e8] = 0
        if w.any(): acc += rough(n, u, v) * w[..., None]; ws += w; P.append([n, d, None])
    G = acc / np.maximum(ws, 1e-6)[..., None]; best = bs.copy()
    for n, d, u, v, r_ in B:                                          # each extra one where it could win: its light matched to the grid's, and worse where that takes much
        if not ((d < bs) & (d < 1e8)).any(): continue
        q = None; o = rough(n, u, v)
        if light:
            q, t = matched(o, G, (bs < 300) & (np.where(d < -500, 0, d) < 500), cp, r_)
            if r_ == 12: d = d + np.clip((t - .12) / .2, 0, 1) * 300
        best = np.minimum(best, d); P.append([n, d, q])
    W = []; ws[:] = 0
    for n, d, q in P:
        w = np.clip(1 - (d - best) / feather, 0, 1).astype(np.float32); w[d > 1e8] = 0
        if w.any(): W.append((n, w, q)); ws += w
    # in full
    H1, W1 = int((z1 - z0) * ppm), int((x1 - x0) * ppm); acc, tot = np.zeros((H1, W1, 3), np.float32), np.zeros((H1, W1), np.float32); hf, xf, zf = ground(x0, z0, x1, z1, ppm); k = ppm // cp; oy, ox = (C[3] - z1) * cp, (x0 - C[0]) * cp; ch, cw = H1 // k, W1 // k; M_ = dict(near)
    for n, w, q in W:
        wi = w[oy:oy + ch, ox:ox + cw]; r, c = np.flatnonzero(wi.any(1)), np.flatnonzero(wi.any(0))
        if not r.size: continue
        a, b, p, e = max(0, r[0] - 1), min(ch, r[-1] + 2), max(0, c[0] - 1), min(cw, c[-1] + 2); A0, B0, P0, Q0 = a * k, b * k, p * k, e * k
        def up(t):                                                    # (one more cell round it, so that the pieces' edges are taken from both sides)
            y0, y1_, x0_, x1_ = max(0, oy + a - 1), min(h.shape[0], oy + b + 1), max(0, ox + p - 1), min(h.shape[1], ox + e + 1); g = cv2.resize(t[y0:y1_, x0_:x1_], None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR) if k > 1 else t[y0:y1_, x0_:x1_]
            yy, xx = (oy + a - y0) * k, (ox + p - x0_) * k; return g[yy:yy + B0 - A0, xx:xx + Q0 - P0]
        u, v = project(M_[n], hf[A0:B0, P0:Q0], xf[P0:Q0], zf[A0:B0]); fine = PPM // ppm
        o = cv2.remap(small(n, fine), (u + .5) / fine - .5, (v + .5) / fine - .5, cv2.INTER_CUBIC if fine == 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); o = lit(n, o, max(3, 2 * ppm + 1)) if light else o.astype(np.float32); wu = up(w)
        if q is not None: o = np.clip(o * up(q), 0, 255)
        acc[A0:B0, P0:Q0] += o * wu[..., None]; tot[A0:B0, P0:Q0] += wu
    return np.clip(acc / np.maximum(tot, 1e-6)[..., None] + .5, 0, 255).astype(np.uint8), tot > 1e-4
META = {}
def chunk(a):
    i, j = a; im, ok = lay((i * CH, j * CH, i * CH + CH, j * CH + CH)); cv2.imwrite(os.path.join(C, 'c_%02d_%02d.png' % a), im, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    if not ok.all(): cv2.imwrite(os.path.join(C, 'hole_%02d_%02d.png' % a), (~ok[::8, ::8]).astype(np.uint8) * 255)
    return a, float((~ok).mean())
def chunks(todo):
    os.makedirs(C, exist_ok=True); t = time.time()
    with ProcessPoolExecutor(8) as ex:
        for k, (a, miss) in enumerate(ex.map(chunk, todo)):
            if miss > 0 or k % 40 == 39: print(a, 'uncovered %.4f' % miss, '%d/%d %.0f s' % (k + 1, len(todo), time.time() - t), flush=True)
if __name__ == '__main__':
    k = sys.argv[1]; r = [int(v) for v in sys.argv[2:]]
    if k == 'ref': ref()
    if k == 'fit': [print(*q) for q in fit([n for n in names() if not r or not n.startswith('s_') or r[0] <= int(n[2:4]) <= r[1]])]
    if k == 'chunks': chunks(list(zip(r[::2], r[1::2])) or [(i, j) for i in range(20) for j in range(20)])
