"""ringcheck.py seconds throttle steer : do the rows of three go round, one a picture? And are they the drawn car?"""
import sys, os, time
A=sys.argv[1:]; S=os.path.dirname(os.path.abspath(__file__)); src=open(S+'/owner3.py').read(); exec(src[:src.index("if __name__")].replace("S=os.path.dirname(os.path.abspath(__file__))","S='%s'"%S.replace('\\','/'))); np.seterr(all='ignore')
C=u64(E+0x17ff3b0); W={'[car+770]+30':u64(C+0x770)+0x30,'[car+760]+330':u64(C+0x760)+0x330,'part [[car+640]+1b8]+20':u64(u64(C+0x640)+0x1b8)+0x20,'part [[[car+98]+4b0]+300]+20':u64(u64(u64(C+0x98)+0x4b0)+0x300)+0x20}
rope=u64(u64(C+0x670)+0xc50); print('rope',cls(u64(rope)) if ok(rope) else None,{k:hex(v) for k,v in W.items()}); 
import vgamepad as vg
p=vg.VX360Gamepad(); time.sleep(1.2); T,t,l=map(float,A[:3]); p.right_trigger_float(t); p.left_joystick_float(l,0); p.update(); time.sleep(.9); P={k:[] for k in W}; r=[]; t0=time.perf_counter()
while time.perf_counter()-t0<T:
    for k,a in W.items():
        b=rb(a,192); u=time.perf_counter()
        if b and (not P[k] or P[k][-1][1]!=b): P[k].append((u,b))
    if ok(rope):
        b=rb(rope+0x3d8+48,12)
        if b and (not r or r[-1][1]!=b): r.append((time.perf_counter(),b))
p.right_trigger_float(0); p.left_joystick_float(0,0); p.left_trigger_float(.9); p.update(); time.sleep(1.8); p.reset(); p.update(); print('rope: %.0f new places/s'%(len(r)/T))
for k,v in P.items():
    X=np.array([[np.frombuffer(b,np.float32)[16*j+12:16*j+15] for j in range(3)] for _,b in v],float); ch=[tuple(np.nonzero(np.abs(X[i]-X[i-1]).sum(1)>0)[0]) for i in range(1,len(X))]
    one=[c[0] for c in ch if len(c)==1]; inturn=sum((b-a)%3==1 for a,b in zip(one,one[1:])); st=[np.linalg.norm(X[i][c[0]]-X[i-1][ch[i-2][0]])*100 for i,c in enumerate(ch,1) if i>1 and len(c)==1 and len(ch[i-2])==1]
    print(k,': %.0f writes/s, one slot at a time %d of %d, in turn %d of %d, step from the newest to the next: median %.1f cm, 5%% %.1f, 95%% %.1f'%(len(v)/T,len(one),len(ch),inturn,max(1,len(one)-1),*( (np.median(st),*np.percentile(st,[5,95])) if st else (0,0,0))))
