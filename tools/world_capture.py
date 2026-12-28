# The whole-world HD map capture: block by block, the character teleported to a safe spot near each block.
#   python world_capture.py plan                 -> world/plan.json: the blocks, each with a safe landing spot (or skipped)
#   python world_capture.py run [first [count]]  -> captures the planned blocks not done yet (resumable), stitching each
#                                                   in the background; stops at once if the character is not where it
#                                                   was sent (died / respawned) or the game stops answering
#   python world_capture.py restore              -> the game back as it was (view off, fog, clock, world settings, HUD)
# Each block is 1,440 m square (as the proven test block), centres 1,360 m apart. A landing spot is never in Shroud
# (the game's zone data, 40 m clear all round), on ground above the lowest ground of the block (not the sea bed).
# Needs: the game in a world it hosts, map mod dev build (live view), Quick Deposit dev bridge, Embervale Teleport.
import sys, os, json, math, subprocess, time, shutil, numpy as np
E = os.path.dirname(os.path.abspath(__file__))
MCP = os.environ.get('ENSHROUDED_MCP', r'..\QuickDeposit\tools\mcp')  # the dev bridge's folder (not included)
RES = r'C:\mods\enshrouded\UnlockMapMarkers\tools\resources'
W = os.path.join(E, 'world'); os.makedirs(W, exist_ok=True)
HOUR = os.environ.get('HDW_HOUR', '12')   # the held clock: 12 for the day map, 0 for the night map (2026-12-18)
STEP, HALF, WORLD = 1360, 720, 10240
ROWS = [-625, -375, -125, 125, 375, 625]; COLS = [-600, -200, 200, 600]

def bridge(op, args=None, check=True):
    r = subprocess.run(['node', 'call.mjs', op] + ([json.dumps(args)] if args is not None else []), cwd=MCP, capture_output=True, text=True)
    if r.returncode:
        if check: raise SystemExit('bridge %s failed: %s' % (op, (r.stderr or r.stdout).strip()[:300]))
        return None
    try: return json.loads(r.stdout)
    except ValueError: return r.stdout
def live(v): bridge('map', {'action': 'live', 'value': v})
def shoot(*a):
    r = subprocess.run([sys.executable, 'shoot.py'] + list(a), cwd=MCP, capture_output=True, text=True)
    if r.returncode or '"error"' in r.stdout: raise SystemExit('shoot %s failed: %s' % (' '.join(a), (r.stderr or r.stdout).strip()[:300]))
def position():
    s = bridge('status', check=False)
    def find(o):
        if isinstance(o, dict):
            for k in ('position', 'pos', 'player'):
                v = o.get(k)
                if isinstance(v, dict) and 'x' in v and 'z' in v: return float(v['x']), float(v.get('y', 0)), float(v['z'])
                if isinstance(v, (list, tuple)) and len(v) == 3: return tuple(float(t) for t in v)
            for v in o.values():
                r = find(v)
                if r: return r
        return None
    return find(s) if s else None

def hud_shows(path):
    """the health bar (a long bright green strip at the top left) is in the shot: the HUD was not hidden (2026-12-10)"""
    import cv2
    im = cv2.imread(path); h, w = im.shape[:2]; top = im[int(h * 0.02):int(h * 0.06), :int(w * 0.34)].astype(int)
    green = (top[..., 1] > 150) & (top[..., 1] > top[..., 0] + 50) & (top[..., 1] > top[..., 2] + 40)
    return green.any(0).mean() > 0.7

