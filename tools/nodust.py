# Holds the area's dust and overcast (keen::AmbientPostProcessingFloats +0x28, +0x2c, the live blended copy) at 0: a pale veil in the desert.
# python nodust.py <pid> <address of the struct, ambient8.py: its base height is +0xc> <seconds>
import sys, time, struct, ctypes, fogread as f
def main(pid, a, sec):
    k = f.k; h = ctypes.c_void_p(k.OpenProcess(0x0438, False, pid)); g = ctypes.c_size_t(); b = ctypes.create_string_buffer(48); z = b'\0' * 8; t = time.time(); seen = 0; ctypes.windll.winmm.timeBeginPeriod(1)
    while time.time() - t < sec:
        if not k.ReadProcessMemory(h, ctypes.c_void_p(a), b, 48, ctypes.byref(g)): print('the game went'); return
        v = struct.unpack('<12f', b.raw)
        if not (0 <= v[0] < 2 and 0 <= v[1] < 2 and 1 < v[2] < 2000 and 0 < v[3] < 3000 and 0 <= v[10] <= 1 and 0 <= v[11] <= 1): print('not the block any more', v); return
        if v[10] or v[11]: k.WriteProcessMemory(h, ctypes.c_void_p(a + 0x28), z, 8, ctypes.byref(g)); seen += 1
        time.sleep(.004)
    print('held at 0,', seen, 'writes')
if __name__ == '__main__': main(int(sys.argv[1]), int(sys.argv[2], 16), float(sys.argv[3]))
