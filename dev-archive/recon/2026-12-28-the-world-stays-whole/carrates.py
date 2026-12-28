"""Which copies of the car move smoothly: carrates.py IN.json SECONDS throttle steer. Groups the chains by the address they end at, reads each while driving."""
import sys, os, json, struct, time
from collections import defaultdict
A=sys.argv[1:]; sys.argv=['x','none','none']
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'carscan.py')).read(); exec(src[:src.index("h = M.openp(pid())")]); h=M.openp(pid()); E=0x140000000
def u64(a):
    b=M.readb(h,a,8); return struct.unpack('<Q',b)[0] if b and len(b)==8 else 0
G=defaultdict(list)
for c in json.load(open(A[0])):
    s,a,b=c; p=u64(E+s); p=p if a is None else (u64(p+a) if 0x10000<p<0x7FFFFFFFFFFF else 0)
    if 0x10000<p<0x7FFFFFFFFFFF: G[p+b].append(tuple(c))
import vgamepad as vg
p=vg.VX360Gamepad(); time.sleep(1.2); T,t,l=map(float,A[1:4]); p.right_trigger_float(t); p.left_joystick_float(l,0); p.update(); time.sleep(1.5)
P={k:[] for k in G}; n=0; t0=time.perf_counter()
while time.perf_counter()-t0<T:
    n+=1
    for k in G:
        m=M.readb(h,k+48,12); u=time.perf_counter()
        if m and len(m)==12 and (not P[k] or P[k][-1][1]!=m): P[k].append((u,m))
p.right_trigger_float(0); p.left_joystick_float(0,0); p.left_trigger_float(.9); p.update(); time.sleep(1.5); p.reset(); p.update()
print(n,'rounds in',T,'s,',len(G),'different places in memory')
for k,v in sorted(P.items(),key=lambda x:-len(x[1])):
    if len(v)<4: print('%4d chains: stands still'%len(G[k]), [tuple(x if x is None else hex(x) for x in c) for c in G[k][:2]]); continue
    X=np.array([np.frombuffer(m,np.float32) for _,m in v],float); tt=np.array([a for a,_ in v]); d=np.linalg.norm(np.diff(X,axis=0),axis=1); dt=np.diff(tt)
    print('%4d chains: %4.0f new places/s, step cm median %.1f 95%% %.1f'%(len(G[k]),len(v)/T,np.median(d)*100,np.percentile(d,95)*100),[tuple(x if x is None else hex(x) for x in c) for c in G[k] if c[1] is not None][:3])
