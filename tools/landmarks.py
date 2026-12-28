# Tall landmarks (the seven spires, ~200 m): in the grid shots a tower leans away from the shot's middle, and where two
# shots join its top stands twice (2026-12-11). Each gets its own shot from straight
# above, laid over the finished block pictures round it (full within NEAR m of its middle, faded out by FAR m, its
# brightness matched to the block on the ring between).
#   python landmarks.py shoot [name ...]   the shots that the character's place reaches (pan +-1450 m); world\landmarks\
#   python landmarks.py apply [name ...]   lays every shot taken into the block pictures (originals kept in world\pre_landmark)
import sys, os, json, math, time, shutil, subprocess, pickle
import numpy as np
import world_capture as w
# HDW_L = the shots' folder (default world\landmarks; world_night\landmarks for the night map, with HDW_HOUR=0)
L = os.path.abspath(os.environ['HDW_L']) if os.environ.get('HDW_L') else os.path.join(w.W, 'landmarks'); os.makedirs(L, exist_ok=True)
BOX = pickle.load(open(os.path.join(w.RES, 'spire_boxes.pkl'), 'rb'))   # name: x0, z0, x1, z1, y base, y top
# The eighth spire, missing from spire_boxes.pkl (2026-12-19); its top from the heights
BOX.setdefault('s_eighth', (3299.0, 5442.0, 3539.0, 5682.0, 660.0, 852.0))
NEAR, FAR, PPM = 70.0, 115.0, float(os.environ.get('HDW_PPM', '2'))   # (the tower alone: far from the character the ground is drawn coarser)
# apply: HDW_W = the block pictures' folder (default world\; the plan, heights and landmark shots stay in world\)
PW = os.path.abspath(os.environ['HDW_W']) if os.environ.get('HDW_W') else w.W
WIN = 230.0
def mid(n): b = BOX[n]; return (b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0
def shoot(names):
    q = w.position(); todo = [n for n in names if max(abs(mid(n)[0] - q[0]), abs(mid(n)[1] - q[2])) <= w.PAN]
    print('from %.0f, %.0f, %.0f: %s' % (q[0], q[1], q[2], todo), flush=True)
    if not todo: return
    w.shoot('hud', 'hide'); w.shoot('time', 'set', '12')
    try:
        w.setup_view()
        for n in todo:
            x, z = mid(n); q = w.position(); dist = min(2000.0, max(400.0, BOX[n][5] + 1300.0 - q[1]))
            w.live('%d' % dist); w.live('panto %.2f %.2f' % (x - q[0], z - q[2])); time.sleep(14)
            r = subprocess.run([os.path.join(w.MCP, 'capture-game-window.exe'), '--scale', '1'], capture_output=True, text=True)
            if r.returncode: raise SystemExit('STOP: screen capture failed: ' + r.stderr[:200])
            f = os.path.join(L, n + '.png'); shutil.move(json.loads(r.stdout)['path'], f)
            if w.hud_shows(f): raise SystemExit('STOP: the HUD is in the picture')
            json.dump({'x': x, 'y': q[1] + dist + 1.5, 'z': z, 'fov': 20}, open(os.path.join(L, n + '.json'), 'w'))
            print(n, 'camera %.0f m over its top' % (q[1] + dist - BOX[n][5]), flush=True)
    finally:
        w.view_off(); w.shoot('time', 'resume'); w.shoot('hud', 'show')
def apply(names):
    import cv2, stitch
    plan = json.load(open(os.path.join(w.W, 'plan.json'))); keep = os.path.join(PW, 'pre_landmark'); os.makedirs(keep, exist_ok=True)
    for n in names:
        if not os.path.exists(os.path.join(L, n + '.json')): continue
        c = json.load(open(os.path.join(L, n + '.json'))); img = cv2.imread(os.path.join(L, n + '.png')); f = 800 / math.tan(math.radians(c['fov'] / 2))
        f *= img.shape[0] / 1600.0
        for b in plan:
            name = 'b_%d_%d' % (b['i'], b['j']); jp = os.path.join(PW, name + '.jpg')
            x0, z0 = b['cx'] - 720, b['cz'] - 720
            if not os.path.exists(jp) or not (x0 - FAR < c['x'] < x0 + 1440 + FAR and z0 - FAR < c['z'] < z0 + 1440 + FAR): continue
            if not os.path.exists(os.path.join(keep, name + '.jpg')): shutil.copy(jp, os.path.join(keep, name + '.jpg'))
            base = cv2.imread(jp)
            # the window round the landmark, inside the block
            ax0, ax1 = max(x0, c['x'] - WIN), min(x0 + 1440, c['x'] + WIN); az0, az1 = max(z0, c['z'] - WIN), min(z0 + 1440, c['z'] + WIN)
            if ax1 - ax0 < 4 or az1 - az0 < 4: continue
            stitch.H = np.load(os.path.join(w.W, b['heights'])); stitch.HX0, stitch.HZ0 = b['hx0'], b['hz0']
            pos = stitch.H[stitch.H > 0]
            if pos.size: stitch.H = np.where(stitch.H > 0, stitch.H, np.percentile(pos[::97], 2)).astype(np.float32)
            hm, xs, zs = stitch.heights(ax0, az0, ax1, az1, PPM)
            o, ok, _, _ = stitch.rectify(img, (c['x'], c['y'], c['z']), f, hm, xs, zs)
            px = int(round((ax0 - x0) * PPM)); py = int(round((z0 + 1440 - az1) * PPM))
            # the shot's place trued to the block's picture (the ground off the tower, a few metres at most)
            ga = cv2.cvtColor(o, cv2.COLOR_BGR2GRAY).astype(np.float32); gb = cv2.cvtColor(base[py:py + o.shape[0], px:px + o.shape[1]], cv2.COLOR_BGR2GRAY).astype(np.float32)
            if ga.shape == gb.shape:
                dd = np.hypot(xs[None, :] - c['x'], zs[:, None] - c['z']); mk = ((dd > FAR) & ok).astype(np.float32)
                hp = lambda g: (g - cv2.GaussianBlur(g, (0, 0), 6 * PPM)) * mk
                (sx, sy), resp = cv2.phaseCorrelate(hp(ga), hp(gb), cv2.createHanningWindow(ga.shape[::-1], cv2.CV_32F))
                print('  shift %.1f, %.1f px (response %.2f)' % (sx, sy, resp))
                if resp > 0.05 and abs(sx) < 20 * PPM and abs(sy) < 20 * PPM:
                    o, ok, _, _ = stitch.rectify(img, (c['x'] + sx / PPM, c['y'], c['z'] - sy / PPM), f, hm, xs, zs)
            px = int(round((ax0 - x0) * PPM)); py = int(round((z0 + 1440 - az1) * PPM)); hh, ww = o.shape[:2]
            part = base[py:py + hh, px:px + ww].astype(np.float32); o = o[:part.shape[0], :part.shape[1]].astype(np.float32); ok = ok[:part.shape[0], :part.shape[1]]
            d = np.hypot(xs[None, :part.shape[1]] - c['x'], zs[:part.shape[0], None] - c['z'])
            ring = ok & (d > NEAR) & (d < FAR) & (part.max(2) > 8)
            if ring.sum() > 500:     # the shot's level and contrast brought to the block's, per colour
                for ch in range(3):
                    a, bb = o[..., ch][ring], part[..., ch][ring]; g = np.clip(bb.std() / max(a.std(), 1e-3), 0.6, 1.6)
                    o[..., ch] = (o[..., ch] - a.mean()) * g + bb.mean()
            t = np.clip((FAR - d) / (FAR - NEAR), 0, 1); wgt = (t * t * (3 - 2 * t) * ok).astype(np.float32)[..., None]
            base[py:py + hh, px:px + ww] = np.clip(part * (1 - wgt) + o * wgt, 0, 255).astype(np.uint8)
            cv2.imwrite(jp, base, [cv2.IMWRITE_JPEG_QUALITY, 92]); print(n, '->', name, 'ring px', int(ring.sum()), flush=True)
def tour(names):
    """flight must be ON. Hovers over safe land (no Shroud within 80 m) within pan reach of as many spires as it can, shoots
    them, goes on; then home to 2240, 880 (low, ready to land)."""
    import cv2
    lvl = np.load(os.path.join(w.E, 'fogzone_level.npy'), mmap_mode='r'); allb = json.load(open(os.path.join(w.W, 'plan.json')))
    safe = cv2.erode((np.asarray(lvl[::40, ::40]) == 0).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    zs, xs = np.nonzero(safe); cand = np.stack([xs * 40.0 + 20, zs * 40.0 + 20], 1)
    left = [n for n in names if not os.path.exists(os.path.join(L, n + '.json'))]; TOP = 2150.0; R = w.PAN - 100
    def leg_to(q, tx, tz):
        def near(o):
            ax, az = q[0], q[2]; L2 = (tx - ax) ** 2 + (tz - az) ** 2 or 1.0
            t = max(0.0, min(1.0, ((o['cx'] - ax) * (tx - ax) + (o['cz'] - az) * (tz - az)) / L2))
            return math.hypot(ax + t * (tx - ax) - o['cx'], az + t * (tz - az) - o['cz']) < 1100
        return min(TOP, max([o['high'] for o in allb if 'high' in o and near(o)] + [q[1] - 80]) + 80)
    w.shoot('hud', 'hide'); w.shoot('time', 'set', '12')
    try:
        while left:
            q = w.position(); m = np.array([mid(n) for n in left])
            ok = (np.abs(cand[:, None, 0] - m[None, :, 0]) <= R) & (np.abs(cand[:, None, 1] - m[None, :, 1]) <= R)
            cnt = ok.sum(1)
            if cnt.max() == 0: print('no safe spot reaches', left, flush=True); break
            tie = np.nonzero(cnt == cnt.max())[0]
            # among the spots that reach the most: least pan, then near
            cost = np.where(ok[tie], np.maximum(np.abs(cand[tie, None, 0] - m[None, :, 0]), np.abs(cand[tie, None, 1] - m[None, :, 1])), 0).max(1) + 0.1 * np.hypot(cand[tie, 0] - q[0], cand[tie, 1] - q[2])
            c = tie[np.argmin(cost)]; tx, tz = float(cand[c, 0]), float(cand[c, 1]); here = [n for n, o in zip(left, ok[c]) if o]
            leg = leg_to(q, tx, tz); print('stop %.0f, %.0f at %.0f for %s' % (tx, tz, leg, here), flush=True)
            w.view_off(); w.fly_to(q[0], q[2], leg, 'leg height'); w.fly_to(tx, tz, leg, 'stop')
            w.setup_view()
            for n in here:
                x, z = mid(n); q = w.position()
                if abs(q[0] - tx) > 80 or abs(q[2] - tz) > 80: raise SystemExit('STOP: left the hover spot %s' % (q,))
                dist = min(2000.0, max(400.0, BOX[n][5] + 1300.0 - q[1]))
                w.live('%d' % dist); w.live('panto %.2f %.2f' % (x - q[0], z - q[2])); time.sleep(14)
                r = subprocess.run([os.path.join(w.MCP, 'capture-game-window.exe'), '--scale', '1'], capture_output=True, text=True)
                if r.returncode: raise SystemExit('STOP: screen capture failed: ' + r.stderr[:200])
                f = os.path.join(L, n + '.png'); shutil.move(json.loads(r.stdout)['path'], f)
                if w.hud_shows(f): os.remove(f); raise SystemExit('STOP: the HUD is in the picture')
                json.dump({'x': x, 'y': q[1] + dist + 1.5, 'z': z, 'fov': 20}, open(os.path.join(L, n + '.json'), 'w'))
                print(n, 'camera %.0f m over its top' % (q[1] + dist - BOX[n][5]), flush=True); left.remove(n)
            w.view_off()
    finally:
        try: w.view_off()
        except BaseException as ex: print('view off failed:', ex)
        q = w.position()
        if q:
            leg = leg_to(q, 2240, 880); w.fly_to(q[0], q[2], leg, 'leg height'); w.fly_to(2240, 880, leg, 'home'); print('home', w.fly_to(2240, 880, 915, 'low'), flush=True)
        w.hold('off'); w.shoot('time', 'resume'); w.shoot('hud', 'show')
def tpshoot(names):
    """flight must be ON, weather locked. By teleport: the character straight over each spire (60 m over its top), one
    shot down at the held hour HDW_HOUR (2026-12-19, the night map's spires)."""
    left = [n for n in names if not os.path.exists(os.path.join(L, n + '.json'))]
    print('by teleport into', L, 'at hour', w.HOUR, left, flush=True)
    w.shoot('hud', 'hide'); w.shoot('time', 'set', w.HOUR)
    try:
        for n in left:
            x, z = mid(n); hb = min(BOX[n][5] + 60.0, w.TOP)
            w.view_off(); time.sleep(1.0)
            q = w.goto(x, hb, z, n)
            dist = min(2000.0, max(400.0, BOX[n][5] + 1300.0 - q[1]))
            w.setup_view(); w.live('%d' % dist); w.live('panto %.2f %.2f' % (x - q[0], z - q[2])); time.sleep(14)
            q2 = w.position()
            if not q2 or abs(q2[0] - x) > 5 or abs(q2[2] - z) > 5 or abs(q2[1] - hb) > 5: raise SystemExit('STOP: left the hover point %s' % (q2,))
            r = subprocess.run([os.path.join(w.MCP, 'capture-game-window.exe'), '--scale', '1'], capture_output=True, text=True)
            if r.returncode: raise SystemExit('STOP: screen capture failed: ' + r.stderr[:200])
            f = os.path.join(L, n + '.png'); shutil.move(json.loads(r.stdout)['path'], f)
            if w.hud_shows(f): os.remove(f); raise SystemExit('STOP: the HUD is in the picture')
            json.dump({'x': x, 'y': q[1] + dist + 1.5, 'z': z, 'fov': 20}, open(os.path.join(L, n + '.json'), 'w'))
            print(n, 'camera %.0f m over its top' % (q[1] + dist - BOX[n][5]), flush=True)
    finally:
        try: w.view_off()
        except BaseException as ex: print('view off failed:', ex)
    print('tpshoot done', flush=True)
if __name__ == '__main__':
    names = sys.argv[2:] or list(BOX)
    {'shoot': shoot, 'apply': apply, 'tour': tour, 'tpshoot': tpshoot}[sys.argv[1]](names)
