# The 8 px/m day capture of the whole world (2026-12-28), one straight-down shot every 256 x 160 m, into world8/shots.
#   python capture8.py run [first [count]] [--only i,j ...]    resumable: shots that exist are skipped
#   python capture8.py restore                                 view, clock, HUD and world settings back
# Needs: a world this game hosts, map mod dev build (live view), Quick Deposit dev bridge, Hollow Halls dev goto, flight ON
# (enshrouded_fly), weather locked (shoot.py world shoot), game graphics at render scale 1 + Dlaa + high detail (at DLSS
# Balanced the 3D picture is 1056 x 660 and no camera makes it sharp: that is how the 4 px/m map was shot).
# View angle 7.63 degrees from 1,500 m over the high ground of each shot = 8 px a metre, 320 x 200 m on a 2560 x 1600 window.
# The character stands still for a block of 2 x 2 shots (4 x 4 over flat sea) and only the camera moves. Measured 2026-12-28:
# the game's height fog, a blue haze over low ground, blends to each place's own values for ~7 s after every move of the
# character: switched off for the capture (fogheight.py: its distance fade pair, block + 0xb0); the ground keeps its finest shape within ~430 m of the character (height
# counted); inside the Shroud the light is grey and sunless, so the character stays above its top (ceiling8.py).
import sys, os, json, math, time, shutil, subprocess, numpy as np
import world_capture as w
D = os.path.join(w.E, 'world8'); S = os.path.join(D, 'shots'); os.makedirs(S, exist_ok=True)
FOV, UP, SX, SZ, NX, NZ = 7.63, 1500.0, 256.0, 160.0, 40, 64
SETTLE, CLEAR = float(os.environ.get('HD8_SETTLE', '1.0')), float(os.environ.get('HD8_CLEAR', '2.2'))
H = np.load(os.path.join(D, 'heights.npy'), mmap_mode='r')
EXE = os.path.join(w.MCP, 'capture-game-window.exe')
def cell(i, j): return SX * i + SX / 2, SZ * j + SZ / 2
def around(x, z, hx, hz):
    a = np.asarray(H[max(0, int((z - hz) * 2)):int((z + hz) * 2):4, max(0, int((x - hx) * 2)):int((x + hx) * 2):4]); return a[a > 0]
def order(): return [(i, j) for i in range(NX) for j in (range(NZ) if i % 2 == 0 else range(NZ - 1, -1, -1))]
def hover(x, z):
    a = around(x, z, 60, 60); return (float(a.max()) if a.size else 300.0) + 60
def place(x, y, z):
    x, z = min(max(x, 20), w.WORLD - 20), min(max(z, 20), w.WORLD - 20)
    open(w.GOTO, 'w').write('%.1f %.1f %.1f\n' % (x, y, z)); t = time.time()
    while time.time() - t < 25:
        time.sleep(0.05); q = w.position()
        if q and abs(q[0] - x) < 3 and abs(q[2] - z) < 3 and abs(q[1] - y) < 3: return q
        if time.time() - t > 6 and int(time.time() - t) % 6 == 0: open(w.GOTO, 'w').write('%.1f %.1f %.1f\n' % (x, y, z)); time.sleep(1)
    raise SystemExit('STOP: the character did not get to %.0f, %.0f, %.0f (at %s)' % (x, y, z, w.position()))
def fog(v): subprocess.run([sys.executable, os.path.join(w.E, 'fogheight.py'), os.environ['HD8_PID'], os.environ.get('HD8_FOG', '300036083b0'), v], cwd=w.E, check=True, capture_output=True)
def view():
    fog('off')
    for v in ('clean 1', 'lights 0', 'zmax 2000', 'shroud 0', 'on', 'mode 0', 'north 1', 'tilt 90', 'fov %.2f' % FOV): w.live(v); time.sleep(0.05)
CEIL = np.load(os.path.join(D, 'ceiling.npy')); LEVEL = np.load(os.path.join(w.E, 'fogzone_level.npy'), mmap_mode='r')
def camera(i, j):
    x, z = cell(i, j); a = around(x, z, 165, 105); return (float(np.percentile(a, 85)) if a.size else 700.0) + UP
