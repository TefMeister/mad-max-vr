"""corr.py <pid> <cand.npz> <log> : tilt the camera through several positions, read the mod's chase pitch and every
candidate each time, and print the candidates that follow the pitch (as angle in rad/deg, sin, or linearly)."""
import sys, time, subprocess, re, math
import numpy as np
from memscan import openp, readb

pid, cand, log = sys.argv[1], sys.argv[2], sys.argv[3]
MOM = sys.argv[4]
h = openp(pid); z = np.load(cand); A = z["a"]

def readall():
    out = np.full(len(A), np.nan)
    for k, ad in enumerate(A):
        b = readb(h, int(ad), 4)
        if b and len(b) == 4: out[k] = np.frombuffer(b, np.float32)[0]
    return out

def pitch():
    time.sleep(1.3)
    with open(log, "rb") as f:
        f.seek(-20000, 2); t = f.read().decode("latin1")
    m = re.findall(r"chase pitch ([-0-9.]+) deg", t)
    return float(m[-1])

P, R = [], []
for dy in [0, -80, -80, 60, 120, -40, -100, 70]:
    if dy: subprocess.run([sys.executable, MOM, "turn", "Mad Max", "0,%d" % dy], capture_output=True)
    p = pitch(); P.append(p); R.append(readall()); print("pitch", p, flush=True)
P = np.array(P); R = np.array(R)
res = []
for k in range(len(A)):
    v = R[:, k]
    if not np.all(np.isfinite(v)) or np.ptp(v) == 0: continue
    c = np.corrcoef(P, v)[0, 1]
    res.append((abs(c), c, k))
res.sort(reverse=True)
for ac, c, k in res[:40]:
    print("%x corr %+.4f values %s" % (A[k], c, " ".join("%.4g" % x for x in R[:, k])))
