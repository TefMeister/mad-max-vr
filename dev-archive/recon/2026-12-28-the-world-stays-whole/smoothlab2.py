"""Glides that never look at the camera: smoothlab2.py CSV ..."""
import sys, csv, numpy as np
TICK=1000/30
def load(f):
    R=list(csv.DictReader(open(f))); g=lambda *k: np.array([[float(r[x]) for x in k] for r in R]); return g('ms')[:,0],g('camx','camy','camz'),g('carx','cary','carz')
def sh(X): d=np.linalg.norm(np.diff(X,2,axis=0),axis=1)*100; return np.sqrt((d[200:]**2).mean()),d[200:].max()
def even(ms,n,lean):
    T=np.zeros_like(ms); a=5.9; T[0]=ms[0]
    for i in range(1,len(ms)):
        dt=ms[i]-ms[i-1]; a+=(dt-a)/n
        T[i]=T[i-1]+a; e=ms[i]-T[i]; T[i]=ms[i] if abs(e)>30 else T[i]+lean*e
    return T
def glide(T,H,lean=.1,tick=TICK):
    out=np.zeros_like(H); a=b=H[0]; t=T[0]; 
    for i in range(len(T)):
        if i and not np.array_equal(H[i],b):
            due=t+tick*max(1,round((T[i]-t)/tick)); t=T[i] if abs(T[i]-due)>14 else due+lean*(T[i]-3-due); a,b=b,H[i]
        out[i]=a+(b-a)*np.clip((T[i]-t)/tick,0,1)
    return out
def glide2(T,H,lean=.05,delay=1.25):
    """the last three ticks kept with their clock times; shown delay ticks behind, so a late tick never runs the glide dry"""
    out=np.zeros_like(H); P=[H[0]]*4; t=T[0]
    for i in range(len(T)):
        if i and not np.array_equal(H[i],P[-1]):
            k=max(1,round((T[i]-t)/TICK)); due=t+TICK*k; t=T[i] if abs(T[i]-due)>14 else due+lean*(T[i]-3-due); P=(P+[P[-1]]*(k-1)+[H[i]])[-4:]
        x=(T[i]-t)/TICK-delay          # 0 = the newest tick, -1 the one before ...
        x=min(0,max(-3,x)); j=int(np.floor(x)); f=x-j; j=min(j,-1) if x<0 else 0
        out[i]=P[-1] if x>=0 else P[3+j]+(P[4+j]-P[3+j])*f
    return out
for f in sys.argv[1:]:
    ms,cam,H=load(f); print(f.split('/')[-1],"| game's camera %.2f (most %.2f) | as read %.2f (%.2f)"%(*sh(cam),*sh(H)))
    for name,X in [('glide, real clock',glide(ms,H))]+[('glide, even clock n=%d lean %.2f'%(n,l),glide(even(ms,n,l),H,.05)) for n,l in ((20,.05),(40,.02))]+[('glide 1.25 behind, even n=%d lean %.2f'%(n,l),glide2(even(ms,n,l),H,.05)) for n,l in ((20,.05),(40,.02),(80,.01))]+[('glide 1.1 behind, even n=40',glide2(even(ms,40,.02),H,.05,1.1)),('glide 1.25, tick lean .02',glide2(even(ms,40,.02),H,.02))]:
        e=np.linalg.norm(X-H,axis=1)[200:]*100; print('   %-38s shake %.2f (most %.2f)  behind him: mean %.1f most %.1f cm'%(name,*sh(X),e.mean(),e.max()))
