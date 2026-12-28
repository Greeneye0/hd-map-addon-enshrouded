# Stitches one captured block of the whole-world run (world_capture.py): <block folder>/shots.json -> <block folder>.jpg
# (2 px a metre, north up, the block centre +-720 m) and <block folder>.json {west, south, ppm, covered, rms}.
# HDW_PPM: px a metre (default 2); HDW_W: write <HDW_W>\<block>.jpg/.json instead (the shots stay where they are).
import sys, os, json, math, cv2, numpy as np
import stitch
d = sys.argv[1].rstrip('/\\'); meta = json.load(open(os.path.join(d, 'shots.json'))); ppm = float(os.environ.get('HDW_PPM', '2'))
dest = os.path.join(os.environ['HDW_W'], os.path.basename(d)) if os.environ.get('HDW_W') else d
hp = os.path.join(os.path.dirname(d), meta['heights'])
if not os.path.exists(hp): hp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'world', os.path.basename(meta['heights']))   # (a take moved aside, e.g. holes\)
stitch.H = np.load(hp); stitch.HX0, stitch.HZ0 = meta['hx0'], meta['hz0']
pos = stitch.H[stitch.H > 0]   # (no ground in the data = open water: about the lowest ground there)
if pos.size: stitch.H = np.where(stitch.H > 0, stitch.H, np.percentile(pos[::97], 2)).astype(np.float32)
f = 800 / math.tan(math.radians(meta['fov'] / 2)); cx, cz = meta['centre']
shots = [(cv2.imread(os.path.join(d, s['file'])), (s['x'], s['y'], s['z'])) for s in meta['shots']]
box = (cx - 720, cz - 720, cx + 720, cz + 720)
g, a, b, rms, rms0 = stitch.fit_light(shots, f, (cx - 1000, cz - 880, cx + 1000, cz + 880))
print('gains', np.round(np.exp(g), 3), 'a %.3f b %.3f' % (a, b), 'rms %.3f (before %.3f)' % (rms, rms0))
fixed = [(stitch.relight(img, g[k], a, b), cam) for k, (img, cam) in enumerate(shots)]

def fit_color(shots, f, box, ppm=0.5):
    """2026-12-12: a haze that builds up around the character tints the shots, each its own amount (bands where shots
    meet, on land and sea). Per shot and colour out = in * g + o so overlapping shots agree, matched to the clearest
    shot (the most colour in it). Off with HDW_NOCOLOR=1."""
    hm, xs, zs = stitch.heights(*box, ppm)
    R = []
    for img, cam in shots:
        o_, ok, _, _ = stitch.rectify(cv2.GaussianBlur(img, (0, 0), 1.5 / ppm), cam, f, hm, xs, zs)
        inworld = ((xs[None, :] > 4) & (xs[None, :] < 10236)) & ((zs[:, None] > 4) & (zs[:, None] < 10236))   # (past the world's edge: sky)
        R.append((o_.astype(np.float32), ok & (o_.max(2) > 8) & inworld))
    n = len(shots); P = []
    for a_ in range(n):
        for b_ in range(a_ + 1, n):
            m = R[a_][1] & R[b_][1]
            if m.sum() < 300: continue
            A, B = R[a_][0][m][::5], R[b_][0][m][::5]
            d = A.mean(1) - B.mean(1); keep = np.abs(d - np.median(d)) < 40   # (moving things left out)
            P.append((a_, b_, A[keep], B[keep]))
    if not P: return None
    sat = []
    for o_, ok in R:
        px = o_[ok]
        sat.append(float(np.median((px.max(1) - px.min(1)) / (px.max(1) + 1))) if len(px) > 500 else 0.0)
    ref = int(np.argmax(sat)); others = [k for k in range(n) if k != ref]; idx = {k: i for i, k in enumerate(others)}
    def solve(eqs):   # eqs: (a, b, value) for x_a - x_b = value; the shots' average stays as shot
        M = np.zeros((len(eqs) + n + 1, n)); y = np.zeros(len(eqs) + n + 1)
        for r, (a_, b_, v) in enumerate(eqs): M[r, a_] += 1; M[r, b_] -= 1; y[r] = v
        for i in range(n): M[len(eqs) + i, i] = 0.05   # (weakly: as shot)
        M[-1, :] = 20.0; return np.linalg.lstsq(M, y, rcond=None)[0]
    G = np.ones((n, 3), np.float32); O = np.zeros((n, 3), np.float32)
    for c in range(3):   # contrast first (log), then the level
        lg = solve([(a_, b_, float(np.log(B[:, c].std() + 1) - np.log(A[:, c].std() + 1))) for a_, b_, A, B in P])
        G[:, c] = np.exp(np.clip(lg, -0.7, 0.7))
        O[:, c] = solve([(a_, b_, float(B[:, c].mean() * G[b_, c] - A[:, c].mean() * G[a_, c])) for a_, b_, A, B in P])
    err0 = [np.abs(A.mean(0) - B.mean(0)).mean() for a_, b_, A, B in P]
    err1 = [np.abs((A * G[a_] + O[a_]).mean(0) - (B * G[b_] + O[b_]).mean(0)).mean() for a_, b_, A, B in P]
    if os.environ.get('HDW_COLORDBG'): print('G', np.round(G, 2).tolist(), 'O', np.round(O, 1).tolist())
    use = np.mean(err1) < 0.5 * np.mean(err0)   # (only where it clearly helps: a small step is the ground itself)
    print('colour: step where shots meet %.1f -> %.1f%s' % (np.mean(err0), np.mean(err1), '' if use else ' (not used)'))
    return (G, O) if use else None

if os.environ.get('HDW_NOCOLOR') != '1':
    gc = fit_color(fixed, f, (cx - 1000, cz - 880, cx + 1000, cz + 880))
    if gc:
        fixed = [((img.astype(np.float32) * gc[0][k] + gc[1][k]).clip(0, 255).astype(np.uint8), cam) for k, (img, cam) in enumerate(fixed)]
m, ok = stitch.mosaic(fixed, f, box, ppm, feather_m=12.0, reach=[0.0] * len(shots))
cv2.imwrite(dest + '.jpg', m, [cv2.IMWRITE_JPEG_QUALITY, 92])
json.dump({'west': box[0], 'south': box[1], 'ppm': ppm, 'covered': float(ok.mean()), 'rms': float(rms)}, open(dest + '.json', 'w'))
print(m.shape, 'covered', ok.mean())
