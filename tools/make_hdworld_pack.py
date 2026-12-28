# Builds the HD world map's data for the map mod (src/hd_world.inl):
#   hdworld.pak  "HDW2", u32 lods; per lod: u32 n (pixels across the 10,240 m world), u32 tiles across;
#                then per lod, per tile (ty * across + tx; ty 0 = south): u32 offset, u32 size (0 = no picture there);
#                then the pictures: 256 px JPEG where the photos cover the whole tile, PNG with alpha where they don't.
#                Rows inside a picture run north to south. Lod 0 is HDW_PPM px a metre (default 2), each next one half.
#   hdzones.bin  "HDZ1", u32 n (10240), u32 run bytes: the Flame level each metre's Shroud zone needs (the game's FogZone
#                map data), rows z ascending, as runs {u16 count, u8 level} that never cross a row; then u32 256 and the
#                Shroud cloud texture (256x256 RGB).
# The photos carry NO Shroud; the mod draws it from hdzones.bin for the player's Flame level.
# usage: python make_hdworld_pack.py <out folder> world            (every world/b_*.jpg with its .json: world_capture.py)
#        python make_hdworld_pack.py <out folder> <stitched image> <west x> <south z> <px a metre> [more ...]
# Where blocks overlap they are cross-faded over the overlap; each block is first gained to agree with its neighbours.
# fogzone_level.npy and fogZoneNormal.png (for hdzones.bin) come out of the released hdzones.bin: unpack_hdmap.py zones.
# HDW_PPM = lod 0's px a metre (4 since 2026-12-12; the block pictures should be stitched at it), HDW_W = the block folder.
import sys, os, glob, json, struct, numpy as np, cv2
E = os.path.dirname(os.path.abspath(__file__))
WORLD, TILE, PPM0 = 10240, 256, float(os.environ.get('HDW_PPM', '2'))
WDIR = os.path.abspath(os.environ['HDW_W']) if os.environ.get('HDW_W') else os.path.join(E, 'world')
QUALITY = 88
HOLE = float(os.environ.get('HDW_HOLE', '8'))   # a pixel this dark or darker = nothing seen there; -1 for the night set, where dark is the picture (2026-12-18)

class Src:
    def __init__(self, path, west, south, ppm):
        self.path, self.west, self.south, self.ppm = path, west, south, ppm
        self.gain = np.ones(3, np.float32); self.off = np.zeros(3, np.float32); self.img = None
        h, w = cv2.imread(path, cv2.IMREAD_REDUCED_COLOR_8).shape[:2]; self.w, self.h = w * 8, h * 8
        img = cv2.imread(path); self.h, self.w = img.shape[:2]
        self.small = cv2.resize(img, None, fx=1 / (8 * ppm), fy=1 / (8 * ppm), interpolation=cv2.INTER_AREA).astype(np.float32)   # for the gains: 1/8 px a metre
        self.east, self.north = west + self.w / ppm, south + self.h / ppm
    def load(self, cache):
        if self.img is None:
            if len(cache) >= 6: cache.pop(0).img = None
            self.img = cv2.imread(self.path); cache.append(self)
        return self.img

