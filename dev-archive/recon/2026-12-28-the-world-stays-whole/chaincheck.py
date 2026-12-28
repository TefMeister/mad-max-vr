"""Keep the chains that still lead to one living 4x4. chaincheck.py IN.json OUT.json [show]
Reads every chain, takes the place most of them agree on (within 0.3 m), keeps those. Read only."""
import sys, os, json, struct
import numpy as np
from collections import Counter
A = sys.argv[1:]; sys.argv = ['x', 'none', 'none']
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'carscan.py')).read()
exec(src[:src.index("h = M.openp(pid())")]); h = M.openp(pid()); EXE = 0x140000000
C = json.load(open(A[0])); R = []
def u64(a):
    b = M.readb(h, a, 8); return struct.unpack('<Q', b)[0] if b and len(b) == 8 else 0
for s, a, b in C:
    p = u64(EXE + s); p = p if a is None else (u64(p + a) if 0x10000 < p < 0x7FFFFFFFFFFF else 0)
    m = M.readb(h, p + b, 64) if 0x10000 < p < 0x7FFFFFFFFFFF else None
    f = np.frombuffer(m, np.float32) if m and len(m) == 64 else None
    with np.errstate(all='ignore'): ok = f is not None and np.isfinite(f).all() and good(f[None], f[12:15], 1)[0] and np.abs(f[12:15]).sum() > 100
    R.append((s, a, b, f if ok else None))
L = [r for r in R if r[3] is not None]; c = cam()
places = Counter(tuple(np.round(r[3][12:15] / 0.5).astype(int)) for r in L)
print(len(C), 'chains,', len(L), 'lead to a 4x4; camera', np.round(c, 1)); 
for k, n in places.most_common(4):
    r = next(r for r in L if tuple(np.round(r[3][12:15] / 0.5).astype(int)) == k); print('  %4d at' % n, np.round(r[3][12:15], 2), 'heading %.0f' % np.degrees(np.arctan2(r[3][8], r[3][10])), '%.1f m from the camera' % np.linalg.norm(r[3][12:15] - c))
top = next(r for r in L if tuple(np.round(r[3][12:15] / 0.5).astype(int)) == max((p for p in places if np.linalg.norm(np.array(p) * 0.5 - c) < 14), key=lambda p: places[p]))[3][12:15]
K = [r[:3] for r in L if np.linalg.norm(r[3][12:15] - top) < 0.3]
json.dump(K, open(A[1], 'w')); print(len(K), 'kept'); print('statics:', Counter(hex(k[0]) for k in K).most_common(14))
if len(A) > 2:
    for s, a, b in K[:60]: print(hex(s), a if a is None else hex(a), hex(b))
