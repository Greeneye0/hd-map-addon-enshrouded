# The map packs out of the 8 px/m shots (stitch8.py's geometry and light): both detail sets from the same pictures.
#   python pack8.py tiles [cx cz ...]     every 512 m square stitched and cut into tiles of 8, 4, 2, 1 and 0.5 px a metre
#                                         -> world8/tiles/t_XX_ZZ.pkl (all, or the squares given)
#   python pack8.py join <out folder> 8|4  hdworld.pak with that finest detail (format: make_hdworld_pack.py)
#   python pack8.py size                  what the packs would weigh, from the squares there are
import sys, os, glob, time, struct, pickle, numpy as np, cv2, stitch8 as s
from concurrent.futures import ProcessPoolExecutor
T = os.path.join(s.D, 'tiles'); os.makedirs(T, exist_ok=True); TILE, WORLD, CH = 256, 10240, s.CH
Q = {0: int(os.environ.get('HD8_Q0', '84')), 1: 88}   # JPEG quality: 8 px a metre, the rest
def half(a): return cv2.resize(a, (a.shape[1] // 2, a.shape[0] // 2), interpolation=cv2.INTER_AREA)
def enc(im, cov, q):
    if cov.all(): return cv2.imencode('.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, q])[1].tobytes()
    return cv2.imencode('.png', np.dstack([im, cov.astype(np.uint8) * 255]))[1].tobytes() if cov.any() else None
def sea(x, z, m):
    a = np.asarray(s.H[int(z * 2):int((z + m) * 2):4, int(x * 2):int((x + m) * 2):4]); return a.size > 0 and a.max() < 600 and np.ptp(a) < 2
def cut(im, cov, lod, x0, z0, out):
    ppm = s.PPM / 2 ** lod; m = TILE / ppm; n = im.shape[0] // TILE
    for r in range(n):
        for c in range(n):
            if lod == 0 and sea(x0 + c * m, z0 + (n - 1 - r) * m, m): continue   # (flat sea at the world's rim: the map enlarges the 4 px picture there)
            b = enc(im[r * TILE:(r + 1) * TILE, c * TILE:(c + 1) * TILE], cov[r * TILE:(r + 1) * TILE, c * TILE:(c + 1) * TILE], Q[min(lod, 1)])
            if b: out[(lod, int(z0 / m) + n - 1 - r, int(x0 / m) + c)] = b
def one(a):
    i, j = a; f = os.path.join(T, 't_%02d_%02d.pkl' % a); im, ok = s.lay((i * CH, j * CH, i * CH + CH, j * CH + CH)); miss = float((~ok).mean()); out = {}
    for lod in range(5):
        cut(im, ok, lod, i * CH, j * CH, out)
        if lod == 3: one_m = im
        im = half(im); ok = cv2.resize(ok.astype(np.float32), (ok.shape[1] // 2,) * 2, interpolation=cv2.INTER_AREA) > .5
    pickle.dump({'tiles': out, 'metre': one_m, 'miss': miss}, open(f + '.tmp', 'wb'), 4); os.replace(f + '.tmp', f); return a, miss, sum(len(b) for k, b in out.items() if k[0] == 0), sum(len(b) for k, b in out.items() if k[0] == 1)
def tiles(todo):
    t = time.time(); tot = np.zeros(2)
    with ProcessPoolExecutor(int(os.environ.get('HD8_JOBS', '10'))) as ex:
        for k, (a, miss, b0, b1) in enumerate(ex.map(one, todo)):
            tot += b0, b1
            if miss > 0 or k % 40 == 39 or len(todo) < 9: print(a, 'uncovered %.4f' % miss, '8 px %.2f MiB, 4 px %.2f MiB' % (b0 / 2 ** 20, b1 / 2 ** 20), '%d/%d %.0f s' % (k + 1, len(todo), time.time() - t), flush=True)
    print('sum 8 px %.0f MiB, 4 px %.0f MiB, a square %.2f and %.2f' % (*(tot / 2 ** 20), *(tot / 2 ** 20 / max(1, len(todo)))))
SLIM = {1: 80, 2: 80, 3: 82}   # the 4 px pack has to fit Kiln's 512 MiB a ZIP beside the night pictures (415 MiB at most): its land at these qualities, flat sea at 40
def slim(f):
    p = pickle.load(open(f, 'rb')); t = {}
    for (l, ty, tx), b in p['tiles'].items():
        if l == 0: continue
        m = TILE / (s.PPM / 2 ** l); q = 40 if l < 4 and sea(tx * m, ty * m, m) else SLIM.get(l, 88)
        if b[:2] == b'\xff\xd8' and q < 88: b = cv2.imencode('.jpg', cv2.imdecode(np.frombuffer(b, np.uint8), 1), [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_OPTIMIZE, 1])[1].tobytes()
        t[l, ty, tx] = b
    p['tiles'] = t; return p
def join(out, ppm):
    first = {8: 0, 4: 1}[ppm]; lev = {}; world = np.zeros((WORLD, WORLD, 3), np.uint8); miss = 0
    fs = sorted(glob.glob(os.path.join(T, 't_*.pkl')))
    ex = ProcessPoolExecutor(10) if ppm == 4 else None
    for f, p in zip(fs, ex.map(slim, fs) if ex else (pickle.load(open(f, 'rb')) for f in fs)):
        i, j = int(os.path.basename(f)[2:4]), int(os.path.basename(f)[5:7]); miss += p['miss']; world[WORLD - (j + 1) * CH:WORLD - j * CH, i * CH:(i + 1) * CH] = p['metre']
        for (l, ty, tx), b in p['tiles'].items():
            if l >= first: lev.setdefault(l, {})[(ty, tx)] = b
    lods, n = [], WORLD * ppm
    while True:
        lods.append((n, (n + TILE - 1) // TILE))
        if n <= TILE: break
        n //= 2
    im = half(world); l = 4
    while first + len(lods) - 1 > l:     # below 0.5 px a metre: from the whole world's picture (its side is no whole number of tiles: clear past the edge)
        l += 1; im = half(im); n, ac = lods[l - first]; big = np.zeros((ac * TILE, ac * TILE, 3), np.uint8); cov = np.zeros((ac * TILE,) * 2, bool); big[ac * TILE - im.shape[0]:, :im.shape[1]] = im; cov[ac * TILE - im.shape[0]:, :im.shape[1]] = True; lev[l] = {}
        for r in range(ac):
            for c in range(ac):
                b = enc(big[r * TILE:(r + 1) * TILE, c * TILE:(c + 1) * TILE], cov[r * TILE:(r + 1) * TILE, c * TILE:(c + 1) * TILE], 88)
                if b: lev[l][(ac - 1 - r, c)] = b
    pos = 8 + 8 * len(lods) + sum(a * a * 8 for _, a in lods); tabs = []
    for k, (n, ac) in enumerate(lods):
        t = np.zeros((ac * ac, 2), np.uint64)
        for (ty, tx), b in sorted(lev.get(first + k, {}).items()): t[ty * ac + tx] = (pos, len(b)); pos += len(b)
        tabs.append(t)
    assert pos < 2 ** 32, 'past 4 GiB'
    os.makedirs(out, exist_ok=True); p = os.path.join(out, 'hdworld.pak')
    with open(p + '.tmp', 'wb') as f:
        f.write(b'HDW2' + struct.pack('<I', len(lods)))
        for v in lods: f.write(struct.pack('<II', *v))
        for t in tabs: f.write(t.astype(np.uint32).tobytes())
        for k in range(len(lods)):
            L = lev.get(first + k, {})
            for key in sorted(L): f.write(L[key])
    os.replace(p + '.tmp', p); print(p, '%.1f MiB' % (pos / 2 ** 20), 'levels', lods, 'tiles', [len(lev.get(first + k, {})) for k in range(len(lods))], 'squares', len(fs), 'uncovered %.5f' % (miss / max(1, len(fs))))
if __name__ == '__main__':
    k = sys.argv[1]
    if k == 'tiles': r = [int(v) for v in sys.argv[2:]]; tiles(list(zip(r[::2], r[1::2])) or [(i, j) for i in range(20) for j in range(20)])
    if k == 'size':
        fs = glob.glob(os.path.join(T, 't_*.pkl')); n = np.zeros(5)
        for f in fs:
            for (l, _, _), b in pickle.load(open(f, 'rb'))['tiles'].items(): n[l] += len(b)
        n = n / max(1, len(fs)) * 400 / 2 ** 20; print(len(fs), 'squares; the whole world: 8 px pack %.0f MiB, 4 px pack %.0f MiB' % (n.sum(), n[1:].sum()), n.round())
    if k == 'join': join(sys.argv[2], int(sys.argv[3]))