def gains(srcs):
    """per block and colour, out = in * gain + offset, so neighbours agree where they overlap: contrast first (the haze some
    blocks were shot in flattens it), then the level. Solved over all overlaps at once; the median block stays as shot."""
    n = len(srcs); pairs = []
    for a in range(n):
        for b in range(a + 1, n):
            A, B = srcs[a], srcs[b]
            x0, x1 = max(A.west, B.west), min(A.east, B.east); z0, z1 = max(A.south, B.south), min(A.north, B.north)
            if x1 - x0 < 16 or z1 - z0 < 16: continue
            w_, h_ = int((x1 - x0) / 8), int((z1 - z0) / 8)
            def part(S):
                k = 1 / 8; c0 = int(round((x0 - S.west) * k)); r0 = int(round((S.north - z1) * k))
                return S.small[r0:r0 + h_, c0:c0 + w_]
            pa, pb = part(A), part(B)
            if pa.shape != pb.shape or pa.size == 0: continue
            ok = (pa.max(2) > HOLE) & (pb.max(2) > HOLE)          # (black = no picture there)
            if ok.sum() < 40: continue
            pairs.append((a, b, pa[ok], pb[ok]))
    if not pairs: return
    def solve(rows, rhs, wts):
        M = np.array(rows) * np.array(wts)[:, None]; R = np.array(rhs) * np.array(wts)[:, None]
        M = np.vstack([M, np.eye(n) * 0.02]); R = np.vstack([R, np.zeros((n, 3))])
        g, *_ = np.linalg.lstsq(M, R, rcond=None); return g - np.median(g, 0)
    rows = []; rhs = []; wts = []
    for a, b, pa, pb in pairs:
        sa, sb = pa.std(0), pb.std(0)
        if min(sa.min(), sb.min()) < 4: continue            # (flat Shroud sea: no contrast to compare)
        r = np.zeros(n); r[a], r[b] = 1, -1; rows.append(r); rhs.append(np.full(3, np.mean(np.log(sb) - np.log(sa)))); wts.append(1.0)   # (one contrast for all three colours)
    ga = np.exp(np.clip(solve(rows, rhs, wts), -0.5, 0.6)) if rows else np.ones((n, 3))
    rows = []; rhs = []; wts = []
    for a, b, pa, pb in pairs:
        r = np.zeros(n); r[a], r[b] = 1, -1; rows.append(r); rhs.append(pb.mean(0) * ga[b] - pa.mean(0) * ga[a]); wts.append(1.0)
    off = solve(rows, rhs, wts)
    for k, S in enumerate(srcs): S.gain = ga[k].astype(np.float32); S.off = off[k].astype(np.float32)
    err0 = np.mean([np.abs(pa.mean(0) - pb.mean(0)).mean() for a, b, pa, pb in pairs])
    err1 = np.mean([np.abs(pa.mean(0) * ga[a] + off[a] - pb.mean(0) * ga[b] - off[b]).mean() for a, b, pa, pb in pairs])
    print('block contrast %.2f..%.2f, level %+.0f..%+.0f; mean step at a border %.1f -> %.1f' % (ga.min(), ga.max(), off.min(), off.max(), err0, err1))

def sea_weight(bgr):
    """how much a colour is the Shroud sea (its red-purple surface, clean or hazed): 0 land .. 1 sea"""
    b, g, r = bgr[..., 0], bgr[..., 1], bgr[..., 2]
    s1 = np.clip(((r - g) / (r + 1.0) - 0.22) / 0.15, 0, 1)    # red well over green (land: red at or under green)
    s2 = np.clip((r - 0.85 * b) / 20.0 + 0.5, 0, 1)            # and not blue (the blue-grey rock at its shores)
    return s1 * s2

def even_sea(srcs):
    """2026-12-12: the Shroud sea is one texture everywhere, but a haze that builds up around the character during the
    capture tinted it shot by shot (strips at the world's edges). Per block a smooth field: the sea's own average colour
    around each place (48 m), and what it takes to turn that into the clean sea's colour; tile0 adds it to sea pixels."""
    lows = []
    for S in srcs:
        sm = S.small * S.gain + S.off; w = sea_weight(sm)
        num = cv2.GaussianBlur(sm * w[..., None], (0, 0), 6); den = cv2.GaussianBlur(w, (0, 0), 6)
        S.sea_low = num / np.maximum(den, 1e-3)[..., None]; S.sea_den = den
        sel = den > 0.9
        if sel.any(): lows.append(S.sea_low[sel])
    if not lows: return
    L = np.concatenate(lows); red = L[:, 2] - L[:, 0]
    clean = L[red >= np.percentile(red, 90)]; target = np.median(clean, 0).astype(np.float32)
    for S in srcs:
        S.sea_delta = ((target - S.sea_low) * np.clip(S.sea_den / 0.3, 0, 1)[..., None]).astype(np.float32)
    print('sea evened to BGR %s (from %d sea samples)' % (np.round(target), len(L)), flush=True)

def preview(srcs, path):
    P = np.zeros((1280, 1280, 3), np.float32); Wt = np.zeros((1280, 1280), np.float32)
    for S in srcs:
        m = np.clip(S.small * S.gain + S.off, 0, 255); n_ = m.shape[0]; valid = (S.small.max(2) > HOLE).astype(np.float32)
        d = np.minimum(np.arange(n_) + 0.5, n_ - np.arange(n_) - 0.5); w = np.clip(np.minimum(d[None, :], d[:, None]) / 5.0, 0.02, 1) * valid
        x = int(S.west / 8); y = 1280 - int(S.south / 8) - n_; y0 = max(y, 0); x1 = min(x + n_, 1280)
        P[y0:y + n_, x:x1] += (m * w[..., None])[y0 - y:, :x1 - x]; Wt[y0:y + n_, x:x1] += w[y0 - y:, :x1 - x]
    cv2.imwrite(path, np.clip(P / np.maximum(Wt, 1e-6)[..., None], 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])

