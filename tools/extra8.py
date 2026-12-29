# Which places the grid of capture8.py leaves short of detail, and the shots that mend them (cliffs up to 1,300 m tall in
# the north: a camera over their top is 2,800 m over their foot, and the character's own height decides what is loaded).
#   python extra8.py plan     -> world8/extra.json (from the shots there are; the rest as capture8.py will take them)
#   python extra8.py run      takes them into world8/shots as x_NNN (resumable)
# A place is well shot where some picture holds it at 6.4 px a metre or more, leaning less than 0.17, with the character
# within 430 m of it (height counted: past that the ground's shape gets coarser). The seven spires and the eighth get one straight down each (l_name, wins within "reach" metres).
import sys, os, json, math, time, numpy as np, stitch8 as s
P = os.path.join(s.D, 'extra.json'); GOOD, LEAN, NEAR, ST = 6.4, .17, 430.0, 4.0
H = s.H; CEIL = np.load(os.path.join(s.D, 'ceiling.npy')); SH = np.asarray(np.load(os.path.join(os.path.dirname(s.D), 'fogzone_level.npy'), mmap_mode='r')[4::8, 4::8]) > 0
def grid(x, z, hx=164, hz=104):
    xs = np.arange(max(1, x - hx), min(10239, x + hx), ST); zs = np.arange(max(1, z - hz), min(10239, z + hz), ST)
    return xs, zs, np.asarray(H[(zs * 2).astype(int)][:, (xs * 2).astype(int)], np.float32)
