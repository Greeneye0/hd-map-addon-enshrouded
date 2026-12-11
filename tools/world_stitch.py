# Stitches one captured block of the whole-world run (world_capture.py): <block folder>/shots.json -> <block folder>.jpg
# (2 px a metre, north up, the block centre +-720 m) and <block folder>.json {west, south, ppm, covered, rms}.
import sys, os, json, math, cv2, numpy as np
import stitch
d = sys.argv[1].rstrip('/\\'); meta = json.load(open(os.path.join(d, 'shots.json'))); ppm = 2.0
stitch.H = np.load(os.path.join(os.path.dirname(d), meta['heights'])); stitch.HX0, stitch.HZ0 = meta['hx0'], meta['hz0']
pos = stitch.H[stitch.H > 0]   # (no ground in the data = open water: about the lowest ground there)
if pos.size: stitch.H = np.where(stitch.H > 0, stitch.H, np.percentile(pos[::97], 2)).astype(np.float32)
f = 800 / math.tan(math.radians(meta['fov'] / 2)); cx, cz = meta['centre']
shots = [(cv2.imread(os.path.join(d, s['file'])), (s['x'], s['y'], s['z'])) for s in meta['shots']]
box = (cx - 720, cz - 720, cx + 720, cz + 720)
g, a, b, rms, rms0 = stitch.fit_light(shots, f, (cx - 1000, cz - 880, cx + 1000, cz + 880))
print('gains', np.round(np.exp(g), 3), 'a %.3f b %.3f' % (a, b), 'rms %.3f (before %.3f)' % (rms, rms0))
fixed = [(stitch.relight(img, g[k], a, b), cam) for k, (img, cam) in enumerate(shots)]
m, ok = stitch.mosaic(fixed, f, box, ppm, feather_m=12.0, reach=[0.0] * len(shots))
cv2.imwrite(d + '.jpg', m, [cv2.IMWRITE_JPEG_QUALITY, 92])
json.dump({'west': box[0], 'south': box[1], 'ppm': ppm, 'covered': float(ok.mean()), 'rms': float(rms)}, open(d + '.json', 'w'))
print(m.shape, 'covered', ok.mean())
