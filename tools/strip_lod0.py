"""hdworld.pak without its finest level's pictures (the tables stay, level 0 all empty): the night pack as it ships, so
the one HD Map zip stays under the 512 MiB Kiln's Add Mod takes. The mod enlarges level 1 where level 0 has no picture.
usage: strip_lod0.py in.pak out.pak"""
import struct, sys
src, dst = sys.argv[1], sys.argv[2]
with open(src, 'rb') as f:
    magic, lods = struct.unpack('<4sI', f.read(8)); assert magic == b'HDW2'
    L = [struct.unpack('<II', f.read(8)) for _ in range(lods)]
    T = [list(struct.iter_unpack('<II', f.read(a * a * 8))) for n, a in L]
    head = 8 + lods * 8 + sum(a * a * 8 for n, a in L)
    out = open(dst, 'wb'); out.write(b'\0' * head); pos = head; kept = 0
    for k in range(lods):
        for i, (off, size) in enumerate(T[k]):
            if k == 0 or size == 0: T[k][i] = (0, 0); continue
            f.seek(off); out.write(f.read(size)); T[k][i] = (pos, size); pos += size; kept += 1
    out.seek(0); out.write(b'HDW2' + struct.pack('<I', lods))
    for n, a in L: out.write(struct.pack('<II', n, a))
    for t in T:
        for off, size in t: out.write(struct.pack('<II', off, size))
    out.close()
print(dst, kept, 'pictures', round(pos / 1048576, 1), 'MiB')
