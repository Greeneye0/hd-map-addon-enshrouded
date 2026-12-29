import ctypes, struct, sys
k = ctypes.windll.kernel32; k.OpenProcess.restype = ctypes.c_void_p
def rd(pid, a, n):
    h = ctypes.c_void_p(k.OpenProcess(0x0410, False, pid)); b = ctypes.create_string_buffer(n); g = ctypes.c_size_t(); k.ReadProcessMemory(h, ctypes.c_void_p(a), b, n, ctypes.byref(g)); k.CloseHandle(h); return b.raw[:g.value]
if __name__ == '__main__':
    d = rd(int(sys.argv[1]), int(sys.argv[2], 16), 0x1c0)
    for i in range(0x30, len(d), 16): print('+%03x' % i, d[i:i+16].hex(' ', 4), ' '.join('%12.6g' % v for v in struct.unpack_from('<4f', d, i)))
