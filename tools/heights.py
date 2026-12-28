# Ground heights for the HD map's stitcher: the top solid voxel of every 0.5 m column, from the game's voxel data
# with the map mod's scanner (UnlockMapMarkers\tools\resources; run from that folder). Level 6 (0.5 m voxels) has
# tiles only in places; the coarser levels (5: 1 m, 4: 2 m, 3: 4 m) fill the rest.
# usage: python heights.py x0 z0 x1 z1 out.npy   -> float32 metres [z, x], 0.5 m a cell, origin x0, z0 (multiples of 128)
import sys, os, ctypes, struct, time, numpy as np
sys.path.insert(0, '.')
import struct as _s
from kfclib import read_content
W = open('world_now.bin', 'rb').read()   # the game's voxel world resource, taken out of its own files (not included)
def tile(L, tx, tz):
    o = 0x1040 + L*0x18
    tc = _s.unpack_from('<2I', W, o+8); rel, cnt = _s.unpack_from('<iI', W, o+16)
    base = o + 16 + rel; i = tz*tc[0] + tx
    return read_content(W[base+i*32 : base+i*32+16])
dll = ctypes.CDLL(os.path.abspath('voxscan.dll'))
dll.surface_tile.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int]
x0, z0, x1, z1 = (int(v) for v in sys.argv[1:5])
M = 512
out = np.zeros(((z1 - z0) * 2, (x1 - x0) * 2), np.float32)
src = np.zeros(out.shape, np.uint8)
t0 = time.time()
for L in (3, 4, 5, 6):
    vox = 0.5 * 2 ** (6 - L); span = 256 * vox  # metres a voxel, metres a tile
    tc = struct.unpack_from('<2I', W, 0x1040 + L * 0x18 + 8)
    n = 0
    for tz in range(int(z0 // span), min(tc[1], int((z1 - 1) // span) + 1)):
        for tx in range(int(x0 // span), min(tc[0], int((x1 - 1) // span) + 1)):
            d = tile(L, tx, tz)
            if not d: continue
            top = np.zeros(M * M, np.uint8); ty = np.zeros(M * M, np.uint16)
            r = dll.surface_tile(bytes(d), len(d), top.ctypes.data, ty.ctypes.data, M)
            if r < 0: raise ValueError('tile L%d %d,%d: %d' % (L, tx, tz, r))
            gx, gz = r & 255, r >> 8
            if not gx or not gz: continue
            k = int(vox * 2)
            y = ((ty[:gx * 8 * gz * 8].reshape(gz * 8, gx * 8).astype(np.float32) + 1) * vox)
            ok = top[:gx * 8 * gz * 8].reshape(gz * 8, gx * 8) != 0
            y, ok = np.kron(y, np.ones((k, k), np.float32)), np.kron(ok, np.ones((k, k), bool))
            ax, az = int((tx * span - x0) * 2), int((tz * span - z0) * 2)  # the tile's corner in out cells
            sx0, sz0 = max(0, -ax), max(0, -az)
            sx1, sz1 = min(y.shape[1], out.shape[1] - ax), min(y.shape[0], out.shape[0] - az)
            if sx1 <= sx0 or sz1 <= sz0: continue
            o, s, m = out[az + sz0:az + sz1, ax + sx0:ax + sx1], src[az + sz0:az + sz1, ax + sx0:ax + sx1], ok[sz0:sz1, sx0:sx1]
            o[m] = y[sz0:sz1, sx0:sx1][m]; s[m] = L; n += 1
    print('level', L, 'tiles', n, '%.0fs' % (time.time() - t0), flush=True)
np.save(sys.argv[5], out)
print('done', out.shape, 'empty %.4f' % (src == 0).mean(), 'by level', [round(float((src == L).mean()), 3) for L in (3, 4, 5, 6)], 'y', out[src > 0].min(), out.max())
print('at 3698,1291:', out[(1291 - z0) * 2, (3698 - x0) * 2] if z0 <= 1291 < z1 and x0 <= 3698 < x1 else None)
