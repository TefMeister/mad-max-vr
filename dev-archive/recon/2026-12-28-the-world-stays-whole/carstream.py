"""How steady the car's 4x4 reads: carstream.py SECONDS throttle steer. Reads the first route and one other as fast as it can while driving."""
import sys, os, struct, time
A=sys.argv[1:]; sys.argv=['x','none','none']
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'carscan.py')).read(); exec(src[:src.index("h = M.openp(pid())")]); h=M.openp(pid()); E=0x140000000
def u64(a):
    b=M.readb(h,a,8); return struct.unpack('<Q',b)[0] if b and len(b)==8 else 0
def rd(c):
    p=u64(E+c[0]); p=u64(p+c[1]) if 0x10000<p<0x7FFFFFFFFFFF else 0
    m=M.readb(h,p+c[2],64) if 0x10000<p<0x7FFFFFFFFFFF else None
    return np.frombuffer(m,np.float32) if m and len(m)==64 else None
import vgamepad as vg
p=vg.VX360Gamepad(); time.sleep(1.2); T,t,l=map(float,A[:3]); p.right_trigger_float(t); p.left_joystick_float(l,0); p.update(); time.sleep(1.5)
P=[]; bad=0; t0=time.perf_counter()
while time.perf_counter()-t0<T:
    v=rd((0x17f54a8,0xe0,0x90)); n=time.perf_counter()
    if v is None: bad+=1; continue
    R=v[[0,1,2,4,5,6,8,9,10]].reshape(3,3)
    if np.abs(R@R.T-np.eye(3)).max()>.01: bad+=1; continue
    if not P or not np.array_equal(P[-1][1],v[12:15]): P.append((n,v[12:15].copy()))
p.right_trigger_float(0); p.left_joystick_float(0,0); p.left_trigger_float(.9); p.update(); time.sleep(1.5); p.reset(); p.update()
tt=np.array([a for a,_ in P]); X=np.array([b for _,b in P],float); d=np.linalg.norm(np.diff(X,axis=0),axis=1); dt=np.diff(tt)
print(len(P),'places in',T,'s;',bad,'bad reads; change every %.1f ms (5%% %.1f, 95%% %.1f)'%(np.median(dt)*1e3,*np.percentile(dt,[5,95])*1e3))
v=d/dt; print('speed m/s: median %.1f, 5%% %.1f, 95%% %.1f; step cm: median %.1f, 5%% %.1f, 95%% %.1f, largest %.1f'%(np.median(v),*np.percentile(v,[5,95]),np.median(d)*100,*np.percentile(d,[5,95])*100,d.max()*100))
