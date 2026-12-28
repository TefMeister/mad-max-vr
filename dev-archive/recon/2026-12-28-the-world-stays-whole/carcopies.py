"""carcopies.py OUT.json seconds throttle steer : every 4x4 of the car inside CCar, or one or two pointers behind it, timed while driving. Read only (drives)."""
import sys, os, struct, json, time
A=sys.argv[1:]; S=os.path.dirname(os.path.abspath(__file__)); src=open(S+'/owner3.py').read(); exec(src[:src.index("if __name__")]); np.seterr(all='ignore')
CAR=u64(E+0x17ff3b0); print('CCar %x'%CAR,cls(u64(CAR))); sl=np.frombuffer(rb(u64(u64(E+0x17f54a8)+0xe0)+0x90,64),np.float32).astype(float)
def scan(p,n):
    b=None
    while n>=0x80:
        b=rb(p,n)
        if b: break
        n//=2
    if not b: return [],[]
    f=np.frombuffer(b[:len(b)//4*4],np.float32); k=np.arange(0,len(f)-15); m=f[k[:,None]+np.arange(16)].astype(float)
    g=(np.linalg.norm(m[:,12:15]-sl[12:15],axis=1)<1.5)&(np.abs((m[:,8:11]*sl[8:11]).sum(1))>.99)
    v=np.frombuffer(b[:len(b)//8*8],np.uint64); i=np.nonzero((v>0x10000)&(v<0x7FFFFFFF0000)&(v%8==0)&~((v>=E)&(v<E+0x4000000)))[0]
    return [int(x)*4 for x in np.nonzero(g)[0]],[(int(j)*8,int(v[j])) for j in i]
W={}; m0,p0=scan(CAR,0x8000)
for o in m0: W.setdefault(CAR+o,('CCar+%#x'%o,))
seen={CAR}; L=[]
for o,q in p0:
    if q in seen: continue
    seen.add(q); m1,p1=scan(q,0x1000)
    for x in m1: W.setdefault(q+x,('[CCar+%#x]+%#x'%(o,x),cls(u64(q))))
    L+=[(o,o2,q2) for o2,q2 in p1]
for o,o2,q2 in L:
    if q2 in seen: continue
    seen.add(q2)
    for x in scan(q2,0x800)[0]: W.setdefault(q2+x,('[[CCar+%#x]+%#x]+%#x'%(o,o2,x),cls(u64(q2))))
X=u64(u64(E+0x19323b0))+0x160; W.setdefault(X,('ROPE (the smooth one so far)',)); print(len(m0),'copies inside CCar,',len(W),'in all')
import vgamepad as vg
p=vg.VX360Gamepad(); time.sleep(1.2); T,t,l=map(float,A[1:4]); p.right_trigger_float(t); p.left_joystick_float(l,0); p.update(); time.sleep(1.2)
P={k:[] for k in W}; n=0; t0=time.perf_counter()
while time.perf_counter()-t0<T:
    n+=1
    for k in P:
        b=rb(k+48,12); u=time.perf_counter()
        if b and len(b)==12 and (not P[k] or P[k][-1][1]!=b): P[k].append((u,b))
p.right_trigger_float(0); p.left_joystick_float(0,0); p.left_trigger_float(.9); p.update(); time.sleep(1.8); p.reset(); p.update(); print(n,'rounds'); R=[]
for k,v in P.items():
    Y=np.array([np.frombuffer(b,np.float32) for _,b in v],float); d=np.linalg.norm(np.diff(Y,axis=0),axis=1)*100 if len(v)>1 else np.zeros(1); R.append((len(v)/T,float(np.median(d)),float(np.percentile(d,95)),W[k],float(np.linalg.norm(Y[-1]-Y[0])) if len(v) else 0))
R.sort(key=lambda r:-r[0]); json.dump(R,open(A[0],'w'))
for r in R:
    if r[0]>60: print('%4.0f/s step %.1f (95%% %.1f) went %.1f m  %s'%(r[0],r[1],r[2],r[4],r[3]))
from collections import Counter
print('the others, new places a second:',sorted(Counter(round(r[0]) for r in R if r[0]<=60).items(),reverse=True)[:12])
