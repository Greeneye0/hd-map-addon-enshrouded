# Takes the released HD map files apart again, so make_hdworld_pack.py can build new ones from them.
#   python unpack_hdmap.py zones <hdzones.bin>
#       writes fogzone_level.npy (uint8 [z, x], 10,240 x 10,240: the Flame level each metre's Shroud zone needs, 0 = no
#       Shroud, z ascending) and fogZoneNormal.png (the Shroud cloud texture) next to this script
#   python unpack_hdmap.py pictures <hdworld.pak> <folder> [<west> <south> <east> <north>]
#       writes the finest pictures as b_<x>_<z>.jpg, each with a .json {west, south, ppm}: squares of 1,024 m with 16 m
#       more on every side, so neighbours overlap. All of the world, or the squares that touch the given area (metres, as
#       the World Map shows them: x to the east, z to the north, 0..10240).
#       make_hdworld_pack.py reads the folder with HDW_W=<folder>.
# The file formats are at the top of make_hdworld_pack.py. Needs numpy and opencv-python.
import sys, os, json, struct, numpy as np, cv2
E = os.path.dirname(os.path.abspath(__file__))
WORLD, TILE, SQUARE, MARGIN = 10240, 256, 1024, 16

def zones(path):
    b = open(path, 'rb').read()
    if b[:4] != b'HDZ1': raise SystemExit('not an hdzones.bin: ' + path)
    n, size = struct.unpack_from('<II', b, 4)
    runs = np.frombuffer(b, np.dtype([('count', '<u2'), ('level', 'u1')]), size // 3, 12)
    level = np.repeat(runs['level'], runs['count']).reshape(n, n)
    side = struct.unpack_from('<I', b, 12 + size)[0]
    tex = np.frombuffer(b, np.uint8, side * side * 3, 16 + size).reshape(side, side, 3)
    np.save(os.path.join(E, 'fogzone_level.npy'), level)
    cv2.imwrite(os.path.join(E, 'fogZoneNormal.png'), cv2.cvtColor(tex, cv2.COLOR_RGB2BGR))
    print('fogzone_level.npy', level.shape, 'levels', np.unique(level).tolist(), '- fogZoneNormal.png', tex.shape[:2])

def pictures(path, out, area):
    f = open(path, 'rb'); magic, lods = struct.unpack('<4sI', f.read(8))
    if magic != b'HDW2': raise SystemExit('not an hdworld.pak: ' + path)
    sizes = [struct.unpack('<II', f.read(8)) for _ in range(lods)]
    tables = [np.frombuffer(f.read(a * a * 8), '<u4').reshape(a, a, 2) for _, a in sizes]
    k = next(i for i, t in enumerate(tables) if t[..., 1].any())   # (the night pack ships without its finest level)
    ppm = sizes[k][0] / WORLD; across = sizes[k][1]; table = tables[k]; tm = TILE / ppm
    os.makedirs(out, exist_ok=True); done = 0
    print('finest level: %g pixels a metre' % ppm)
    for j in range(WORLD // SQUARE):
        for i in range(WORLD // SQUARE):
            x0, z0 = i * SQUARE, j * SQUARE
            if x0 >= area[2] or x0 + SQUARE <= area[0] or z0 >= area[3] or z0 + SQUARE <= area[1]: continue
            west, south = max(0, x0 - MARGIN), max(0, z0 - MARGIN)
            east, north = min(WORLD, x0 + SQUARE + MARGIN), min(WORLD, z0 + SQUARE + MARGIN)
            tx0, tx1 = int(west // tm), int(np.ceil(east / tm)); ty0, ty1 = int(south // tm), int(np.ceil(north / tm))
            big = np.zeros(((ty1 - ty0) * TILE, (tx1 - tx0) * TILE, 3), np.uint8); any_ = False
            for ty in range(ty0, min(ty1, across)):
                for tx in range(tx0, min(tx1, across)):
                    pos, size = (int(v) for v in table[ty, tx])
                    if not size: continue
                    f.seek(pos); im = cv2.imdecode(np.frombuffer(f.read(size), np.uint8), cv2.IMREAD_UNCHANGED); any_ = True
                    if im.shape[2] == 4: im = im[..., :3] * (im[..., 3:] > 0)   # (black = no picture there)
                    r = (ty1 - 1 - ty) * TILE; c = (tx - tx0) * TILE; big[r:r + TILE, c:c + TILE] = im
            if not any_: continue
            c0 = round((west - tx0 * tm) * ppm); r0 = round((ty1 * tm - north) * ppm)
            pic = big[r0:r0 + round((north - south) * ppm), c0:c0 + round((east - west) * ppm)]
            name = os.path.join(out, 'b_%d_%d' % (i, j))
            cv2.imwrite(name + '.jpg', pic, [cv2.IMWRITE_JPEG_QUALITY, 95])
            json.dump({'west': west, 'south': south, 'ppm': ppm}, open(name + '.json', 'w'))
            done += 1; print(name + '.jpg', pic.shape[1], 'x', pic.shape[0], flush=True)
    print(done, 'pictures')

a = sys.argv[1:]
if a[:1] == ['zones'] and len(a) == 2: zones(a[1])
elif a[:1] == ['pictures'] and len(a) in (3, 7): pictures(a[1], a[2], [float(v) for v in a[3:]] or [0, 0, WORLD, WORLD])
else: raise SystemExit(open(__file__, encoding='utf-8').read().split('import sys')[0])
