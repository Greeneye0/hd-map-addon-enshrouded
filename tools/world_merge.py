# Merges repeat takes of a block (world_capture.py with HDW_OUT=world\takes\tN) into world\b_i_j.jpg: per area the take
# with the most fine detail wins. A cloud shadow and fog both flatten the fine detail, so the clear take wins either way.
# The first take is kept as world\takes\t1\b_i_j.jpg. usage: python world_merge.py [i,j ...]   (default: every block with a take)
import sys, os, glob, shutil, cv2, numpy as np
E = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(os.environ['HDW_W']) if os.environ.get('HDW_W') else os.path.join(E, 'world'); T = os.path.join(W, 'takes')
def detail(img):
    lum = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    hp = lum - cv2.GaussianBlur(lum, (0, 0), 4); e = cv2.GaussianBlur(hp * hp, (0, 0), 60)
    seen = cv2.erode((lum > 8).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
    return e, seen
def merge(name):
    os.makedirs(os.path.join(T, 't1'), exist_ok=True); first = os.path.join(T, 't1', name + '.jpg')
    if not os.path.exists(first): shutil.copy(os.path.join(W, name + '.jpg'), first)
    paths = [first] + sorted(p for p in glob.glob(os.path.join(T, 't*', name + '.jpg')) if os.path.abspath(p) != os.path.abspath(first))
    if len(paths) < 2: return
    imgs = [cv2.imread(p) for p in paths]; es = []; seens = []
    for im in imgs: e, s_ = detail(im); es.append(e); seens.append(s_)
    top = np.maximum.reduce(es) + 1e-3
    ws = [cv2.GaussianBlur((e / top) ** 6, (0, 0), 30) * s_ + 1e-4 * s_ for e, s_ in zip(es, seens)]
    tot = np.add.reduce(ws); out = np.zeros(imgs[0].shape, np.float32)
    for im, w in zip(imgs, ws): out += im.astype(np.float32) * (w / np.maximum(tot, 1e-9))[..., None]
    cv2.imwrite(os.path.join(W, name + '.jpg'), np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
    share = [float((w / np.maximum(tot, 1e-9)).mean()) for w in ws]
    print(name, 'takes', len(imgs), 'share of each', np.round(share, 2), flush=True)
names = ['b_%s_%s' % tuple(a.split(',')) for a in sys.argv[1:]] or sorted({os.path.basename(p)[:-4] for p in glob.glob(os.path.join(T, 't[2-9]*', 'b_*.jpg'))})
for n in names: merge(n)
