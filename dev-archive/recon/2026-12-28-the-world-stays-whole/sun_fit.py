"""One world direction for the sun from saved views sun_<yaw>_<pitch>.png? sun_fit.py FOLDER   (yaw + = left)
The disc = the middle of the whitest pixels in the sky part (whiteness: the darkest colour channel)."""
import sys, glob, re, math, os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, label
from scipy.optimize import least_squares
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sun_check.py')).read()
exec(src[src.index('def project'):src.index('O = []')])
O = []
for f in sorted(glob.glob(sys.argv[1] + '/sun_*_*.png')):
    m = re.search(r'sun_([+-]\d+)_([+-]\d+)\.png', f)
    if not m: continue
    a = np.asarray(Image.open(f).convert('RGB'), float).min(2)
    h, w = a.shape
    g = gaussian_filter(a, 2)
    g[int(h * .33):] = 0; g[:int(h * .14), :int(w * .36)] = 0
    L, n = label(g > g.max() - 6)
    k = L[np.unravel_index(np.argmax(g), g.shape)]
    y, x = np.nonzero(L == k)
    O.append((float(m[1]), float(m[2]), x.mean() - w / 2, h / 2 - y.mean(), len(x), g.max()))
def miss(k):
    az, el, sx, sy = k
    return [e for yaw, pitch, x, y, *_ in O for px, py in [project(az, el, yaw, pitch)] for e in (sx * px - x, sy * py - y)]
b = min((least_squares(miss, (a, e, 370, 180), bounds=([-180, 0, 100, 100], [180, 89, 700, 700])) for a in (-80, -40, 0, 40) for e in (20, 40)), key=lambda f: f.cost)
az, el, sx, sy = b.x
print('one direction for all: %.1f deg right, %.1f deg up; preview scale %.0f x %.0f px' % (-az, el, sx, sy))
r = miss(b.x)
for o, i in zip(O, range(0, len(r), 2)):
    print('head %+4.0f left %+3.0f up: disc at %+5.0f %+4.0f (%3d px, white %3.0f), misses by %4.1f deg' % (*o, math.degrees(math.hypot(r[i] / sx, r[i + 1] / sy))))