def stations():
    """[(cells, x, y, z of the character)], snake order: 4 x 4 blocks, each one stop over flat sea, else four stops of 2 x 2"""
    out = []
    for I in range(0, NX, 4):
        for J in (range(0, NZ, 4) if I % 8 == 0 else range(NZ - 4, -1, -4)):
            a = around(SX * (I + 2), SZ * (J + 2), SX * 2, SZ * 2)
            if a.size and np.percentile(a, 99.5) - np.percentile(a, .5) < 8: blocks = [(I, J, 4)]
            else:
                up = I % 8 == 0; blocks = [(I, J, 2), (I + 2, J, 2), (I + 2, J + 2, 2), (I, J + 2, 2)] if (J // 4) % 2 == 0 else [(I + 2, J, 2), (I, J, 2), (I, J + 2, 2), (I + 2, J + 2, 2)]
                if not up: blocks = blocks[::-1]
            for i, j, n in blocks:
                cells = [(i + p, j + q) for p in range(n) for q in (range(n) if p % 2 == 0 else range(n - 1, -1, -1))]; out.append((cells,) + stand(cells))
    return out
def stand(cells, more=0.0):
    x, z = np.mean([cell(*k) for k in cells], 0); a = around(x, z, 300, 200); y = float(around(x, z, 40, 40).max() if around(x, z, 40, 40).size else 600) + 150
    lv = np.asarray(LEVEL[int(z - 160):int(z + 160):8, int(x - 256):int(x + 256):8]); g = np.asarray(H[int(z - 160) * 2:int(z + 160) * 2:16, int(x - 256) * 2:int(x + 256) * 2:16])
    k = (lv > 0) & (g > 0) if lv.shape == g.shape else np.zeros(1, bool)
    if k.mean() > .02:                             # Shroud in the block: out of its top (300-340 m over the gorge floors, more by the northern cliffs)
        low = float(np.percentile(g[k], 30)); top = float(CEIL[min(319, int(z // 32)), min(319, int(x // 32))]); y = max(y, min(max(top + 60, low + 400), low + 700))
    cams = [camera(*k) for k in cells]; return float(x), float(max(min(y + more, 2300.0, min(cams) - 120), max(cams) - 1990)), float(z)
def shoot_from(q, cells, wait=0.0, more=None):
    for n, (i, j) in enumerate(cells):
        x, z = cell(i, j); dist = round(camera(i, j) - q[1] - 1.5); w.live('%d' % dist); w.live('panto %.2f %.2f' % (x - q[0], z - q[2])); time.sleep(max(SETTLE, wait if n == 0 else 0))
        r = subprocess.run([EXE, '--scale', '1'], capture_output=True, text=True)
        if r.returncode: raise SystemExit('STOP: screen capture failed: ' + r.stderr[:200])
        f = os.path.join(S, 's_%02d_%02d.png' % (i, j)); shutil.move(json.loads(r.stdout)['path'], f)
        json.dump({'x': x, 'y': q[1] + dist + 1.5, 'z': z, 'fov': FOV, 'player': q}, open(f[:-4] + '.json', 'w'))
    return f
def run(todo, more=0.0):
    todo = set(todo); st = [([k for k in s[0] if k in todo],) + s[1:] for s in stations()]; st = [s for s in st if s[0]]; done = 0; t0 = time.time(); last = None; total = sum(len(s[0]) for s in st); print(len(st), 'stops', flush=True)
    w.shoot('hud', 'hide'); os.environ.get('HD8_CLOCK') == 'held' or w.shoot('time', 'set', '12'); view()
    for n, (cells, x, y, z) in enumerate(st):
        if more: x, y, z = stand(cells, more)
        q = place(x, y, z); far = last is None or math.dist(last, q) > 900; last = q
        if n % 8 == 0: view()                       # (set again now and then, in case something switched it off)
        f = shoot_from(q, cells, CLEAR + (4 if far else 0)); done += len(cells)
        if n % 16 == 0 and w.hud_shows(f): os.remove(f); os.remove(f[:-4] + '.json'); raise SystemExit('STOP: the HUD is in the picture')
        if n % 8 == 7 or done == total: print('%s %d/%d  %.2f s a shot, %.0f min left' % (cells[-1], done, total, (time.time() - t0) / done, (total - done) * (time.time() - t0) / done / 60), flush=True)
def restore():
    w.view_off(); fog('on')
    for v in ('shroud 1', 'clean 0'): w.live(v)
    w.shoot('time', 'resume'); w.shoot('hud', 'show'); w.shoot('world', 'restore'); print('restored')
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'restore': restore()
    else:
        if '--only' in a: todo = [tuple(int(v) for v in s.split(',')) for s in a[a.index('--only') + 1:]]; a = a[:a.index('--only')]
        else: todo = order()
        more = float(os.environ.get('HD8_MORE', '0'))
        todo = [c for c in todo if not os.path.exists(os.path.join(S, 's_%02d_%02d.json' % c))]
        k = [int(v) for v in a[1:]]; todo = todo[k[0] if k else 0:][:k[1] if len(k) > 1 else 10**6]
        print(len(todo), 'shots', flush=True); run(todo, more); print('done', flush=True)