def heights_for(cx, cz):
    x0 = max(0, int((cx - 1100) // 128) * 128); z0 = max(0, int((cz - 1100) // 128) * 128)
    x1 = min(WORLD, int(math.ceil((cx + 1100) / 128)) * 128); z1 = min(WORLD, int(math.ceil((cz + 1100) / 128)) * 128)
    f = os.path.join(W, 'h_%d_%d.npy' % (x0, z0))
    if not os.path.exists(f):
        r = subprocess.run([sys.executable, os.path.join(E, 'heights.py'), str(x0), str(z0), str(x1), str(z1), f], cwd=RES, capture_output=True, text=True)
        if r.returncode or not os.path.exists(f): raise SystemExit('heights failed: ' + (r.stderr or r.stdout)[-400:])
    return f, x0, z0

def plan():
    lvl = np.load(os.path.join(E, 'fogzone_level.npy'), mmap_mode='r')
    # hazards from the top voxel of each 2 m column and the water map ([z, x], 2 m a cell): tar (the character died in it,
    # 2026-12-10), acidic mycelium, toxic and Shroud slime, underwater mud; none of it, and no water, within 40 m
    surf = np.load(os.path.join(RES, 'surface_L4.npy'), mmap_mode='r'); water = np.load(os.path.join(RES, 'water_2m.npy'), mmap_mode='r')
    def hazard(x, z):
        # lava is material 34 (no name in the table; both deaths in Cinder's Cradle were on it, 2026-12-11); ids over 116
        # are unknown (184 lay around the tar death spot). 60 m clear of all of it.
        r, c = int(z) // 2, int(x) // 2
        a = np.asarray(surf[max(0, r - 30):r + 31, max(0, c - 30):c + 31])
        return bool(np.isin(a, (34, 51, 71, 49, 94, 91)).any() or (a > 116).any() or np.asarray(water[max(0, r - 30):r + 31, max(0, c - 30):c + 31]).any())
    blocks = []
    n = int(math.ceil((WORLD - 2 * HALF) / STEP)) + 1
    for j in range(n):
        for i in range(n):
            cx, cz = HALF + i * STEP, HALF + j * STEP
            f, x0, z0 = heights_for(cx, cz); h = np.load(f, mmap_mode='r')          # [z, x], 0.5 m a cell
            def hat(x, z):
                r, c = int((z - z0) * 2), int((x - x0) * 2)
                return float(h[r, c]) if 0 <= r < h.shape[0] and 0 <= c < h.shape[1] else None
            hb = np.asarray(h[::16, ::16]); solid = hb[hb > 0]
            b = {'i': i, 'j': j, 'cx': cx, 'cz': cz, 'heights': os.path.basename(f), 'hx0': x0, 'hz0': z0}
            if solid.size < hb.size * 0.02: b['skip'] = 'no ground'; blocks.append(b); continue
            low = float(np.percentile(solid, 5)); b['low'] = low; b['high'] = float(solid.max())
            # candidates on a 40 m grid within 600 m of the centre: no Shroud within 40 m, ground 6 m over the block's low
            # ground (off the sea bed and shores), gentle slope; the nearest to the centre wins
            best = None
            for dz in range(-840, 841, 40):
                for dx in range(-840, 841, 40):
                    x, z = cx + dx, cz + dz
                    if not (60 <= x < WORLD - 60 and 60 <= z < WORLD - 60): continue
                    if np.asarray(lvl[int(z) - 40:int(z) + 41:8, int(x) - 40:int(x) + 41:8]).any(): continue
                    if hazard(x, z): continue
                    y = hat(x, z)
                    if y is None or y <= 0 or y < low + 6: continue
                    ring = [hat(x + a, z + c) for a, c in ((8, 0), (-8, 0), (0, 8), (0, -8))]
                    if any(v is None or abs(v - y) > 4 for v in ring): continue
                    d = dx * dx + dz * dz
                    if best is None or d < best[0]: best = (d, x, z, y)
            if best is None: b['skip'] = 'no safe landing spot'
            else: b['land'] = [best[1], best[2]]; b['landY'] = best[3]
            blocks.append(b)
            print(i, j, b.get('skip') or ('land %d,%d y %.0f' % (best[1], best[2], best[3])), flush=True)
    json.dump(blocks, open(os.path.join(W, 'plan.json'), 'w'), indent=1)
    print(len(blocks), 'blocks,', sum(1 for b in blocks if 'land' in b), 'to capture')

def setup_view():
    for v in ('clean 1', 'lights 0', 'zmax 2000', 'shroud 0', 'on', 'mode 0', 'north 1', 'tilt 90', 'fov 20', '1500', 'panto 0 0'): live(v); time.sleep(0.15)
def view_off():
    for v in ('panto 0 0', 'fov 0', 'off'): live(v); time.sleep(0.2)

def capture_block(b):
    name = 'b_%d_%d' % (b['i'], b['j']); out = os.path.join(W, name); os.makedirs(out, exist_ok=True)
    view_off(); time.sleep(2.5)
    p = None
    for attempt in range(8):   # (an enemy's hit interrupts the 7 s cast: ask again)   # (one retry: a teleport asked while the view was still switching off was dropped, 2026-12-10)
        bridge('teleport', {'x': b['land'][0], 'z': b['land'][1]})
        time.sleep(14)
        p = None
        for _ in range(20):
            q = position()
            if q and p and abs(q[0] - p[0]) < 0.5 and abs(q[1] - p[1]) < 0.5 and abs(q[2] - p[2]) < 0.5: break
            p = q; time.sleep(1.5)
        if not p: raise SystemExit('STOP: no position from the game after the teleport to %s' % b['land'])
        if abs(p[0] - b['land'][0]) <= 40 and abs(p[2] - b['land'][1]) <= 40: break
        print('not at the landing spot (%.0f, %.0f)%s' % (p[0], p[2], ', asking again' if attempt < 7 else ''), flush=True)
    else:
        raise SystemExit('STOP: the character is at %.0f, %.0f, not at %s (died or the teleport failed)' % (p[0], p[2], b['land']))
    px, py, pz = p
    setup_view(); time.sleep(6)
    targets = []
    for r, dz in enumerate(ROWS):
        for dx in (COLS if r % 2 == 0 else COLS[::-1]): targets.append((b['cx'] + dx, b['cz'] + dz))
    shots = []; t0 = time.time()
    for n, (x, z) in enumerate(targets):
        q = position()   # (an enemy can push the character about: aim from where it is now)
        if not q or abs(q[0] - b['land'][0]) > 80 or abs(q[2] - b['land'][1]) > 80: raise SystemExit('STOP: the character left the landing spot during the block (%s)' % (q,))
        px, py, pz = q
        live('panto %.2f %.2f' % (x - px, z - pz))
        time.sleep(9 if n == 0 else 3.5)
        r = subprocess.run([os.path.join(MCP, 'capture-game-window.exe'), '--scale', '1'], capture_output=True, text=True)
        if r.returncode: raise SystemExit('STOP: screen capture failed: ' + r.stderr[:200])
        f = 'shot_%02d.png' % n; shutil.move(json.loads(r.stdout)['path'], os.path.join(out, f))
        if n in (0, 12) and hud_shows(os.path.join(out, f)): raise SystemExit('STOP: the HUD is in the picture (%s)' % f)
        shots.append({'file': f, 'x': x, 'y': py + 1501.5, 'z': z, 'kind': 'grid'})
    import cv2
    flat = sum(cv2.imread(os.path.join(out, t['file']), cv2.IMREAD_REDUCED_COLOR_8).std() < 19 for t in shots)
    if flat >= 5:   # (fog or a storm washes the shots out: seen 2026-12-10; shoot the block again on a later pass)
        view_off(); print(name, 'FOGGED: %d of %d shots flat; will be shot again' % (flat, len(shots)), flush=True); return None
    json.dump({'player': [px, py, pz], 'centre': [b['cx'], b['cz']], 'fov': 20, 'shots': shots, 'heights': b['heights'], 'hx0': b['hx0'], 'hz0': b['hz0']},
              open(os.path.join(out, 'shots.json'), 'w'), indent=1)
    view_off()
    print(name, 'shot in %.0f s from %.0f, %.0f, %.0f' % (time.time() - t0, px, py, pz), flush=True)
    return subprocess.Popen([sys.executable, os.path.join(E, 'world_stitch.py'), out], cwd=E, stdout=open(os.path.join(out, 'stitch.log'), 'w'), stderr=subprocess.STDOUT)

def run(first=0, count=10**6):
    blocks = [b for b in json.load(open(os.path.join(W, 'plan.json'))) if 'land' in b]
    todo = [b for b in blocks if not os.path.exists(os.path.join(W, 'b_%d_%d' % (b['i'], b['j']), 'shots.json'))][first:first + count]
    print(len(todo), 'blocks to capture', flush=True)
    if not todo: return
    shoot('hud', 'hide'); shoot('time', 'set', HOUR)
    # (shoot.py world shoot = no weather, pacified: its Quick Deposit hooks were not installed on 2026-12-10, so not used)
    jobs = []
    try:
        for b in todo:
            j = capture_block(b)
            if j: jobs.append(j)
            jobs = [j for j in jobs if j.poll() is None]
            while len(jobs) > 2: time.sleep(2); jobs = [j for j in jobs if j.poll() is None]
    finally:
        try: view_off()
        except BaseException as e: print('view off failed:', e)
        for j in jobs: j.wait()
    print('run done', flush=True)

# --- by air: hover over the block's centre instead of landing (lava, tar, Shroud: 2026-12-11). Architect Placer's fly
# mode with fly-hold.request ("x z y": fly there at that height, straight line, so the height must clear the terrain).
AP = r'C:\Program Files (x86)\Steam\steamapps\common\Enshrouded\greeneye\architect-placer'
def hold(text): open(os.path.join(AP, 'fly-hold.request'), 'w').write(text + '\n')
def fly_to(x, z, y, what):
    """climb or sink to y where we are, then go; stops the run when it makes no headway"""
    hold('%.1f %.1f %.1f' % (x, z, y)); best = None; still = 0; t0 = time.time()
    while True:
        time.sleep(1.0); q = position()
        if not q: raise SystemExit('STOP: no position while flying (%s)' % what)
        d = math.hypot(q[0] - x, q[2] - z) + abs(q[1] - y)
        if d < 4: return q
        if best is None or d < best - 1.5: best = d; still = 0
        else: still += 1
        if still > 15: raise SystemExit('STOP: flight stuck %.0f m from %s at %.0f, %.0f, %.0f' % (d, what, q[0], q[1], q[2]))
        if time.time() - t0 > 600: raise SystemExit('STOP: flight to %s took too long' % what)

def fly_block(b, cruise):
    name = 'b_%d_%d' % (b['i'], b['j']); out = os.path.join(W, name); os.makedirs(out, exist_ok=True)
    cx, cz = min(b['cx'], WORLD - 60), min(b['cz'], WORLD - 60)
    hb = b['high'] + 60                                    # hover height: over everything in the block
    dist = min(1500.0, max(400.0, b['low'] + 1700 - hb))   # the camera about 1,700 m over the low ground, as on foot
    view_off()
    q = position()
    # this leg's height: over every block the straight line passes within 1,100 m of (and where we are now)
    def near(o):
        ax, az, bx, bz = q[0], q[2], cx, cz; L2 = (bx - ax) ** 2 + (bz - az) ** 2 or 1.0
        t = max(0.0, min(1.0, ((o['cx'] - ax) * (bx - ax) + (o['cz'] - az) * (bz - az)) / L2))
        return math.hypot(ax + t * (bx - ax) - o['cx'], az + t * (bz - az) - o['cz']) < 1100
    leg = max([o['high'] for o in cruise if 'high' in o and near(o)] + [q[1] - 80, hb - 80]) + 80
    fly_to(q[0], q[2], leg, 'leg height'); fly_to(cx, cz, leg, name); q = fly_to(cx, cz, hb, name + ' hover')
    setup_view(); live('%d' % dist); time.sleep(8)
    targets = []
    for r, dz in enumerate(ROWS):
        for dx in (COLS if r % 2 == 0 else COLS[::-1]): targets.append((b['cx'] + dx, b['cz'] + dz))
    shots = []; t0 = time.time()
    for n, (x, z) in enumerate(targets):
        q = position()
        if not q or abs(q[0] - cx) > 80 or abs(q[2] - cz) > 80: raise SystemExit('STOP: the character left the hover spot (%s)' % (q,))
        px, py, pz = q
        live('panto %.2f %.2f' % (x - px, z - pz)); time.sleep(9 if n == 0 else 3.5)
        r = subprocess.run([os.path.join(MCP, 'capture-game-window.exe'), '--scale', '1'], capture_output=True, text=True)
        if r.returncode: raise SystemExit('STOP: screen capture failed: ' + r.stderr[:200])
        f = 'shot_%02d.png' % n; shutil.move(json.loads(r.stdout)['path'], os.path.join(out, f))
        if n in (0, 12) and hud_shows(os.path.join(out, f)): raise SystemExit('STOP: the HUD is in the picture (%s)' % f)
        shots.append({'file': f, 'x': x, 'y': py + dist + 1.5, 'z': z, 'kind': 'grid'})
    import cv2
    flat = sum(cv2.imread(os.path.join(out, t['file']), cv2.IMREAD_REDUCED_COLOR_8).std() < 19 for t in shots)
    view_off()
    if flat >= 5: print(name, 'FOGGED: %d of %d shots flat' % (flat, len(shots)), flush=True); return None
    json.dump({'player': [px, py, pz], 'centre': [b['cx'], b['cz']], 'fov': 20, 'shots': shots, 'heights': b['heights'], 'hx0': b['hx0'], 'hz0': b['hz0']},
              open(os.path.join(out, 'shots.json'), 'w'), indent=1)
    print(name, 'shot from the air in %.0f s, hover %.0f m, camera %.0f m over it' % (time.time() - t0, hb, dist), flush=True)
    return subprocess.Popen([sys.executable, os.path.join(E, 'world_stitch.py'), out], cwd=E, stdout=open(os.path.join(out, 'stitch.log'), 'w'), stderr=subprocess.STDOUT)

def flyrun(count=10**6):
    """every block with ground that has no stitched picture yet, nearest first; flight must be ON already (fly-toggle)"""
    allb = json.load(open(os.path.join(W, 'plan.json')))
    todo = [b for b in allb if 'high' in b and not os.path.exists(os.path.join(W, 'b_%d_%d' % (b['i'], b['j']), 'shots.json'))]
    print(len(todo), 'blocks by air', flush=True)
    shoot('hud', 'hide'); shoot('time', 'set', HOUR); jobs = []; done = 0
    try:
        while todo and done < count:
            q = position(); todo.sort(key=lambda b: math.hypot(b['cx'] - q[0], b['cz'] - q[2])); b = todo.pop(0)
            j = fly_block(b, allb); done += 1
            if j: jobs.append(j)
    finally:
        try: view_off()
        except BaseException as e: print('view off failed:', e)
        for j in jobs: j.wait()
    print('flyrun done', flush=True)

# --- edge blocks (all Shroud): the character hovers over SAFE land nearby and only the camera goes out over the Shroud
# (the Shroud timer runs in the air too: it killed the character after ~12 min over the Shroud sea, 2026-12-11).
PAN = 1450.0   # the view's pan reach from the character, metres an axis
# A repeat take (cloud shadows and fog differ between takes; world_merge.py keeps the clear one per area):
#   set HDW_OUT=world\takes\t2 and HDW_ONLY="3,3 4,3" then edgeplan, edgerun.
OUT = os.path.abspath(os.environ['HDW_OUT']) if os.environ.get('HDW_OUT') else W; os.makedirs(OUT, exist_ok=True)
ONLY = {tuple(int(v) for v in k.split(',')) for k in os.environ.get('HDW_ONLY', '').split()}
def edge_plan():
    lvl = np.load(os.path.join(E, 'fogzone_level.npy'), mmap_mode='r'); allb = json.load(open(os.path.join(W, 'plan.json')))
    safe = np.asarray(lvl[::40, ::40]) == 0                                   # 40 m cells [z, x]
    k = np.ones((5, 5), np.uint8); import cv2
    safe = cv2.erode(safe.astype(np.uint8), k).astype(bool)                   # 80 m clear of any Shroud
    dt = cv2.distanceTransform((~safe).astype(np.uint8), cv2.DIST_L2, 5) * 40.0   # metres to safe land, per 40 m cell
    zs, xs = np.nonzero(safe); cand = np.stack([xs * 40.0 + 20, zs * 40.0 + 20], 1)
    cand = cand[(cand[:, 0] > 200) & (cand[:, 0] < WORLD - 200) & (cand[:, 1] > 200) & (cand[:, 1] < WORLD - 200)]
    out = []
    for b in allb:
        if 'high' not in b or os.path.exists(os.path.join(OUT, 'b_%d_%d' % (b['i'], b['j']), 'shots.json')) or (ONLY and (b['i'], b['j']) not in ONLY): continue
        shots = [(b['cx'] + dx, b['cz'] + dz) for dz in ROWS for dx in COLS if b['cx'] + dx - 423 < WORLD and b['cz'] + dz - 264 < WORLD]
        left = np.array(shots); stops = []
        while len(left):
            ok = (np.abs(cand[:, None, 0] - left[None, :, 0]) <= PAN) & (np.abs(cand[:, None, 1] - left[None, :, 1]) <= PAN)
            n = ok.sum(1); best = n.max()
            if best == 0: break
            tie = np.nonzero(n == best)[0]; c = tie[np.argmin(np.hypot(cand[tie, 0] - b['cx'], cand[tie, 1] - b['cz']))]
            stops.append({'at': [float(cand[c, 0]), float(cand[c, 1])], 'shots': [[float(x), float(z)] for x, z in left[ok[c]]]})
            left = left[~ok[c]]
        # what no safe spot reaches: short sorties out over the Shroud and straight back (the Shroud timer runs in the air:
        # it killed the character after 12+ min, so a sortie is planned for under 4 min, then a rest over safe land)
        g = np.arange(256) * 40.0 + 20; ok1 = (g > 200) & (g < WORLD - 200)
        while len(left):
            cx_, cz_ = np.meshgrid(g[ok1], g[ok1]); cells = np.stack([cx_.ravel(), cz_.ravel()], 1)
            d = dt[(cells[:, 1] // 40).astype(int), (cells[:, 0] // 40).astype(int)]
            ok = (np.abs(cells[:, None, 0] - left[None, :, 0]) <= PAN) & (np.abs(cells[:, None, 1] - left[None, :, 1]) <= PAN)
            cap = np.floor((230 - 20 - 2 * d / 30.0) / 4.5); sc = np.minimum(ok.sum(1), cap)
            if sc.max() <= 0: break
            tie = np.nonzero(sc == sc.max())[0]; c = tie[np.argmin(d[tie])]
            take = np.nonzero(ok[c])[0][:int(sc[c])]
            h = cand[np.argmin(np.hypot(cand[:, 0] - cells[c, 0], cand[:, 1] - cells[c, 1]))]
            stops.append({'at': [float(cells[c, 0]), float(cells[c, 1])], 'shots': [[float(x), float(z)] for x, z in left[take]], 'home': [float(h[0]), float(h[1])], 'out': float(d[c])})
            left = np.delete(left, take, 0)
        # hover height: over every block near the stop
        for st in stops:
            st['y'] = max(o['high'] for o in allb if 'high' in o and math.hypot(o['cx'] - st['at'][0], o['cz'] - st['at'][1]) < 1700) + 60
        out.append({'i': b['i'], 'j': b['j'], 'stops': stops, 'unreached': len(left)})
        print(b['i'], b['j'], 'stops', [(s2['at'], len(s2['shots']), round(s2['y']), round(s2.get('out', 0))) for s2 in stops], 'unreached shots', len(left), flush=True)
    json.dump(out, open(os.path.join(OUT, 'edge_plan.json'), 'w'), indent=1)

def edgerun():
    """flight must be ON already and the character over safe land"""
    import cv2
    allb = {(b['i'], b['j']): b for b in json.load(open(os.path.join(W, 'plan.json')))}
    plan = [e for e in json.load(open(os.path.join(OUT, 'edge_plan.json'))) if e['stops'] and not os.path.exists(os.path.join(OUT, 'b_%d_%d' % (e['i'], e['j']), 'shots.json'))]
    print(len(plan), 'edge blocks', flush=True)
    shoot('hud', 'hide'); shoot('time', 'set', HOUR); jobs = []
    try:
        while plan:
            q = position(); plan.sort(key=lambda e: math.hypot(e['stops'][0]['at'][0] - q[0], e['stops'][0]['at'][1] - q[2])); e = plan.pop(0)
            b = allb[(e['i'], e['j'])]; name = 'b_%d_%d' % (e['i'], e['j']); out = os.path.join(OUT, name); os.makedirs(out, exist_ok=True)
            shots = []; t0 = time.time()
            for st in e['stops']:
                view_off(); q = position(); tx, tz = st['at']
                def near(o):
                    ax, az = q[0], q[2]; L2 = (tx - ax) ** 2 + (tz - az) ** 2 or 1.0
                    t = max(0.0, min(1.0, ((o['cx'] - ax) * (tx - ax) + (o['cz'] - az) * (tz - az)) / L2))
                    return math.hypot(ax + t * (tx - ax) - o['cx'], az + t * (tz - az) - o['cz']) < 1100
                leg = max([o['high'] for o in allb.values() if 'high' in o and near(o)] + [q[1] - 80, st['y'] - 80]) + 80
                TOP = 2150.0   # above ~2,500 m the game puts the character back in the starting vault (2026-12-11, at 2,575 m)
                leg = min(leg, TOP); st['y'] = min(st['y'], TOP)
                try:
                    fly_to(q[0], q[2], leg, 'leg height'); fly_to(tx, tz, leg, name + ' stop'); hy = leg if st.get('home') else st['y']; fly_to(tx, tz, hy, name + ' hover')   # (a sortie stays at its travel height: no time to sink)
                    dist = min(1500.0, max(400.0, b['low'] + 1700 - hy))
                    setup_view(); live('%d' % dist); time.sleep(8)
                    order = sorted(st['shots'], key=lambda t: (t[1], t[0]))
                    for n, (x, z) in enumerate(order):
                        q = position()
                        if not q or abs(q[0] - tx) > 80 or abs(q[2] - tz) > 80: raise SystemExit('STOP: the character left the hover spot (%s)' % (q,))
                        live('panto %.2f %.2f' % (x - q[0], z - q[2])); time.sleep(10 if n == 0 else 4.5)   # (far from the character: more to load)
                        r = subprocess.run([os.path.join(MCP, 'capture-game-window.exe'), '--scale', '1'], capture_output=True, text=True)
                        if r.returncode: raise SystemExit('STOP: screen capture failed: ' + r.stderr[:200])
                        f = 'shot_%02d.png' % len(shots); shutil.move(json.loads(r.stdout)['path'], os.path.join(out, f))
                        if n == 0 and hud_shows(os.path.join(out, f)): raise SystemExit('STOP: the HUD is in the picture (%s)' % f)
                        shots.append({'file': f, 'x': x, 'y': q[1] + dist + 1.5, 'z': z, 'kind': 'grid'})
                finally:
                    view_off()
                    if st.get('home'):       # back out of the Shroud, then let the timer refill
                        q2 = position()
                        if q2: fly_to(q2[0], q2[2], leg, 'leg height'); fly_to(st['home'][0], st['home'][1], leg, 'home'); time.sleep(150)
            flat = sum(cv2.imread(os.path.join(out, t['file']), cv2.IMREAD_REDUCED_COLOR_8).std() < 12 for t in shots)
            if flat > len(shots) * 0.6: print(name, 'FOGGED? %d of %d shots flat; kept out' % (flat, len(shots)), flush=True); continue
            json.dump({'player': list(q), 'centre': [b['cx'], b['cz']], 'fov': 20, 'shots': shots, 'heights': os.path.join(W, b['heights']), 'hx0': b['hx0'], 'hz0': b['hz0']},
                      open(os.path.join(out, 'shots.json'), 'w'), indent=1)
            print(name, '%d shots from %d stops in %.0f s' % (len(shots), len(e['stops']), time.time() - t0), flush=True)
            jobs.append(subprocess.Popen([sys.executable, os.path.join(E, 'world_stitch.py'), out], cwd=E, stdout=open(os.path.join(out, 'stitch.log'), 'w'), stderr=subprocess.STDOUT))
    finally:
        try: view_off()
        except BaseException as ex: print('view off failed:', ex)
        for j in jobs: j.wait()
    print('edgerun done', flush=True)

# --- by teleport (2026-12-12): flight on, then Hollow Halls Progression's dev goto (greeneye\hollow-halls-progression\goto.txt,
# "x y z") puts the character straight at the hover point over the block's centre, no cast, no landing (with no ground
# within 3 m of y it keeps y as given). Weather locked first: shoot.py world shoot (weather Disabled, enemies pacified,
# Shroud timer x10), clock held at noon.
#   set HDW_OUT=world5\shots  then  python world_capture.py tprun [count]   (resumable; restore when done)
GAME = r'C:\Program Files (x86)\Steam\steamapps\common\Enshrouded'
GOTO = os.path.join(GAME, 'greeneye', 'hollow-halls-progression', 'goto.txt')
TOP = 2150.0   # above ~2,500 m the game puts the character back in the starting vault (2026-12-11)
PERSHOT = os.environ.get('HDW_PERSHOT') == '1'
def goto(x, y, z, what):
    open(GOTO, 'w').write('%.1f %.1f %.1f\n' % (x, y, z))
    t0 = time.time()
    while time.time() - t0 < 40:
        time.sleep(1.0); q = position()
        if q and abs(q[0] - x) < 3 and abs(q[2] - z) < 3 and abs(q[1] - y) < 3:
            time.sleep(1.0); q2 = position()   # (still there: flight holds it, no fall)
            if q2 and abs(q2[1] - y) < 3: return q2
    raise SystemExit('STOP: the goto to %s (%.0f, %.0f, %.0f) did not arrive or did not hold (at %s)' % (what, x, y, z, position()))

def shroud_at(x, z):
    lvl = np.load(os.path.join(E, 'fogzone_level.npy'), mmap_mode='r')
    return int(lvl[min(int(z), WORLD - 1), min(int(x), WORLD - 1)]) > 0

def tp_block(b):
    name = 'b_%d_%d' % (b['i'], b['j']); out = os.path.join(OUT, name); os.makedirs(out, exist_ok=True)
    cx, cz = min(max(b['cx'], 60), WORLD - 60), min(max(b['cz'], 60), WORLD - 60)
    hb = min(b['high'] + 60, TOP)
    dist = min(1500.0, max(400.0, b['low'] + 1700 - hb))
    if os.environ.get('HDW_DIST'): dist = float(os.environ['HDW_DIST'])   # a higher take for peaks near the camera (2026-12-12)
    view_off(); time.sleep(1.0)
    q = goto(cx, hb, cz, name)
    setup_view(); live('%d' % dist); time.sleep(8)
    targets = []
    for r, dz in enumerate(ROWS):
        for dx in (COLS if r % 2 == 0 else COLS[::-1]):
            if b['cx'] + dx - 423 < WORLD and b['cz'] + dz - 264 < WORLD: targets.append((b['cx'] + dx, b['cz'] + dz))
    shots = []; t0 = time.time()
    for n, (x, z) in enumerate(targets):
        if PERSHOT:   # the character under every shot: each shot sees it from the same place (2026-12-12: a haze went with the camera's distance from it)
            gx, gz = min(max(x, 60), WORLD - 60), min(max(z, 60), WORLD - 60)
            q = goto(gx, hb, gz, '%s shot %d' % (name, n))
            live('panto %.2f %.2f' % (x - q[0], z - q[2])); time.sleep(9 if n == 0 else 5.0)
            q = position()
            if not q or abs(q[0] - gx) > 5 or abs(q[2] - gz) > 5 or abs(q[1] - hb) > 5: raise SystemExit('STOP: the character left the shot point (%s)' % (q,))
        else:
            q = position()
            if not q or abs(q[0] - cx) > 5 or abs(q[2] - cz) > 5 or abs(q[1] - hb) > 5: raise SystemExit('STOP: the character left the hover point (%s)' % (q,))
            live('panto %.2f %.2f' % (x - q[0], z - q[2])); time.sleep(9 if n == 0 else 4.0)
        r = subprocess.run([os.path.join(MCP, 'capture-game-window.exe'), '--scale', '1'], capture_output=True, text=True)
        if r.returncode: raise SystemExit('STOP: screen capture failed: ' + r.stderr[:200])
        f = 'shot_%02d.png' % n; shutil.move(json.loads(r.stdout)['path'], os.path.join(out, f))
        if n in (0, 12) and hud_shows(os.path.join(out, f)): raise SystemExit('STOP: the HUD is in the picture (%s)' % f)
        shots.append({'file': f, 'x': x, 'y': q[1] + dist + 1.5, 'z': z, 'kind': 'grid'})
    view_off()
    json.dump({'player': list(q), 'centre': [b['cx'], b['cz']], 'fov': 20, 'shots': shots, 'heights': os.path.join(W, b['heights']), 'hx0': b['hx0'], 'hz0': b['hz0']},
              open(os.path.join(out, 'shots.json'), 'w'), indent=1)
    print(name, '%d shots in %.0f s, hover %.0f m, camera %.0f m over it' % (len(shots), time.time() - t0, hb, dist), flush=True)
    return time.time() - t0

def tprun(count=10**6):
    """flight must be ON already; weather locked (shoot.py world shoot)"""
    allb = json.load(open(os.path.join(W, 'plan.json')))
    todo = [b for b in allb if (not ONLY or (b['i'], b['j']) in ONLY) and not os.path.exists(os.path.join(OUT, 'b_%d_%d' % (b['i'], b['j']), 'shots.json'))]
    print(len(todo), 'blocks by teleport into', OUT, flush=True)
    shoot('hud', 'hide'); shoot('time', 'set', HOUR); done = 0; inShroud = 0.0
    try:
        while todo and done < count:
            q = position(); todo.sort(key=lambda b: math.hypot(b['cx'] - q[0], b['cz'] - q[2])); b = todo.pop(0)
            took = tp_block(b); done += 1
            if shroud_at(b['cx'], b['cz']): inShroud += took + 15
            else: inShroud = max(0.0, inShroud - took * 2)
            if inShroud > 20 * 60:   # (the timer runs in the air too; x10 makes it long, but rest anyway)
                print('resting out of the Shroud', flush=True)
                lvl = np.load(os.path.join(E, 'fogzone_level.npy'), mmap_mode='r'); s = np.asarray(lvl[::40, ::40]) == 0
                zs, xs = np.nonzero(s); d = np.hypot(xs * 40 + 20 - b['cx'], zs * 40 + 20 - b['cz']); k = int(np.argmin(d))
                goto(xs[k] * 40 + 20.0, TOP, zs[k] * 40 + 20.0, 'rest'); time.sleep(180); inShroud = 0.0
    finally:
        try: view_off()
        except BaseException as e: print('view off failed:', e)
    print('tprun done', flush=True)

def restore():
    view_off()
    for v in ('shroud 1', 'clean 0'): live(v)
    shoot('time', 'resume'); shoot('hud', 'show'); shoot('world', 'restore')   # (weather, pacify, Shroud timer back)
    print('restored')

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['plan']: plan()
    elif a[:1] == ['run']: run(*(int(v) for v in a[1:3]))
    elif a[:1] == ['flyrun']: flyrun(*(int(v) for v in a[1:2]))
    elif a[:1] == ['edgeplan']: edge_plan()
    elif a[:1] == ['edgerun']: edgerun()
    elif a[:1] == ['tprun']: tprun(*(int(v) for v in a[1:2]))
    elif a[:1] == ['restore']: restore()
    else: print(__doc__ or 'usage: plan | run [first [count]] | restore')
