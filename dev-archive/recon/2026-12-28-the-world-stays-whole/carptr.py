"""Two-step pointer chains [[exe+s]+o1]+o2 to the car's matrix. Read only.  carptr.py IN.npz OUT.json x z [tol]
Takes the matrices of IN.npz that now sit at (x, z) as targets."""
import sys, json, time, os
import numpy as np
sys.argv, A = [sys.argv[0], 'none', 'none'], sys.argv[1:]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'carscan.py')).read()
exec(src[:src.index("h = M.openp(pid())")])
h = M.openp(pid()); t0 = time.time(); X, Z = float(A[2]), float(A[3]); tol = float(A[4]) if len(A) > 4 else 0.12
EXE, EXE_END, SPAN1, SPAN2 = 0x140000000, 0x143800000, 0x1000, 0x1400
T = []
for a in np.load(A[0])['a']:
    b = M.readb(h, int(a), 64)
    if b and len(b) == 64:
        m = np.frombuffer(b, np.float32)
        if abs(m[12] - X) < tol and abs(m[14] - Z) < tol and good(m[None], m[12:15], 1)[0]: T.append(int(a))
T = np.array(sorted(T), np.uint64); print(len(T), 'targets')
def pointers(targets, span):
    """every 8-aligned pointer in writable memory whose value is at most span below a target: (where, target index, offset)"""
    W_, I_, O_ = [], [], []
    for base, size in M.regions(h):
        for off in range(0, size, 64 << 20):
            b = M.readb(h, base + off, min(64 << 20, size - off))
            if not b or len(b) < 8: continue
            q = np.frombuffer(b[:len(b) // 8 * 8], np.uint64)
            i = np.searchsorted(targets, q)                         # first target >= the pointer
            i2 = np.minimum(i, len(targets) - 1)
            ok = (i < len(targets)) & (q > 0x10000) & (targets[i2] - q <= span)
            k = np.nonzero(ok)[0]
            W_.append(base + off + k * 8); I_.append(i2[k]); O_.append((targets[i2[k]] - q[k]).astype(np.int64))
    return np.concatenate(W_).astype(np.uint64), np.concatenate(I_), np.concatenate(O_)
w1, i1, o2 = pointers(T, SPAN2); print(len(w1), 'pointers to them, %.0f s' % (time.time() - t0))
s = np.argsort(w1); w1, i1, o2 = w1[s], i1[s], o2[s]
out = []
direct = (w1 >= EXE) & (w1 < EXE_END)
for k in np.nonzero(direct)[0]: out.append((int(w1[k]) - EXE, None, int(o2[k])))
b = b''.join((M.readb(h, a, n) or bytes(n)) for a, n in [(EXE + 0x1700000, 0x400000)]); q = np.frombuffer(b, np.uint64)
for j in range(len(q)):
    v = int(q[j])
    if v < 0x10000 or v > 0x7FFFFFFFFFFF: continue
    lo = np.searchsorted(w1, np.uint64(v)); hi = np.searchsorted(w1, np.uint64(v + SPAN1), side='right')
    for k in range(lo, min(hi, lo + 40)): out.append((0x1700000 + j * 8, int(w1[k]) - v, int(o2[k])))
json.dump(out, open(A[1], 'w')); print(len(out), 'chains, %.0f s' % (time.time() - t0))
from collections import Counter
print('by last offset:', Counter(hex(o[2]) for o in out).most_common(12))
for s_, a_, b_ in sorted(out, key=lambda c: ((c[1] or 0) + c[2]))[:30]: print(hex(s_), a_ if a_ is None else hex(a_), hex(b_))
