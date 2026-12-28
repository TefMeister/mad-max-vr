"""What the mod's twelve chains to Max read now, and what stands in the 48 bytes before the position (a rotation?)."""
import sys, os, re, struct
import numpy as np
sys.argv = ['x', 'none', 'none']
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'carscan.py')).read()
exec(src[:src.index("h = M.openp(pid())")]); h = M.openp(pid()); EXE = 0x140000000
c = open(os.path.expanduser('~/github-backups/staging/mad-max-vr/proxy-dxgi/src/mm_fp_provider.c')).read()
for s, a, b in re.findall(r'\{ (0x\w+), (0x\w+), (0x\w+) \}', c):
    s, a, b = int(s, 16), int(a, 16), int(b, 16)
    p = struct.unpack('<Q', M.readb(h, EXE + s, 8) or bytes(8))[0]; q = struct.unpack('<Q', (p and M.readb(h, p + a, 8)) or bytes(8))[0]
    m = M.readb(h, q + b - 48, 64) if q else None
    if not m: print(hex(s), hex(a), hex(b), 'nothing'); continue
    f = np.frombuffer(m, np.float32); print(hex(s), hex(a), hex(b), 'obj %x' % q, 'pos', np.round(f[12:15], 2), 'rows', np.round(f[:12], 2).tolist())
