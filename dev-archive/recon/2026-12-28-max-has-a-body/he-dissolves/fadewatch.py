"""fadewatch.py : Mad Max, read only. Which float in the game's memory is Max's fade?
 state A = camera squeezed, he is gone; state B = camera free, he is there. Snapshot A, B, A, B: keep floats that are one value in every A and
 another in every B, one of them close to 1 (there) and the other close to 0 (gone)."""
import sys, os, time, re, json, struct
S = 'SCRATCH/'
OUT = sys.argv[1]
src = open(S + 'sweep.py').read(); src = src[:src.index("out=sys.argv[1]")]; exec(src)
src = open(S + 'squeeze.py').read(); exec(src[src.index("L='D:"):src.index("for y in (")])
sys.path.insert(0, os.path.expanduser('~/github-backups/mad-max-vr/dev-archive/recon/2026-12-17-the-camera-looks-where-the-head-looks'))
import memscan as M, numpy as np, subprocess
o = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq MadMax.exe', '/FO', 'CSV', '/NH'], capture_output=True, text=True).stdout
h = M.openp(int(o.split('","')[1]))


def gone():
    im, q = shot(); return skin(im) < 0.01


def to_a():
    for k in range(8):
        pose(60, -20); time.sleep(1.8); pose(-60, -20); time.sleep(2.0)
        if dist() < 0.75 and gone(): return True
    return False


def to_b():
    pose(60, -20); time.sleep(2.0); return not gone()


def read_all(keep=None):
    """keep None: every float that is ~0 (A). Otherwise the values at those addresses."""
    R = []
    for base, size in M.regions(h):
        if size > (1 << 30): continue
        for off in range(0, size, 64 << 20):
            b = M.readb(h, base + off, min(64 << 20, size - off))
            if not b: continue
            v = np.frombuffer(b[:len(b) // 4 * 4], np.float32)
            i = np.nonzero(np.abs(v) < 0.02)[0] if keep is None else None
            R.append((base + off, v, i))
    return R


t0 = time.time()
if not to_a(): raise SystemExit('camera would not be squeezed')
print('A after %.0f s, camera %.2f m' % (time.time() - t0, dist()))
A = {}
for a, v, i in read_all(): A[a] = (len(v), np.packbits(np.abs(v) < 0.02))
print('A read %.0f s, %d pieces, %.1f GB' % (time.time() - t0, len(A), sum(n for n, _ in A.values()) * 4 / 1e9))
assert to_b(), 'he should be there'
C = []
for a, (n, bits) in A.items():
    b = M.readb(h, a, n * 4)
    if not b or len(b) < n * 4: continue
    v = np.frombuffer(b, np.float32); z = np.unpackbits(bits)[:n].astype(bool)
    C.append(np.nonzero(z & (v > 0.98) & (v < 1.02))[0].astype(np.int64) * 4 + a)
C = np.concatenate(C); print('0 when gone, 1 when there: %d after %.0f s' % (len(C), time.time() - t0))


def at(C):
    r = np.full(len(C), np.nan, np.float32); C = np.asarray(C); page = C >> 16
    for p in np.unique(page):
        s = np.nonzero(page == p)[0]; lo = int(C[s].min()); b = M.readb(h, lo, int(C[s].max()) - lo + 4)
        if b and len(b) >= int(C[s].max()) - lo + 4: r[s] = [struct.unpack_from('<f', b, int(x) - lo)[0] for x in C[s]]
    return r


for rnd in range(3):
    if not to_a(): print('not squeezed again'); break
    v = at(C); C = C[np.abs(v) < 0.02]; print('gone again: %d left, %.0f s' % (len(C), time.time() - t0))
    if not to_b(): print('he should be there'); break
    v = at(C); C = C[np.abs(v - 1) < 0.02]; print('there again: %d left, %.0f s' % (len(C), time.time() - t0))
    if len(C) < 400 and rnd: break
json.dump([int(x) for x in C], open(OUT, 'w')); pose(0, 0)
E = None
for x in C[:60]: print(hex(int(x)), end=' ')
