"""walkto.py X Z [stop_m] : walk Max to a place, steering by the mod's own log (head straight). Stops when near, or when he gets no closer."""
import sys, os, time, math, re, csv, numpy as np, vgamepad as vg
S=os.path.dirname(os.path.abspath(__file__)); L='D:/SteamLibrary/steamapps/common/Mad Max/madmax_vr_proxy_log.txt'
R=list(csv.DictReader(open(S+'/w25_on.csv'))); a,b=R[300],R[900]          # which way does "stick forward" go for a camera heading?
mv=math.degrees(math.atan2(float(b['carx'])-float(a['carx']),float(b['carz'])-float(a['carz']))); cam=float(np.median([float(r['cam_deg']) for r in R[300:900]]))
wrap=lambda d:(d+180)%360-180
k=wrap(mv-cam); k2=wrap(mv+cam); print('moved %.1f, camera %.1f: difference %.1f, sum %.1f'%(mv,cam,k,k2))
def last():
    with open(L,'rb') as f: f.seek(-60000,2); t=f.read().decode('latin1')
    p=re.findall(r'head world (-?[\d.]+) (-?[\d.]+) (-?[\d.]+)',t); y=re.findall(r'sideways steer: camera (-?[\d.]+)',t); return float(p[-1][0]),float(p[-1][2]),float(y[-1])
X,Z=float(sys.argv[1]),float(sys.argv[2]); stop=float(sys.argv[3]) if len(sys.argv)>3 else 3.0
same=min(abs(k),abs(wrap(k-180)))<min(abs(k2),abs(wrap(k2-180))); off=k if same else k2
p=vg.VX360Gamepad(); time.sleep(1.2); t0=time.time(); best=1e9; tb=t0
try:
    while time.time()-t0<40:
        x,z,c=last(); d=math.hypot(X-x,Z-z)
        if d<stop: print('there: %.1f m'%d); break
        if d<best-.3: best,tb=d,time.time()
        if time.time()-tb>7: print('no closer than %.1f m, now %.1f'%(best,d)); break
        want=math.degrees(math.atan2(X-x,Z-z)); fwd=(c if same else -c)+off; r=math.radians(wrap(want-fwd)); s=1.0 if d>8 else .55
        p.left_joystick_float(s*math.sin(r)*(1 if same else -1),s*math.cos(r)); p.update(); print('%.1f m, stick %.0f deg'%(d,math.degrees(r)),end='; '); time.sleep(.5)
finally: p.reset(); p.update()
