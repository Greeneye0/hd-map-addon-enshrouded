# The game's height fog (the blue haze over low ground): distance fade pair at block +0xb0 / +0xb4 (0.0072, 0.1: full from 125 m on). python fogheight.py <pid> <block hex> off|on|show
import ctypes, struct, sys, fogread as f
def wr(pid, a, b):
    k = f.k; h = ctypes.c_void_p(k.OpenProcess(0x0438, False, pid)); g = ctypes.c_size_t(); ok = k.WriteProcessMemory(h, ctypes.c_void_p(a), b, len(b), ctypes.byref(g)); k.CloseHandle(h); return bool(ok)
if __name__ == '__main__':
    p, b = int(sys.argv[1]), int(sys.argv[2], 16); d = f.rd(p, b, 0x120)
    assert struct.unpack_from('<4s', d, 0x44)[0] == bytes.fromhex('8bc4e2ff'), 'not the fog block'
    print('fade', struct.unpack_from('<2f', d, 0xb0), 'extinction %.5f density %.5f scale %.5f base %.1f' % struct.unpack_from('<f4xf12x2f', d, 0x90))
    v = {'off': struct.pack('<2f', 0, 0), 'on': bytes.fromhex('faedeb3bd0cccc3d')}.get(sys.argv[3])
    if v: print('write', wr(p, b + 0xb0, v))
