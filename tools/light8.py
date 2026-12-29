# The light of the 8 px/m shots (2026-12-28, haze off): the game's eye adaptation gives every shot its own exposure. Every
# shot gets one curve (gain and gamma, the same for the three colours) so that neighbours agree where they overlap; then
# one curve a colour for the whole world brings land to the look of the released map (stitch8.py ref). Nothing local is
# taken from the old map, so its haze stays out.
#   python light8.py cells     each shot at 4 m a pixel on the ground -> world8/cells/<name>.npz (skips the done)
#   python light8.py odd       stops of the character whose shots have another tint than their neighbours (some places have
#                              their own light: shoot them again from another height) -> world8/odd.json
#   python light8.py solve     -> world8/light.npz (stitch8.lay uses it) and how well neighbours agree
import sys, os, json, math, glob, time, numpy as np, cv2, stitch8 as s
from concurrent.futures import ProcessPoolExecutor
K = os.path.join(s.D, 'cells'); os.makedirs(K, exist_ok=True); M = 4; N = s.WORLD // M
def cells_one(n):
    o = os.path.join(K, n + '.npz'); p = os.path.join(s.S, n + '.json')
    if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(p): return 0
    m, im = s.load(n); i0, i1 = max(0, int((m['x'] - 176) // M)), min(N, int((m['x'] + 176) // M) + 1); j0, j1 = max(0, int((m['z'] - 116) // M)), min(N, int((m['z'] + 116) // M) + 1)
    h, xs, zs = s.ground(i0 * M, j0 * M, i1 * M, j1 * M, 1); u, v = s.project(m, h, xs, zs); ok = (u > 12) & (u < 2547) & (v > 12) & (v < 1587)
    a = cv2.remap(cv2.blur(im, (8, 8)), u, v, cv2.INTER_LINEAR).astype(np.float32); f = lambda q: q.reshape(q.shape[0] // M, M, q.shape[1] // M, M, -1).mean((1, 3))
    steep = np.ptp(h.reshape(h.shape[0] // M, M, h.shape[1] // M, M).transpose(0, 2, 1, 3).reshape(h.shape[0] // M, h.shape[1] // M, -1), axis=2)
    c = f(a); w = f(ok.astype(np.float32))[..., 0] > .99
    np.savez(o, c=c, ok=w & (steep < 5), box=(i0, i1, j0, j1)); return 1      # (rows from the north down; walls look different from two sides)
def cells():
    t = time.time()
    with ProcessPoolExecutor(10) as ex: n = sum(ex.map(cells_one, s.names(), chunksize=8))
    print('cells', n, '%.0f s' % (time.time() - t))
def pairs(L, step=1):
    """overlapping shots with their common cells: (a, b, colours of a, of b)"""
    ns = sorted(L); box = {n: L[n]['box'] for n in ns}
    for q, a in enumerate(ns):
        for b in ns[q + 1:]:
            A, B = box[a], box[b]; i0, i1, j0, j1 = max(A[0], B[0]), min(A[1], B[1]), max(A[2], B[2]), min(A[3], B[3])
            if i1 - i0 < 3 or j1 - j0 < 3: continue
            pa = (slice(A[3] - j1, A[3] - j0), slice(i0 - A[0], i1 - A[0])); pb = (slice(B[3] - j1, B[3] - j0), slice(i0 - B[0], i1 - B[0])); k = L[a]['ok'][pa] & L[b]['ok'][pb]
            if k.sum() >= 60: yield a, b, L[a]['c'][pa][k], L[b]['c'][pb][k]
def read(): return {n: dict(np.load(os.path.join(K, n + '.npz'))) for n in s.names() if os.path.exists(os.path.join(K, n + '.npz'))}
lg = lambda c: np.log(np.maximum(c.mean(-1), 2) / 128)        # a shot's curve: log out = p + q * log in, in the three colours' mean
def solve():
    L = read(); ns = sorted(L); at = {n: k for k, n in enumerate(ns)}; n = len(ns); P = list(pairs(L)); A = np.zeros((2 * n, 2 * n)); r = np.zeros(2 * n); print(n, 'shots', len(P), 'overlaps')
    T, _ = tints(ns, P); print('tint evened out by', np.abs(T).max(1).mean().round(1), 'levels on average, at most', np.abs(T).max().round(1)); P = [(a, b, ca + T[at[a]], cb + T[at[b]]) for a, b, ca, cb in P]
    # pa + qa * la = pb + qb * lb over the common cells (gamma near 1, gain near 0 where nothing else says so)
    for it in range(3):
        A[:] = 0; r[:] = 0
        for a, b, ca, cb in P:
            i, j = at[a], at[b]; la, lb = lg(ca), lg(cb); d = (X[2*i] + X[2*i+1] * la - X[2*j] - X[2*j+1] * lb) if it else la - lb; w = 1 / (1 + ((d - (0 if it else np.median(d))) / .06) ** 2); w = w / max(w.size, 1) * min(1, w.size / 300) * (.05 if np.median(np.abs(la - lb - np.median(la - lb))) > .12 else 1) * (1 if a[0] == b[0] == 's' else .05)
            J = np.stack([np.ones_like(la), la, -np.ones_like(lb), -lb]); I = [2*i, 2*i+1, 2*j, 2*j+1]; A[np.ix_(I, I)] += (J * w) @ J.T
        g = np.arange(n); A[2*g, 2*g] += 2e-4; A[2*g+1, 2*g+1] += .02; r[2*g+1] += .02
        X = np.linalg.solve(A, r)
    p, q = X[::2], X[1::2]; e0, e1 = [], []
    for a, b, ca, cb in P: i, j = at[a], at[b]; e0.append(np.median(np.abs(ca.mean(-1) - cb.mean(-1)))); e1.append(np.median(np.abs(curve(ca, p[i], q[i]) - curve(cb, p[j], q[j])).mean(-1)))
    print('neighbours apart, levels of 255: before median %.1f p95 %.1f; after median %.2f p95 %.2f max %.1f' % (np.median(e0), np.percentile(e0, 95), np.median(e1), np.percentile(e1, 95), max(e1))); print('gain', np.exp(np.percentile(p, (1, 50, 99))).round(2), 'gamma', np.percentile(q, (1, 50, 99)).round(2))
    worst = np.argsort(e1)[::-1][:8]; print('worst', [(P[k][0], P[k][1], round(float(e1[k]), 1)) for k in worst])
    # the world's look: land outside the Shroud, percentiles of each colour matched to the released map's
    R = np.load(os.path.join(s.D, 'ref.npy'), mmap_mode='r'); lv = np.load(os.path.join(s.E, 'fogzone_level.npy'), mmap_mode='r'); X_, Y_, U_, V_ = [], [], [], []
    for k, a in enumerate(ns):
        i0, i1, j0, j1 = L[a]['box']; dry = (np.asarray(lv[j0 * M + 2:j1 * M:M, i0 * M + 2:i1 * M:M])[::-1] == 0); f = np.asarray(R[s.WORLD - j1 * M:s.WORLD - j0 * M, i0 * M:i1 * M], np.float32); f = f.reshape(f.shape[0] // M, M, f.shape[1] // M, M, 3).mean((1, 3)); full = L[a]['ok'] & (f.max(-1) > 6); ok = full & dry; o = curve(L[a]['c'] + T[k], p[k], q[k])
        sea = full & ~dry & (o[..., 2] > 1.75 * o[..., 1]) & (f[..., 2] > 1.5 * f[..., 1])
        if sea.sum() > 100: U_.append(o[sea][::5]); V_.append(f[sea][::5])
        if ok.sum() > 100: X_.append(o[ok][::3]); Y_.append(f[ok][::3])
    # the red Shroud sea gets a match of its own (stitch8.lit mixes it in by how red the ground is)
    red = np.array([[np.median(np.concatenate(U_)[:, c]), np.median(np.concatenate(V_)[:, c])] for c in range(3)]) if U_ else np.ones((3, 2)); print('red Shroud: ours, the released', red.round())
    if X_:
        X_, Y_ = np.concatenate(X_), np.concatenate(Y_); pc = np.array([1, 3, 6, 12, 25, 40, 50, 60, 75, 88, 94, 97, 99]); tone = np.array([[np.percentile(X_[:, c], pc), np.percentile(Y_[:, c], pc)] for c in range(3)]); print('land cells', len(X_)); print(tone.round())
    else: tone = np.array([[[0, 255.], [0, 255.]]] * 3)
    np.savez(os.path.join(s.D, 'light.npz'), names=np.array(ns), p=p, q=q, tint=T, tone=tone, red=red)
def tints(ns, P, prior=1.5, most=5.0):
    """what to add to each shot's colours (sum 0) so that neighbours have the same tint; and every pair's difference"""
    at = {n: k for k, n in enumerate(ns)}; n = len(ns); A = np.eye(n) * prior; r = np.zeros((n, 3)); D = {}
    for a, b, ca, cb in P:
        e = (ca - ca.mean(-1, keepdims=True)) - (cb - cb.mean(-1, keepdims=True)); d = np.median(e, 0); i, j = at[a], at[b]
        if np.median(np.abs(e - d)) > 3 or len(e) < 150: continue          # tall things seen from two sides: says nothing about the light
        A[i, i] += 1; A[j, j] += 1; A[i, j] -= 1; A[j, i] -= 1; r[i] += d; r[j] -= d; D.setdefault(a, []).append((b, d)); D.setdefault(b, []).append((a, -d))
    return np.clip(-np.linalg.solve(A, r), -most, most), D
def odd(limit=9.0):
    L = read(); ns = sorted(L); T, D = tints(ns, pairs(L), .05)
    P = {k: tuple(round(v) for v in json.load(open(os.path.join(s.S, k + '.json')))['player']) for k in ns}; stop = {}
    for a, l in D.items():
        o = [np.abs(d).max() for b, d in l if P[b] != P[a]]
        if o: stop.setdefault(P[a], []).append((a, float(np.median(o)), len(o)))
    bad = sorted(((float(np.mean([v[1] for v in l])), p, [v[0] for v in l]) for p, l in stop.items()), reverse=True); print(len(bad), 'stops; tint against the neighbours, median %.1f p95 %.1f' % (np.median([b[0] for b in bad]), np.percentile([b[0] for b in bad], 95)))
    for v, p, l in bad[:25]: print('%5.1f' % v, p, *l)
    json.dump([[p, l, v] for v, p, l in bad if v > limit], open(os.path.join(s.D, 'odd.json'), 'w'))
def haze(limit=8.0):
    """a pale veil lies over whole stops where the area's weather setting says so: in every overlap the darkest cells tell the difference -> world8/haze.json"""
    L = read(); ns = sorted(L); P = {k: tuple(round(v) for v in json.load(open(os.path.join(s.S, k + '.json')))['player']) for k in ns}; st = sorted(set(P.values())); at = {p: k for k, p in enumerate(st)}; n = len(st); A = np.eye(n) * .02; r = np.zeros(n); acc = {}
    for a, b, ca, cb in pairs(L):
        if P[a] == P[b]: continue
        g = ca + cb; k = g[:, 0] <= np.percentile(g[:, 0], 25); acc.setdefault((P[a], P[b]), []).append((np.median(ca[k, 0] - cb[k, 0]), k.sum()))
    for (a, b), l in acc.items(): d = np.average([v[0] for v in l], weights=[v[1] for v in l]); i, j = at[a], at[b]; A[i, i] += 1; A[j, j] += 1; A[i, j] -= 1; A[j, i] -= 1; r[i] += d; r[j] -= d
    h = np.linalg.solve(A, r); h -= np.percentile(h, 25); print(n, 'stops; veil in the blue of the dark ground, percentiles 5 25 50 75 90 95 99', np.percentile(h, (5, 25, 50, 75, 90, 95, 99)).round(1))
    json.dump([[p, float(h[at[p]]), [k for k in ns if P[k] == p]] for p in sorted(st, key=lambda p: -h[at[p]])], open(os.path.join(s.D, 'haze.json'), 'w'))
    I, J = 40, 64; g = [[' '] * (I // 2) for _ in range(J // 2)]
    for k in ns:
        if k[0] == 's': v = h[at[P[k]]]; g[int(k[5:7]) // 2][int(k[2:4]) // 2] = '-' if v < -limit else '.' if v < limit else '+' if v < 2 * limit else '#'
    for row in g[::-1]: print(''.join(row))
def curve(c, p, q):
    m = np.maximum(c.mean(-1, keepdims=True), 1); return c * np.exp(p + (q - 1) * np.log(np.maximum(m, 2) / 128))
if __name__ == '__main__': {'cells': cells, 'solve': solve, 'odd': odd, 'haze': haze}[sys.argv[1]]()
