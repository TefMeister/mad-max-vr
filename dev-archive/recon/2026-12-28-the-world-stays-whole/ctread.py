"""ctread.py CSV: the car trace in numbers. Second differences (cm) per game picture, writes per picture, same-picture changes."""
import sys, csv, numpy as np
R=list(csv.DictReader(open(sys.argv[1]))); g=lambda *k: np.array([[float(r[x]) for x in k] for r in R])
ms=g('ms')[:,0]; fr=g('frame')[:,0].astype(int); cam=g('camx','camy','camz'); car=g('carx','cary','carz'); eye=g('eyex','eyey','eyez'); A=g('cam_deg','nose_deg','turn_deg')
u,first,cnt=np.unique(fr,return_index=True,return_counts=True); last=np.r_[first[1:],len(fr)]-1
print(len(R),'writes,',len(u),'pictures,',round(ms[-1]),'ms: %.0f pictures/s; writes per picture'%(len(u)/ms[-1]*1e3),dict(zip(*np.unique(cnt,return_counts=True))))
for n,X in (('camera',cam),('car',car),('eye',eye)):
    ins=np.linalg.norm(X[last]-X[first],axis=1)*100; st=np.linalg.norm(np.diff(X[last],axis=0),axis=1)*100; d2=np.linalg.norm(np.diff(X[last],2,axis=0),axis=1)*100
    print('%-6s changes inside one picture: %3d of %d (largest %.1f cm); step/picture median %.1f, 5%% %.1f, 95%% %.1f; standing still %d; shake rms %.2f'%(n,(ins>.01).sum(),len(u),ins.max(),np.median(st),*np.percentile(st,[5,95]),(st<.01).sum(),np.sqrt((d2**2).mean())))
rel=(cam-car)[last]; h=np.radians(A[last,0]); print('camera minus car, shake rms cm: %.2f'%(100*np.sqrt((np.linalg.norm(np.diff(rel,2,axis=0),axis=1)**2).mean())))
w=lambda a:(a+180)%360-180
for n,i in (('camera heading',0),('nose heading',1),('picture heading',None)):
    a=A[last,0]+A[last,2] if i is None else A[last,i]; print('%-16s shake rms %.3f deg'%(n,np.sqrt((w(np.diff(w(np.diff(a))))**2).mean())))
dt=np.diff(ms[first]); print('time between pictures ms: median %.1f, 5%% %.1f, 95%% %.1f'%(np.median(dt),*np.percentile(dt,[5,95])))
v=np.linalg.norm(np.diff(cam[last],axis=0),axis=1)*100; print('first 24 camera steps cm:',np.round(v[200:224],1)); v=np.linalg.norm(np.diff(car[last],axis=0),axis=1)*100; print('first 24 car steps cm   :',np.round(v[200:224],1)); print('their times ms          :',np.round(dt[200:224],1))
