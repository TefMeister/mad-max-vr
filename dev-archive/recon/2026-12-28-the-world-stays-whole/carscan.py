"""Find the car's own 4x4 (rotation rows, then position) in the running game. Read only.
  carscan.py find OUT.npz        every upright-ish 4x4 whose position is within 14 m of the game's camera
  carscan.py moved IN.npz        those that are still a 4x4 and have moved: grouped by place, with heading and addresses"""
import sys, re, time, os, subprocess
import numpy as np
D = os.path.expanduser('~/github-backups/mad-max-vr/dev-archive/recon/2026-12-17-the-camera-looks-where-the-head-looks')
sys.path.insert(0, D)
import memscan as M
LOG = 'D:/SteamLibrary/steamapps/common/Mad Max/madmax_vr_proxy_log.txt'
def cam():
    f = open(LOG, 'rb'); f.seek(0, 2); f.seek(max(0, f.tell() - 400000)); s = f.read().decode('latin1')
    a = re.findall(r'camera \(slot 9\) (\S+) (\S+) (\S+?);', s)
    b = re.findall(r'car at (\S+) (\S+) (\S+?),', s)
    if b and (not a or s.rfind('car at ') > s.rfind('camera (slot 9)')): a = b      # in the car the log names the car instead
    return np.array(list(map(float, a[-1])), np.float32)
def pid():
    o = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq MadMax.exe', '/FO', 'CSV', '/NH'], capture_output=True, text=True).stdout
    return int(o.split('","')[1])
def good(m, c, far):
    """m: N x 16"""
    R = m[:, [0, 1, 2, 4, 5, 6, 8, 9, 10]].reshape(-1, 3, 3)
    with np.errstate(all='ignore'):
        e = np.abs(np.einsum('nij,nkj->nik', R, R) - np.eye(3, dtype=np.float32)).max((1, 2))
        d = np.linalg.norm(m[:, 12:15] - c, axis=1)
    return (e < 0.01) & (d < far)
h = M.openp(pid()); c = cam(); t0 = time.time()
if sys.argv[1] == 'find':
    A, V = [], []
    for base, size in M.regions(h):
        for off in range(0, size, 64 << 20):
            n = min((64 << 20) + 64, size - off); b = M.readb(h, base + off, n)
            if not b or len(b) < 64: continue
            f = np.frombuffer(b[:len(b) // 4 * 4], np.float32)
            with np.errstate(all='ignore'):
                k = np.nonzero(np.abs(f[12:-3] - c[0]) < 14)[0]
                k = k[(np.abs(f[k + 14] - c[2]) < 14) & (np.abs(f[k + 13] - c[1]) < 14)]
                k = k[np.abs(f[k]) <= 1.001]
            if not len(k): continue
            m = f[k[:, None] + np.arange(16)]; ok = good(m, c, 14)
            A += [base + off + int(i) * 4 for i in k[ok]]; V.append(m[ok])
    V = np.concatenate(V); np.savez(sys.argv[2], a=np.array(A, np.uint64), v=V, c=c)
    print('camera', c, '|', len(A), 'matrices near it, %.0f s' % (time.time() - t0))
else:
    z = np.load(sys.argv[2]); G = {}
    for a, v in zip(z['a'], z['v']):
        b = M.readb(h, int(a), 64)
        if not b or len(b) < 64: continue
        m = np.frombuffer(b, np.float32)
        if not good(m[None], c, 14)[0]: continue
        d = np.linalg.norm(m[12:15] - v[12:15])
        if d < 1: continue
        key = tuple(np.round(m[12:15], 1)) + (round(float(np.degrees(np.arctan2(m[8], m[10])))),)
        G.setdefault(key, []).append((int(a), float(d), m))
    print('camera now', c, 'was', z['c'], '| %d places' % len(G))
    for k, L in sorted(G.items(), key=lambda t: -len(t[1]))[:int(sys.argv[3]) if len(sys.argv) > 3 else 40]:
        m = L[0][2]; w = 'w ok' if abs(m[15] - 1) < 1e-3 and abs(m[3]) + abs(m[7]) + abs(m[11]) < 1e-3 else 'w ?'
        print('%3d x  at %s  row2 heading %4d  up.y %.2f  moved %.1f  %s  %s' % (len(L), k[:3], k[3], m[5], L[0][1], w, ' '.join('%x' % x[0] for x in L[:3])))
