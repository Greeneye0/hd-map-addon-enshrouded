# HD world map stitcher: perspective shots from straight above -> one map with every pixel at its true ground place.
# For an output pixel at world (X, Z) with ground height h (heights.py), the shot's pixel is
#   u = cx + f (X - Xc) / (Yc - h),  v = cy - f (Z - Zc) / (Yc - h)      (north = +z = up the picture)
import numpy as np, cv2, json, sys, os
HX0, HZ0 = 2688, 256                       # heights_block.npy origin
H = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'heights_block.npy'))
def heights(x0, z0, x1, z1, ppm):
    """ground height for an output grid: rows from z1 (north) down, ppm pixels a metre"""
    xs = (np.arange(int((x1 - x0) * ppm)) + 0.5) / ppm + x0
    zs = z1 - (np.arange(int((z1 - z0) * ppm)) + 0.5) / ppm
    mx, mz = np.meshgrid(((xs - HX0) * 2).astype(np.float32), ((zs - HZ0) * 2).astype(np.float32))
    return cv2.remap(H, mx, mz, cv2.INTER_LINEAR), xs, zs
def rectify(img, cam, f, hmap, xs, zs):
    """the shot laid on the output grid; the second result marks pixels the shot really holds"""
    Xc, Yc, Zc = cam
    d = (Yc - hmap).astype(np.float32)
    u = (img.shape[1] / 2 + f * (xs[None, :] - Xc) / d).astype(np.float32)
    v = (img.shape[0] / 2 - f * (zs[:, None] - Zc) / d).astype(np.float32)
    out = cv2.remap(img, u, v, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
    ok = (u >= 1) & (u <= img.shape[1] - 2) & (v >= 1) & (v <= img.shape[0] - 2)
    return out, ok, u, v
def mosaic(shots, f, box, ppm, feather_m=10.0, gains=None, reach=None):
    """shots: [(image, (Xc, Yc, Zc))]. Each output pixel comes mostly from the shot whose middle is nearest
    (least lean, least edge darkening) among the shots that hold it; joins fade over feather_m metres.
    reach[k] > 0: a landmark's own shot, taken straight over it, wins within that many metres of its middle
    (fading back to an ordinary shot by twice that)."""
    x0, z0, x1, z1 = box
    hm, xs, zs = heights(x0, z0, x1, z1, ppm)
    acc = np.zeros(hm.shape + (3,), np.float32); wsum = np.zeros(hm.shape, np.float32)
    dist = []
    for k, (img, cam) in enumerate(shots):
        d = np.maximum(np.abs(xs[None, :] - cam[0]), np.abs(zs[:, None] - cam[2])).astype(np.float32)
        if reach is not None and reach[k] > 0: d *= 0.1 + 0.9 * np.clip((d - reach[k]) / reach[k], 0, 1)
        den = (cam[1] - hm)
        u = img.shape[1] / 2 + f * (xs[None, :] - cam[0]) / den; v = img.shape[0] / 2 - f * (zs[:, None] - cam[2]) / den
        m = 24  # (a margin: the feather must end inside the shot)
        d[~((u >= m) & (u <= img.shape[1] - m) & (v >= m) & (v <= img.shape[0] - m))] = 1e9
        dist.append(d)
    dmin = np.minimum.reduce(dist)
    for k, (img, cam) in enumerate(shots):
        w = np.clip(1.0 - (dist[k] - dmin) / feather_m, 0, 1).astype(np.float32)
        w[dist[k] >= 1e8] = 0
        if not w.any(): continue
        o, ok, _, _ = rectify(img, cam, f, hm, xs, zs)
        g = 1.0 if gains is None else gains[k]
        acc += o.astype(np.float32) * g * w[..., None]; wsum += w
    return (acc / np.maximum(wsum, 1e-6)[..., None]).clip(0, 255).astype(np.uint8), wsum > 0
def fit_light(shots, f, box, ppm=0.5):
    """Brightness model from the overlaps: every shot has its own gain (the game's automatic exposure) and all share
    one darkening toward the edges, V(r) = exp(a r^2 + b r^4), r = distance from the picture's middle / half diagonal.
    Where two shots show the same ground: log Ia - log Ib = ga - gb + a (ra^2 - rb^2) + b (ra^4 - rb^4)."""
    hm, xs, zs = heights(*box, ppm)
    L = []
    for img, cam in shots:
        small = cv2.GaussianBlur(img, (0, 0), 1.5 / ppm)
        o, ok, u, v = rectify(small, cam, f, hm, xs, zs)
        r2 = ((u - img.shape[1] / 2) ** 2 + (v - img.shape[0] / 2) ** 2) / ((img.shape[1] / 2) ** 2 + (img.shape[0] / 2) ** 2)
        L.append((np.log(o.astype(np.float32).mean(axis=2) + 4.0), ok, r2))
    n = len(shots); rows, rhs = [], []
    for a in range(n):
        for b in range(a + 1, n):
            m = L[a][1] & L[b][1]
            if m.sum() < 200: continue
            d = (L[a][0] - L[b][0])[m]; ra, rb = L[a][2][m], L[b][2][m]
            keep = np.abs(d - np.median(d)) < 0.5  # (moving cloud, shadows: left out)
            for dd, x, y in zip(d[keep][::7], ra[keep][::7], rb[keep][::7]):
                row = np.zeros(n + 2, np.float32); row[a], row[b] = 1, -1; row[n], row[n + 1] = x - y, x * x - y * y
                rows.append(row); rhs.append(dd)
    A = np.array(rows); y = np.array(rhs)
    A = np.vstack([A, np.r_[np.ones(n), 0, 0][None] * 10]); y = np.r_[y, 0]  # (gains average to none)
    sol = np.linalg.lstsq(A, y, rcond=None)[0]
    return sol[:n], sol[n], sol[n + 1], float(np.sqrt(np.mean((A[:-1] @ sol - y[:-1]) ** 2))), float(np.sqrt(np.mean(y[:-1] ** 2)))
def relight(img, gain, a, b):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r2 = ((xx - w / 2) ** 2 + (yy - h / 2) ** 2) / ((w / 2) ** 2 + (h / 2) ** 2)
    return (img.astype(np.float32) * np.exp(-(gain + a * r2 + b * r2 * r2))[..., None]).clip(0, 255).astype(np.uint8)
