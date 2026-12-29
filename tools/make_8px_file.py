"""The optional 8 px a meter download: the finest level of an 8 px map (hdworld.pak, HDW2) as a file of its own,
hdworld_8px.pak, for the 4 px map of the same pictures. Same format, one level.
usage: make_8px_file.py <8 px hdworld.pak> <4 px hdworld.pak> <out hdworld_8px.pak>"""
import hashlib, os, random, struct, sys
import numpy as np

def head(f):
    magic, levels = struct.unpack('<4sI', f.read(8)); assert magic == b'HDW2', 'not a map file'
    sizes = [struct.unpack('<II', f.read(8)) for _ in range(levels)]
    return sizes, [np.frombuffer(f.read(a * a * 8), '<u4').reshape(-1, 2).astype(np.int64) for _, a in sizes]

src, four, out = sys.argv[1:4]
with open(src, 'rb') as f, open(four, 'rb') as g:
    sizes, tables = head(f); base, _ = head(g)
    (n, across), t = sizes[0], tables[0]
    assert n == base[0][0] * 2 and across == base[0][1] * 2, 'the 8 px map is not twice as fine as the other one'
    used = t[:, 1] > 0; first, end = t[used, 0].min(), (t[used, 0] + t[used, 1]).max()
    assert end - first == t[used, 1].sum(), 'its pictures do not lie in one piece'
    start = 16 + across * across * 8; new = t.copy(); new[used, 0] += start - first; assert new.max() < 2 ** 32
    f.seek(first); left = int(end - first)
    with open(out + '.tmp', 'wb') as o:
        o.write(b'HDW2' + struct.pack('<III', 1, n, across) + new.astype('<u4').tobytes())
        while left:
            b = f.read(min(left, 1 << 24)); assert b; o.write(b); left -= len(b)
    with open(out + '.tmp', 'rb') as o:  # (looked at again as the mod reads it)
        (size,), (check,) = head(o); assert size == (n, across)
        for i in random.sample(list(np.nonzero(used)[0]), 2000):
            o.seek(check[i, 0]); f.seek(t[i, 0]); b = o.read(check[i, 1]); assert b == f.read(t[i, 1]) and b[:2] in (b'\xff\xd8', b'\x89P'), i
os.replace(out + '.tmp', out)
print(out, os.path.getsize(out), 'bytes', int(used.sum()), 'pictures', hashlib.file_digest(open(out, 'rb'), 'sha256').hexdigest())
