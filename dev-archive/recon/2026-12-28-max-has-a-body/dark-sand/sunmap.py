"""sunmap.py N : the copied shadow picture of probe N against the ground it should show.
For points on the ground along a few picture columns: depth from the copied depth picture, place in the world, S, what the shadow picture holds there."""
import re, sys, numpy as np
from PIL import Image
G = 'D:/SteamLibrary/steamapps/common/Mad Max/'
S_ = 'SCRATCH/'
N = int(sys.argv[1])
s = open(G + 'madmax_vr_proxy_log.txt', 'rb').read().decode('latin1')
B = {}
for blk in re.split(r'(?=\[[\d:.]+\] sunprobe \d+ kind)', s)[1:]:
    h = re.match(r'\[([\d:.]+)\] sunprobe (\d+) kind (\d)', blk)
    if int(h[2]) != N: continue
    d = {}
    for k, r, v in re.findall(r'sunprobe ([\w-]+) r(\d+) ([^\r\n]+)', blk): d.setdefault(k, {})[int(r)] = list(map(float, v.split()))
    B[int(h[3])] = {k: np.array([d[k][i] for i in sorted(d[k])]) for k in d}
c, a = B[0]['sun-before'], B[0]['sun-after']; ray = B[1]['ray-after']


def tex(slot):
    b = open(G + 'madmax_vr_sun_%d_%d.bin' % (N, slot), 'rb').read()
    w, h, n, f, p = np.frombuffer(b[:20], '<u4')
    raw = np.frombuffer(b[20:], np.uint8).reshape(-1, h, p)
    print('t%d' % slot, w, h, 'slices', n, 'format', f, 'pitch', p)
    if f in (53, 54, 55, 56): out = raw.reshape(-1, h, p).view('<u2')[:, :, :w] / 65535.0
    elif f in (39, 40, 41): out = raw.view('<f4')[:, :, :w]
    elif f in (44, 45, 46, 47): out = (raw.view('<u4')[:, :, :w] & 0xffffff) / 16777215.0
    elif f in (19, 20, 21): out = raw.view('<f4')[:, :, ::2][:, :, :w]
    else: raise SystemExit('format %d not known' % f)
    return out


M, D = tex(14), tex(0)[0]
np.set_printoptions(precision=4, suppress=True, linewidth=180)
zc = np.linalg.norm(c[1:4, 2])
print('shadow picture: least %s most %s, empty (0) %s (1) %s' % ([float(m.min()) for m in M], [float(m.max()) for m in M], [round(float((m == 0).mean()), 3) for m in M], [round(float((m == 1).mean()), 3) for m in M]))
H, W = D.shape
print('column row | metres | slice u v | S.z | stored | ground minus stored in metres along the light (+ = in shadow)')
for qx in (0.0, 0.35):
    for qy in np.arange(-0.95, -0.02, 0.09):
        px, py = int((qx + 1) / 2 * W), int((1 - qy) / 2 * H)
        dep = float(D[py, px])
        if dep <= 0: continue
        w = 1 / (dep * c[0][0] + c[0][1]); y = qx * ray[1] + qy * ray[2] + ray[4]; P = y[:3] / y[3] * ray[0][0] * w
        S = P @ a[1:4, :3] + a[4, :3]; sl = 0
        if max(abs(S[:2] * 10 - 5)) >= 4.95:
            T = S * [c[21][3], c[21][3], 1] + c[21][:3]; sl = 1
            if max(abs(T[:2] * 10 - 5)) >= 4.95: T = S * [c[22][3], c[22][3], 1] + c[22][:3]; sl = 2
            S = T
        m = M[sl]; h2, w2 = m.shape; u, v = S[0] * w2, S[1] * h2
        if not (0 <= u < w2 and 0 <= v < h2): print('outside', S); continue
        st = float(m[int(v), int(u)])
        print('%5.2f %5.2f | %6.1f | %d %.3f %.3f | %.5f | %.5f | %+.2f' % (qx, qy, w, sl, S[0], S[1], S[2], st, (S[2] - st) / zc))
T = []
for m in M:
    lo, hi = np.percentile(m, 2), np.percentile(m, 98)
    T.append(Image.fromarray((np.clip((m - lo) / max(hi - lo, 1e-9), 0, 1) * 255).astype(np.uint8)).resize((480, 480)))
Z = Image.new('L', (1440, 480))
for i, t in enumerate(T[:3]): Z.paste(t, (i * 480, 0))
Z.save(S_ + 'sunmap%d.jpg' % N, quality=88)
