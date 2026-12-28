"""Walk Max with a pretend Xbox pad at several head turns and compare where he went with where the body faces.
walk.py yaw ... : per head yaw (+ = left): 2.5 s settle, 2 s left stick forward; world heading walked vs body heading."""
import sys,time,re,math,json
sys.argv[0]='walk'; SP=sys.path[0]
import importlib.util
import vgamepad as vg
src=open(SP+'/head_sweep.py').read().split("T=[]")[0].replace('out=sys.argv[1];','')
exec(src)
LINE=re.compile(r'head world (-?[\d.]+) (-?[\d.]+) (-?[\d.]+)'); BODY=re.compile(r'camera (-?[\d.]+), body (-?[\d.]+), head (-?[\d.]+) right, off by (-?[\d.]+)')
def head():
    m=LINE.search(last2('head world')); return tuple(map(float,m.groups())) if m else None
def last2(k):
    f=open(LOG,'rb'); f.seek(0,2); f.seek(max(0,f.tell()-60000)); L=[l for l in f.read().decode('latin1').splitlines() if k in l]; return L[-1] if L else ''
wrap=lambda a:(a+180)%360-180
p=vg.VX360Gamepad(); time.sleep(1.5)
for a in map(float,sys.argv[1:]):
    pose(a,0); time.sleep(2.5); h0=head(); b=BODY.search(last2('sideways steer'))
    p.left_joystick_float(0,1.0); p.update(); time.sleep(2.2); mid=BODY.search(last2('sideways steer')); p.left_joystick_float(0,0); p.update(); time.sleep(1.2); h1=head()
    if not(h0 and h1 and b): print(a,'no reading',h0,h1); continue
    dx,dz=h1[0]-h0[0],h1[2]-h0[2]; d=math.hypot(dx,dz); w=-math.degrees(math.atan2(dx,dz))
    print('head %+4.0f left | body %7.1f camera %7.1f | walked %.1f m, heading %7.1f, off the body by %+.1f | while walking off by %s'%(a,float(b[2]),float(b[1]),d,w,wrap(w-float(b[2])),mid and mid[4]))
pose(0,0)
