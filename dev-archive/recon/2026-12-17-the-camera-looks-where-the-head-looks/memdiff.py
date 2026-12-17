"""memdiff.py - find an UNKNOWN float by how it changes (the Cheat Engine "unknown initial value" way).

    python memdiff.py snap  <pid> <dir>                         save every writable region (floats) to <dir>
    python memdiff.py first <pid> <dir> <out.npz> <inc|dec|same|changed> [--lo -200 --hi 200]
                                                               compare the live memory with the snapshot
    python memdiff.py next  <pid> <in.npz> <out.npz> <inc|dec|same|changed>
    python memdiff.py show  <pid> <in.npz> [--max 40]
"""
import os, sys, json
import numpy as np
DT = np.float64 if '--f64' in sys.argv else np.float32
SZ = np.dtype(DT).itemsize
if '--f64' in sys.argv: sys.argv.remove('--f64')
from memscan import openp, regions, readb, opt

def live_region(h, base, size):
    b = readb(h, base, size)
    if not b: return None
    return np.frombuffer(b[:len(b) // SZ * SZ], DT)

def keep(op, old, new):
    with np.errstate(invalid="ignore"):
        if op == "inc": return new > old
        if op == "dec": return new < old
        if op == "same": return new == old
        if op == "changed": return new != old
    raise SystemExit("op?")

def main():
    a = sys.argv[1:]
    lo = opt(a, "--lo", -200.0); hi = opt(a, "--hi", 200.0); mx = opt(a, "--max", 40)
    cmd, pid = a[0], a[1]; h = openp(pid)
    if cmd == "snap":
        d = a[2]; os.makedirs(d, exist_ok=True); idx = []; tot = 0
        chunks = []
        for base, size in regions(h):
            for off in range(0, size, 1 << 26): chunks.append((base + off, min(1 << 26, size - off)))
        for base, size in chunks:
            arr = live_region(h, base, size)
            if arr is None: continue
            fn = os.path.join(d, "%x.bin" % base); arr.tofile(fn); idx.append([base, size]); tot += arr.nbytes
        json.dump(idx, open(os.path.join(d, "index.json"), "w")); print("%d regions, %.0f MB" % (len(idx), tot / 1e6))
    elif cmd == "first":
        d, out, op = a[2], a[3], a[4]; idx = json.load(open(os.path.join(d, "index.json")))
        addrs, vals = [], []
        for base, size in idx:
            old = np.fromfile(os.path.join(d, "%x.bin" % base), np.uint8); old = old[:len(old)//SZ*SZ].view(DT)
            new = live_region(h, base, size)
            if new is None: continue
            n = min(len(old), len(new)); old, new = old[:n], new[:n]
            with np.errstate(invalid="ignore"):
                m = keep(op, old, new) & np.isfinite(new) & (new > lo) & (new < hi) & np.isfinite(old)
            i = np.nonzero(m)[0]
            addrs.append(base + i.astype(np.int64) * SZ); vals.append(new[i])
        A = np.concatenate(addrs) if addrs else np.zeros(0, np.int64); V = np.concatenate(vals) if vals else np.zeros(0, DT)
        np.savez(out, a=A, v=V); print("%d candidates" % len(A))
    elif cmd == "next":
        src, out, op = a[2], a[3], a[4]; z = np.load(src); A, V = z["a"], z["v"]
        newv = np.full(len(A), np.nan, DT)
        # read by 1 MB pages that hold candidates
        pages = np.unique(A >> 20)
        for p in pages:
            sel = np.nonzero((A >> 20) == p)[0]
            b = readb(h, int(p) << 20, 1 << 20)
            if not b:
                for k in sel:
                    bb = readb(h, int(A[k]), SZ)
                    if bb and len(bb) == SZ: newv[k] = np.frombuffer(bb, DT)[0]
                continue
            arr = np.frombuffer(b[:len(b) // SZ * SZ], DT)
            off = ((A[sel] - (int(p) << 20)) // SZ).astype(np.int64)
            ok = off < len(arr)
            newv[sel[ok]] = arr[off[ok]]
        m = keep(op, V, newv) & np.isfinite(newv)
        np.savez(out, a=A[m], v=newv[m]); print("%d of %d kept" % (m.sum(), len(A)))
        for k in np.nonzero(m)[0][:mx]: print("  %x  %g -> %g" % (A[k], V[k], newv[k]))
    elif cmd == "show":
        z = np.load(a[2]); A, V = z["a"], z["v"]
        for k in range(min(mx, len(A))):
            bb = readb(h, int(A[k]), SZ); now = np.frombuffer(bb, DT)[0] if bb else None
            print("  %x  %g  now %s" % (A[k], V[k], now))

if __name__ == "__main__":
    main()
