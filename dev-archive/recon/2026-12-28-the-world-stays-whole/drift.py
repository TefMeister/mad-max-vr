import sys,csv,numpy as np
for f in sys.argv[1:]:
    R=list(csv.DictReader(open(f))); g=lambda *k: np.array([[float(r[x]) for x in k] for r in R]); e=g('eyex','eyey','eyez'); h=g('carx','cary','carz'); c=g('camx','camy','camz'); o=e-h
    m=np.median(o,axis=0); d=np.linalg.norm(o-m,axis=1)*100; s=np.linalg.norm(np.diff(e,axis=0),axis=1)*100
    print(f.split('/')[-1],'eye above his feet %.2f m; strays from its spot: typical %.1f cm, 95%% %.1f, most %.1f; largest step in one picture %.1f cm; camera moved over %.1f m'%(m[1],np.median(d),np.percentile(d,95),d.max(),s.max(),np.linalg.norm(c.max(0)-c.min(0))))
