# Visits the stops that look pale (light8.py haze) and shoots those again where the area's dust is on, with the dust held at 0 (nodust.py).
#   HD8_PID=.. HD8_AMB=<address, ambient8.py> python dust8.py [veil limit]     the old shots go to world8/dusty/
import sys, os, json, time, struct, subprocess, shutil, ctypes, capture8 as c, fogread as f
PID, A = int(os.environ['HD8_PID']), int(os.environ['HD8_AMB'], 16); LIM = float(sys.argv[1]) if len(sys.argv) > 1 else 6; OLD = os.path.join(c.D, 'dusty'); os.makedirs(OLD, exist_ok=True); P = os.path.join(c.D, 'dust.json')
def dust(): return struct.unpack('<2f', f.rd(PID, A + 0x28, 8))
def zero(): h = ctypes.c_void_p(f.k.OpenProcess(0x0438, False, PID)); g = ctypes.c_size_t(); f.k.WriteProcessMemory(h, ctypes.c_void_p(A + 0x28), b'\0' * 8, 8, ctypes.byref(g)); f.k.CloseHandle(h)
done = {tuple(k): v for k, v in json.load(open(P))} if os.path.exists(P) else {}; pale = {tuple(p) for p, v, _ in json.load(open(os.path.join(c.D, 'haze.json'))) if v > LIM}
st = [s for s in c.stations() if s[0][0] not in done and any(abs(p[0] - s[1]) < 3 and abs(p[2] - s[3]) < 3 for p in pale)]; print(len(st), 'pale stops to look at', flush=True); c.w.shoot('hud', 'hide'); c.view(); t0 = time.time(); n = 0
for k, (cells, x, y, z) in enumerate(st):
    q = c.place(x, y, z); zero(); time.sleep(.4); d = dust(); done[cells[0]] = [round(v, 4) for v in d]
    if max(d) > .004:
        p = subprocess.Popen([sys.executable, 'nodust.py', str(PID), '%x' % A, '600'], cwd=c.w.E)
        try:
            if k % 8 == 0: c.view()
            for i, j in cells:
                for e in ('.png', '.json'): u = os.path.join(c.S, 's_%02d_%02d' % (i, j) + e); os.path.exists(u) and shutil.move(u, os.path.join(OLD, os.path.basename(u)))
            c.shoot_from(q, cells, c.CLEAR); n += len(cells)
        finally: p.kill()
    json.dump([[a, b] for a, b in done.items()], open(P, 'w'))
    if k % 20 == 0: print(k, len(st), cells[0], 'dusty shots so far', n, '%.0f s' % (time.time() - t0), flush=True)
print('done', n, 'shots again; dusty stops', sum(max(v) > .004 for v in done.values()), 'of', len(done), 'most', max(done.values()))
