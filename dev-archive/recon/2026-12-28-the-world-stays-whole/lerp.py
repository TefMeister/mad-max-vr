"""Is the drawn place a mix of two places the car keeps? lerp.py seconds throttle steer"""
import sys, os, struct, json, time
A=sys.argv[1:]; S=os.path.dirname(os.path.abspath(__file__)); src=open(S+'/carcopies.py').read(); exec(src[:src.index("W={}; m0")].replace('A=sys.argv[1:]; S=','S='))
m0,_=scan(CAR,0x8000); ROPE=u64(u64(CAR+0x670)+0xc50)+0x3d8; print('mount',cls(u64(u64(CAR+0x670))),'| copies inside CCar at',[hex(x) for x in m0]); lo,hi=min(m0),max(m0)+64
import vgamepad as vg
p=vg.VX360Gamepad(); time.sleep(1.2); T,t,l=map(float,A[:3]); p.right_trigger_float(t); p.left_joystick_float(l,0); p.update(); time.sleep(1.0); Q=[]; t0=time.perf_counter()
while time.perf_counter()-t0<T:
    r=rb(ROPE,64); c=rb(CAR+lo,hi-lo); r2=rb(ROPE,64); 
    if r and c and r==r2 and (not Q or Q[-1][1]!=r): Q.append((time.perf_counter()-t0,r,c))
p.right_trigger_float(0); p.left_joystick_float(0,0); p.left_trigger_float(.9); p.update(); time.sleep(1.8); p.reset(); p.update()
tt=np.array([q[0] for q in Q]); r=np.array([np.frombuffer(q[1],np.float32) for q in Q],float)[:,12:15]; c={o:np.array([np.frombuffer(q[2][o-lo:o-lo+64],np.float32) for q in Q],float)[:,12:15] for o in m0}; print(len(Q),'pictures')
for o in m0: print(hex(o),'behind the drawn car: median %.1f cm, 5%% %.1f, 95%% %.1f; new place in %d of %d'%(*[f*100 for f in (lambda s:(np.median(s),*np.percentile(s,[5,95])))(((c[o]-r)*((r[-1]-r[0])/np.linalg.norm(r[-1]-r[0]))).sum(1))],(np.abs(np.diff(c[o],axis=0)).sum(1)>0).sum(),len(Q)))
for i,a in enumerate(m0):
    for b in m0[i+1:]:
        D=c[b]-c[a]; L=(D*D).sum(1); k=L>1e-4
        if k.sum()<20: continue
        al=((r-c[a])*D).sum(1)[k]/L[k]; off=np.linalg.norm(r[k]-c[a][k]-al[:,None]*D[k],axis=1)*100
        print('between %#x and %#x: share median %.2f, 5%% %.2f, 95%% %.2f; off the line by %.2f cm (95%% %.2f); apart %.1f cm'%(a,b,np.median(al),*np.percentile(al,[5,95]),np.median(off),np.percentile(off,95),np.median(np.sqrt(L[k]))*100)); print('   ',np.round(al[60:84],2))
np.savez(S+'/lerp.npz',t=tt,r=r,**{hex(o):c[o] for o in m0})