def tile0(srcs, cache, tx, ty):
    """lod 0 tile (BGR float, weight) from every source over it, cross-faded by the distance to each source's edge"""
    tm = TILE / PPM0; x0, ztop = tx * tm, (ty + 1) * tm
    acc = np.zeros((TILE, TILE, 3), np.float32); wsum = np.zeros((TILE, TILE), np.float32)
    u = (np.arange(TILE) + 0.5) / PPM0
    for S in srcs:
        if S.east <= x0 or S.west >= x0 + tm or S.north <= ztop - tm or S.south >= ztop: continue
        xs = x0 + u; zs = ztop - u
        mx = ((xs - S.west) * S.ppm - 0.5).astype(np.float32); my = ((S.north - zs) * S.ppm - 0.5).astype(np.float32)
        inx = (mx >= 0) & (mx <= S.w - 1); iny = (my >= 0) & (my <= S.h - 1)
        if not inx.any() or not iny.any(): continue
        img = S.load(cache)
        pix = cv2.remap(img, np.tile(mx, (TILE, 1)), np.tile(my[:, None], (1, TILE)), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        hole = pix.max(2) <= HOLE                                   # (black in a picture = nothing seen there: leave it to the neighbours)
        pix = pix * S.gain + S.off
        if getattr(S, 'sea_delta', None) is not None:   # (the sea evened: the smooth field, on pixels whose own colour is sea)
            k = 1.0 / (8 * S.ppm); dm = S.sea_delta
            dl = cv2.remap(dm, np.tile(mx * k - 0.5 + 0.5 * k, (TILE, 1)).astype(np.float32), np.tile((my * k - 0.5 + 0.5 * k)[:, None], (1, TILE)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            pix = pix + dl * sea_weight(cv2.GaussianBlur(pix, (0, 0), 3))[..., None]
        dx = np.minimum(xs - S.west, S.east - xs); dz = np.minimum(zs - S.south, S.north - zs)
        w = np.clip(np.minimum(dx[None, :], dz[:, None]) / 40.0, 0, 1) * (inx[None, :] & iny[:, None])
        w = np.maximum(w, 1e-3 * (inx[None, :] & iny[:, None]))
        w = w * ~hole
        acc += pix * w[..., None]; wsum += w
    if not wsum.any(): return None
    cov = wsum > 0
    out = np.zeros((TILE, TILE, 3), np.uint8); out[cov] = np.clip(acc[cov] / wsum[cov][:, None], 0, 255)
    return out, cov

def encode(bgr, cov):
    if cov.all(): return cv2.imencode('.jpg', bgr, [cv2.IMWRITE_JPEG_QUALITY, QUALITY])[1].tobytes()
    return cv2.imencode('.png', np.dstack([bgr, cov.astype(np.uint8) * 255]))[1].tobytes()
def decode(blob):
    im = cv2.imdecode(np.frombuffer(blob, np.uint8), cv2.IMREAD_UNCHANGED)
    if im.shape[2] == 4: return im[..., :3], im[..., 3] > 0
    return im, np.ones(im.shape[:2], bool)

def main():
    out = sys.argv[1].rstrip('/\\') + '/'; a = sys.argv[2:]; srcs = []
    if a == ['world']:
        for j in sorted(glob.glob(os.path.join(WDIR, 'b_*.json'))):
            m = json.load(open(j)); srcs.append(Src(j[:-5] + '.jpg', m['west'], m['south'], m['ppm']))
    else:
        for i in range(0, len(a), 4): srcs.append(Src(a[i], float(a[i + 1]), float(a[i + 2]), float(a[i + 3])))
    if not srcs: raise SystemExit('no pictures: see the usage at the top of this file')
    for f in ('fogzone_level.npy', 'fogZoneNormal.png'):
        if not os.path.exists(os.path.join(E, f)): raise SystemExit(f + ' is missing: run  python unpack_hdmap.py zones <hdzones.bin>  first')
    os.makedirs(out, exist_ok=True)
    print(len(srcs), 'pictures'); gains(srcs)
    if os.environ.get('HDW_NOSEA') != '1': even_sea(srcs)   # (off for the night set: dark ground reads as sea and was painted red, 2026-12-18)
    if os.environ.get('HDW_PREVIEW'): preview(srcs, os.environ['HDW_PREVIEW']); return
    lods = []; n = int(WORLD * PPM0)
    while True:
        lods.append((n, (n + TILE - 1) // TILE))
        if n <= TILE: break
        n //= 2
    level = {}; cache = []; tm = TILE / PPM0; todo = set()
    for S in srcs:
        for ty in range(max(0, int(S.south // tm)), min(lods[0][1], int(np.ceil(S.north / tm)))):
            for tx in range(max(0, int(S.west // tm)), min(lods[0][1], int(np.ceil(S.east / tm)))): todo.add((ty, tx))
    for ty, tx in sorted(todo):
        t = tile0(srcs, cache, tx, ty)
        if t: level[(ty, tx)] = encode(*t)
    all_levels = [level]; print('lod 0:', len(level), 'tiles', sum(len(b) for b in level.values()) >> 20, 'MiB', flush=True)
    for k in range(1, len(lods)):
        prev = all_levels[-1]; cur = {}
        for (py, px) in sorted({(ty // 2, tx // 2) for ty, tx in prev}):
            big = np.zeros((TILE * 2, TILE * 2, 3), np.uint8); cov = np.zeros((TILE * 2, TILE * 2), bool)
            for cy in (0, 1):
                for cx in (0, 1):
                    b = prev.get((py * 2 + cy, px * 2 + cx))
                    if b is None: continue
                    im, c = decode(b); r0 = (1 - cy) * TILE; c0 = cx * TILE      # (child rows: north first; ty counts from the south)
                    big[r0:r0 + TILE, c0:c0 + TILE] = im; cov[r0:r0 + TILE, c0:c0 + TILE] = c
            w = cov.astype(np.float32); ws = cv2.resize(w, (TILE, TILE), interpolation=cv2.INTER_AREA)
            small = cv2.resize(big.astype(np.float32) * w[..., None], (TILE, TILE), interpolation=cv2.INTER_AREA)
            c2 = ws > 0.5; img = np.zeros((TILE, TILE, 3), np.uint8); img[c2] = np.clip(small[c2] / ws[c2][:, None], 0, 255)
            if c2.any(): cur[(py, px)] = encode(img, c2)
        all_levels.append(cur)
    pos = 8 + 8 * len(lods) + sum(ac * ac * 8 for _, ac in lods); tables = []
    for (n, ac), lv in zip(lods, all_levels):
        t = np.zeros((ac * ac, 2), np.uint32)
        for (ty, tx), b in sorted(lv.items()): t[ty * ac + tx] = (pos, len(b)); pos += len(b)
        tables.append(t)
    with open(out + 'hdworld.pak', 'wb') as f:
        f.write(b'HDW2' + struct.pack('<I', len(lods)))
        for n, ac in lods: f.write(struct.pack('<II', n, ac))
        for t in tables: f.write(t.tobytes())
        for lv in all_levels:
            for key in sorted(lv): f.write(lv[key])
    print('hdworld.pak %.1f MiB, tiles per lod %s' % (pos / 1048576, [len(lv) for lv in all_levels]))
    lvl = np.load(os.path.join(E, 'fogzone_level.npy')); runs = bytearray()
    flat = lvl.reshape(-1); edges = np.union1d(np.flatnonzero(np.diff(flat)) + 1, np.arange(lvl.shape[1], flat.size, lvl.shape[1]))   # (a run never crosses a row)
    starts = np.concatenate([[0], edges]); ends = np.concatenate([edges, [flat.size]])
    for s, e in zip(starts.tolist(), ends.tolist()):
        v = int(flat[s]); c = e - s
        while c > 0: m = min(c, 65535); runs += struct.pack('<HB', m, v); c -= m
    tex = cv2.cvtColor(cv2.imread(os.path.join(E, 'fogZoneNormal.png')), cv2.COLOR_BGR2RGB)
    with open(out + 'hdzones.bin', 'wb') as f:
        f.write(b'HDZ1' + struct.pack('<II', lvl.shape[0], len(runs))); f.write(runs); f.write(struct.pack('<I', 256)); f.write(tex.tobytes())
    print('hdzones.bin %.1f MiB' % ((12 + len(runs) + 4 + 256 * 256 * 3) / 1048576))
main()
