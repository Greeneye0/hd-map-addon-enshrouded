# single shots straight over spots the others left uncovered: python spots8.py x,z ...   (names x_9k_00_1); HD8_LOWEST: the character no lower than this
import sys, os, json, time, shutil, subprocess, numpy as np, capture8 as c
w = c.w; c.view()
for k, a in enumerate(sys.argv[1:]):
    x, z = (float(v) for v in a.split(',')); g = c.around(x, z, 40, 40); top = float(np.percentile(g, 98)); n = 'x_9%d_00_1' % k; p = c.place(x, max(top + 70, float(os.environ.get('HD8_LOWEST', '0'))), z); w.live('fov %.2f' % c.FOV); dist = round(top + 1500 - p[1] - 1.5); w.live('%d' % dist); w.live('panto %.2f %.2f' % (x - p[0], z - p[2])); time.sleep(8)
    r = subprocess.run([c.EXE, '--scale', '1'], capture_output=True, text=True, check=True); f = os.path.join(c.S, n + '.png'); shutil.move(json.loads(r.stdout)['path'], f)
    json.dump({'name': n, 'x': x, 'z': z, 'y': p[1] + dist + 1.5, 'fov': c.FOV, 'player': p, 'level': top}, open(f[:-4] + '.json', 'w')); print(n, 'top', round(top), 'ground', round(float(g.min())), 'cam', round(p[1] + dist + 1.5), flush=True)