def good(m, h, xs, zs, margin=12):
    u, v = s.project(m, h, xs, zs); y = m['y'] - h; f = 800 / math.tan(math.radians(m['fov'] / 2)); p = m['player']
    lean = np.maximum(np.abs(xs[None, :] - m['x']), np.abs(zs[:, None] - m['z'])) / np.maximum(y, 1)
    far = np.sqrt((xs[None, :] - p[0]) ** 2 + (zs[:, None] - p[2]) ** 2 + (h - p[1]) ** 2)
    return (u > margin) & (u < 2560 - margin) & (v > margin) & (v < 1600 - margin) & (y > 60) & (f / np.maximum(y, 1) >= GOOD) & (lean < LEAN) & (far < np.where(SH[(zs // 8).astype(int)][:, (xs // 8).astype(int)] | (h < 600), 700.0, NEAR))   # (gorge floors and sea: the character has to stay out of the Shroud)
def spot(cx, cz, level, fx, fz):
    """where the character waits: open air close to the level, out of the picture (fx, fz: its half size there), near"""
    best = None
    for r in range(0, 6):
        for a in range(24):
            x, z = cx + (fx + 14 + 25 * r) * math.cos(a * math.pi / 12), cz + (fz + 14 + 25 * r) * math.sin(a * math.pi / 12)
            if not (20 < x < 10220 and 20 < z < 10220): continue
            if abs(x - cx) < fx + 6 and abs(z - cz) < fz + 6: continue
            g = np.asarray(H[int((z - 14) * 2):int((z + 14) * 2):2, int((x - 14) * 2):int((x + 14) * 2):2]).max() + 25.0; y = max(g, min(level + 60, 2300.0))
            if SH[int(z // 8), int(x // 8)]: y = max(y, min(max(float(CEIL[int(z // 32), int(x // 32)]) + 60, g + 375), g + 675), 0)   # (out of the Shroud's top: capture8.stand)
            c = math.sqrt((x - cx) ** 2 + (z - cz) ** 2 + (y - level) ** 2)
            if y < 2320 and (best is None or c < best[0]): best = (c, x, y, z)
    return best
def shot(name, cx, cz, level, top, **k):
    sp = spot(cx, cz, level, 160, 100)
    if not sp: return None
    y = min(max(level + 1500.0, top + 250.0), sp[2] + 1990.0); fov = 2 * math.degrees(math.atan(100.0 / (y - level)))   # (the live view goes 2,000 m from the character at most)
    if y < top + 60: return None
    return dict(name=name, x=float(cx), z=float(cz), y=float(y), fov=round(float(fov), 3), player=[float(v) for v in sp[1:]], level=float(level), far=float(sp[0]), **k)
def plan():
    import capture8 as c, landmarks as l
    out, metas = [], {}; at = {k: q[1:] for q in c.stations() for k in q[0]}
    def meta(i, j):
        if (i, j) not in metas:
            f = os.path.join(s.S, 's_%02d_%02d.json' % (i, j))
            if os.path.exists(f): metas[i, j] = json.load(open(f))
            else:
                x, z = c.cell(i, j); metas[i, j] = {'x': x, 'z': z, 'y': c.camera(i, j), 'fov': c.FOV, 'player': list(at[i, j])}
        return metas[i, j]
    short = left_short = 0
    for i in range(40):
        for j in range(64):
            x, z = c.cell(i, j); xs, zs, h = grid(x, z, 128, 80); ok = np.zeros(h.shape, bool); full = grid(x, z)[2]
            for a in range(max(0, i - 1), min(40, i + 2)):
                for b in range(max(0, j - 1), min(64, j + 2)): ok |= good(meta(a, b), h, xs, zs)
            short += (~ok).mean(); tries = 0
            while (~ok).mean() > .012 and tries < 5:     # (the biggest band of heights left first)
                left = h[~ok]; tries += 1; lo = np.arange(left.min() - 1, left.max() + 1, 40.0); n = [((left >= v) & (left < v + 260)).sum() for v in lo]; v = lo[int(np.argmax(n))]; band = left[(left >= v) & (left < v + 260)]
                k = (~ok) & (h >= v) & (h < v + 260); rz, rx = np.nonzero(k); cx, cz = float(xs[rx].mean()) if np.ptp(rx) * ST < 200 else x, float(zs[rz].mean()) if np.ptp(rz) * ST < 120 else z
                q = shot('x_%02d_%02d_%d' % (i, j, tries), cx, cz, float(np.percentile(band, 80)), float(grid(cx, cz, 30, 30)[2].max()))
                if not q: break
                new = ok | good({**q}, h, xs, zs, 12)
                if new.sum() - ok.sum() < .004 * ok.size: break
                q['gain'] = float((new.sum() - ok.sum()) / ok.size); ok = new; out.append(q)
            left_short += (~ok).mean()
    for n in l.BOX:
        x, z = l.mid(n); xs, zs, h = grid(x, z, 40, 40); t = float(h.max()); g = float(np.percentile(grid(x, z, 110, 100)[2], 50)); out.append(shot('l_' + n[2:], x, z, t - .35 * max(0, t - g), t, reach=62.0))
    out = [q for q in out if q.get('gain', 1) >= .02]
    # one stop of the character for as many shots as it serves (no haze to wait for), and near stops one after the other
    def serves(p, q): return math.dist(p, (q['x'], q['level'], q['z'])) < 380 and (abs(p[0] - q['x']) > 176 or abs(p[2] - q['z']) > 116) and q['y'] > p[1] + 60 and q['y'] - p[1] < 1990
    left, stops = out[:], []
    while left:
        best = max(({'p': q['player'], 'n': [k for k in left if k is q or serves(q['player'], k)]} for q in left), key=lambda t: len(t['n'])); stops.append(best); ids = {id(k) for k in best['n']}; left = [k for k in left if id(k) not in ids]
    path, at = [], (128.0, 80.0); nstops = len(stops)
    while stops:
        t = stops.pop(min(range(len(stops)), key=lambda k: (stops[k]['p'][0] - at[0]) ** 2 + (stops[k]['p'][2] - at[1]) ** 2)); at = (t['p'][0], t['p'][2])
        for q in t['n']: path.append({**q, 'player': t['p']})
    print('stops', nstops, 'about %.0f min' % ((nstops * 7 + len(path) * 1.7) / 60))
    json.dump(path, open(P, 'w'), indent=0); print('short of detail before: %.2f%% of the world; %d extra shots, %d of them landmarks' % (100 * short / 2560, len(path), len(l.BOX)))
    import collections; B = collections.Counter(int(q['level'] // 300 * 300) for q in path); print('by level', sorted(B.items()), 'after: ', '%.2f%%' % (100 * left_short / 2560))
    print('character further than 430 m from the level:', sum(q['far'] > 430 for q in path), 'cells', len({q['name'][:7] for q in path if q['name'][0] == 'x'}))
def run():
    import capture8 as c, subprocess, shutil
    w = c.w; todo = [q for q in json.load(open(P)) if not os.path.exists(os.path.join(s.S, q['name'] + '.json'))]; print(len(todo), 'shots', flush=True); w.shoot('hud', 'hide'); os.environ.get('HD8_CLOCK') == 'held' or w.shoot('time', 'set', '12'); c.view(); last = None; t0 = time.time()
    for k, q in enumerate(todo):
        x, y, z = q['player']; near = last and math.dist(last, (x, y, z)) < 900; p = last if last and math.dist(last, (x, y, z)) < 4 else c.place(x, y, z); same = p is last; w.live('fov %.3f' % q['fov']); dist = round(q['y'] - p[1] - 1.5); w.live('%d' % dist); w.live('panto %.2f %.2f' % (q['x'] - p[0], q['z'] - p[2])); time.sleep(1.0 if same else 3.4 if near else 7.5)
        r = subprocess.run([c.EXE, '--scale', '1'], capture_output=True, text=True)
        if r.returncode: raise SystemExit('STOP: screen capture failed: ' + r.stderr[:200])
        f = os.path.join(s.S, q['name'] + '.png'); shutil.move(json.loads(r.stdout)['path'], f); m = dict(q); m.update(y=p[1] + dist + 1.5, player=p); last = p
        if k % 40 == 0 and w.hud_shows(f): os.remove(f); raise SystemExit('STOP: the HUD is in the picture')
        json.dump(m, open(f[:-4] + '.json', 'w'))
        if k % 16 == 15 or k + 1 == len(todo): print('%s %d/%d %.0f min left' % (q['name'], k + 1, len(todo), (time.time() - t0) / (k + 1) * (len(todo) - k - 1) / 60), flush=True)
    print('done', flush=True)
if __name__ == '__main__': {'plan': plan, 'run': run}[sys.argv[1]]()
