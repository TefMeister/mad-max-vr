import csv,sys,numpy as np
sys.argv=['x']; exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/glide_lab.py').read().split("rng=")[0])
sh=lambda X: np.sqrt((np.linalg.norm(np.diff(X,2,axis=0),axis=1)[200:]**2).mean())*100
for f in ('w25_on.csv','n25_on.csv','n24_off.csv'):
    R=list(csv.DictReader(open(S+f))); g=lambda *k: np.array([[float(r[x]) for x in k] for r in R]); ms=g('ms')[:,0]; e=g('eyex','eyey','eyez'); c=g('carx','cary','carz'); cam=g('camx','camy','camz'); yaw=g('cam_deg')[:,0]
    X=run(ms,c); X=X+np.median(e-X,axis=0); res=e-X
    turn=np.abs(np.gradient(np.unwrap(np.radians(yaw))))*np.degrees(1); q=np.linalg.norm(np.diff(res,2,axis=0),axis=1)*100
    print(f,'eye as drawn %.2f, glide alone %.2f, the difference between them %.2f cm (per axis x y z: %s); camera turning %.2f deg a picture; difference in the calm third %.2f, in the busiest third %.2f'%(sh(e),sh(X),sh(res),np.round(np.sqrt((np.diff(res,2,axis=0)**2).mean(0))*100,2),turn.mean(),*[np.sqrt((q[m]**2).mean()) for m in (turn[1:-1]<np.quantile(turn,.33),turn[1:-1]>np.quantile(turn,.67))]))
print('one step of a 32-bit number at 6500: %.3f cm'%(np.spacing(np.float32(6587))*100))
