# Re-shoots one block from a higher camera (2026-12-11: block 4,6, the volcano: peaks to 2,505 m stood over the camera).
# python reshoot_high.py i j hoverx hoverz ; flight must be ON.
import sys, os, json, math, time, shutil, subprocess
import world_capture as w
i, j, hx, hz = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
b = [x for x in json.load(open(os.path.join(w.W, 'plan.json'))) if x['i'] == i and x['j'] == j][0]
name = 'b_%d_%d' % (i, j); out = os.path.join(w.W, name); os.makedirs(out, exist_ok=True); Y, dist = 2150.0, 1000.0
w.shoot('hud', 'hide'); w.shoot('time', 'set', '12'); w.view_off()
try:
    q = w.position(); w.fly_to(q[0], q[2], Y, 'height'); w.fly_to(hx, hz, Y, name)
    w.setup_view(); w.live('%d' % dist); time.sleep(8); shots = []
    for r, dz in enumerate(w.ROWS):
        for dx in (w.COLS if r % 2 == 0 else w.COLS[::-1]):
            x, z = b['cx'] + dx, b['cz'] + dz; q = w.position()
            if not q or abs(q[0] - hx) > 80 or abs(q[2] - hz) > 80: raise SystemExit('STOP: left the hover spot %s' % (q,))
            w.live('panto %.2f %.2f' % (x - q[0], z - q[2])); time.sleep(10 if not shots else 4.5)
            rr = subprocess.run([os.path.join(w.MCP, 'capture-game-window.exe'), '--scale', '1'], capture_output=True, text=True)
            f = 'shot_%02d.png' % len(shots); shutil.move(json.loads(rr.stdout)['path'], os.path.join(out, f))
            shots.append({'file': f, 'x': x, 'y': q[1] + dist + 1.5, 'z': z, 'kind': 'grid'})
    json.dump({'player': list(q), 'centre': [b['cx'], b['cz']], 'fov': 20, 'shots': shots, 'heights': b['heights'], 'hx0': b['hx0'], 'hz0': b['hz0']}, open(os.path.join(out, 'shots.json'), 'w'), indent=1)
finally:
    w.view_off()
print(subprocess.run([sys.executable, os.path.join(w.E, 'world_stitch.py'), out], cwd=w.E, capture_output=True, text=True).stdout[-200:])
q = w.position(); w.fly_to(q[0], q[2], Y, 'height'); w.fly_to(2240, 880, Y, 'home'); print(w.fly_to(2240, 880, 915, 'low'))
