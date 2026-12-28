"""Is the sun in one place of the WORLD at every head angle? sun_check.py yaw[,pitch] ...  (+ = left / up)
Finds the sun's disc (the brightest small blob) in the left eye's picture, then fits ONE direction and the preview's two
scales to all of them. A disc that is glued to the picture leaves a big misfit. Needs 5 or more views with the sun in."""
import sys, time, math, os
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.optimize import least_squares
sys.argv, args = [sys.argv[0], 'none'], sys.argv[1:]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'head_sweep_pictures.py')).read().split("out=sys.argv[1]")[0])


def disc(im):
    a = np.asarray(im, float).sum(2)
    b = gaussian_filter(a, 3) - gaussian_filter(a, 25)          # a small bright thing on a smooth sky
    b[int(a.shape[0] * .37):] = -1e9                            # sky only: no sand, no hands
    b[:int(a.shape[0] * .12), :int(a.shape[1] * .36)] = -1e9    # the objective text
    y, x = np.unravel_index(np.argmax(b), b.shape)
    return x, y, b[y, x], a.shape


def project(az, el, yaw, pitch):
    """Direction (azimuth + = left, elevation) seen by a head turned by yaw (left) and pitch (up): right, up over forward."""
    r = math.radians
    d = np.array([-math.sin(r(az)) * math.cos(r(el)), math.sin(r(el)), math.cos(r(az)) * math.cos(r(el))])
    y, p = r(yaw), r(pitch)
    right = np.array([math.cos(y), 0, math.sin(y)])
    fwd0 = np.array([-math.sin(y), 0, math.cos(y)])
    up0 = np.array([0, 1.0, 0])
    fwd = fwd0 * math.cos(p) + up0 * math.sin(p)
    up = up0 * math.cos(p) - fwd0 * math.sin(p)
    return d @ right / (d @ fwd), d @ up / (d @ fwd)


O = []
for s in args:
    yaw, pitch = (list(map(float, s.split(','))) + [0])[:2]
    pose(yaw, pitch); time.sleep(1.8)
    im, q = shot()
    x, y, v, sh = disc(im)
    O.append((yaw, pitch, x - sh[1] / 2, sh[0] / 2 - y, v))
    im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sun_%+.0f_%+.0f.png' % (yaw, pitch)))
pose(0, 0)


def miss(k):
    az, el, sx, sy = k
    return [e for yaw, pitch, x, y, v in O for px, py in [project(az, el, yaw, pitch)] for e in (sx * px - x, sy * py - y)]


best = min((least_squares(miss, (a, e, 370, 370), bounds=([-180, 0, 200, 200], [180, 89, 700, 700])) for a in (-40, 0, 40) for e in (20, 40)), key=lambda f: f.cost)
az, el, sx, sy = best.x
print('sun at %.1f deg left of the body, %.1f deg up; picture scale %.0f x %.0f px' % (az, el, sx, sy))
for (yaw, pitch, x, y, v), a, b in zip(O, miss(best.x)[::2], miss(best.x)[1::2]):
    print('head %+5.0f left %+4.0f up: disc at %+5.0f %+5.0f px (strength %3.0f), off the fit by %5.1f px = %.1f deg' % (
        yaw, pitch, x, y, v, math.hypot(a, b), math.degrees(math.hypot(a, b) / sx)))
