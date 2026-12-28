"""Try cures on a recorded walk: smoothlab.py CSV. shake = rms of second differences, cm per picture; lag = distance behind Max's own place."""
import sys, csv, numpy as np
R=list(csv.DictReader(open(sys.argv[1]))); g=lambda *k: np.array([[float(r[x]) for x in k] for r in R])
ms=g('ms')[:,0]; cam=g('camx','camy','camz'); H=g('carx','cary','carz'); yaw=np.radians(g('cam_deg')[:,0]); n=len(ms); TICK=1000/30
sh=lambda X:(np.sqrt((np.linalg.norm(np.diff(X,2,axis=0),axis=1)**2).mean())*100, np.linalg.norm(np.diff(X,2,axis=0),axis=1).max()*100)
new=[0]+[i for i in range(1,n) if not np.array_equal(H[i],H[i-1])]; d=np.diff(ms[new]); print('ticks ms: median %.2f, 5%% %.1f, 95%% %.1f; mean %.3f'%(np.median(d),*np.percentile(d,[5,95]),d.mean()))
def lerp(pll):
    out=np.zeros_like(H); a=b=H[0]; t=ms[0]; last=0
    for i in range(n):
        if i and not np.array_equal(H[i],H[i-1]):
            a,b=out[i-1] if pll==2 else b,H[i]
            pred=t+TICK*max(1,round((ms[i]-t)/TICK)); t=ms[i] if pll==0 or abs(ms[i]-pred)>12 else pred+0.1*(ms[i]-3-pred)
        out[i]=a+(b-a)*np.clip((ms[i]-t)/TICK,0,1)
    return out
c,s=np.cos(yaw),np.sin(yaw)
def rot(V,k): return np.c_[V[:,0]*c-k*V[:,2]*s, V[:,1], k*V[:,0]*s+V[:,2]*c]
k=min((1,-1),key=lambda k: np.std(rot(H-cam,k),axis=0).sum()); print('spread of the arm in the camera frame, m:',np.std(rot(H-cam,k),axis=0).round(3),'mean',rot(H-cam,k).mean(0).round(2))
def arm(P,tau,poles):
    A=rot(P-cam,k); S=[A[0].copy() for _ in range(poles)]; o=np.zeros_like(A)
    for i in range(n):
        dt=ms[i]-ms[i-1] if i else 0; q=1-np.exp(-dt/tau); x=A[i]
        for j in range(poles): S[j]=S[j]+q*(x-S[j]); x=S[j]
        o[i]=x
    B=np.c_[o[:,0]*c+k*o[:,2]*s, o[:,1], -k*o[:,0]*s+o[:,2]*c]; return cam+B
def say(name,X): r=sh(X[200:]); e=np.linalg.norm(X-H,axis=1)[200:]*100; print('%-46s shake %5.2f (most %5.2f)   away from Max: mean %4.1f, most %4.1f cm'%(name,*r,e.mean(),e.max()))
say("the game's own camera",cam); say('now: his place as read',H); L0,L1=lerp(0),lerp(1); say('glide between ticks',L0); say('glide, steady clock',L1)
for tau,p in ((150,1),(150,2),(80,2),(300,1)): say('arm smoothed %d ms x%d'%(tau,p),arm(H,tau,p))
for tau,p in ((50,1),(100,1),(50,2),(80,2)): say('glide, steady clock + arm %d ms x%d'%(tau,p),arm(L1,tau,p))
def capped(P,tau,cap):
    A=rot(P-cam,k); S=A[0].copy(); o=np.zeros_like(A)
    for i in range(n):
        q=1-np.exp(-(ms[i]-ms[i-1] if i else 0)/tau); S=S+q*(A[i]-S); e=S-A[i]; m=np.linalg.norm(e)
        if m>cap: S=A[i]+e*cap/m
        o[i]=S
    return cam+np.c_[o[:,0]*c+k*o[:,2]*s, o[:,1], -k*o[:,0]*s+o[:,2]*c]
print('-- capped at 15 cm from the glide')
for tau in (50,100,150): X=capped(L1,tau,.15); say('glide + arm %d ms, capped'%tau,X); print('      from the glide: most %.1f cm'%(np.linalg.norm(X-L1,axis=1)[200:].max()*100))
cam=cam.copy(); d=(H-cam); u=(ms-ms[600])/150; f=np.clip(u,0,1)*np.clip((900-(ms-ms[600]))/300,0,1); cam+=d*(f*.6)[:,None]*[1,0,1]
print('-- the same walk, the game camera shoved 2 m in by a wall in 0.15 s and let out again')
for tau in (50,100): X=capped(L1,tau,.15); say('glide + arm %d ms, capped'%tau,X)
say('arm 80 ms x2, no cap',arm(H,80,2))
