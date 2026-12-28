import csv,sys,numpy as np
R=list(csv.DictReader(open(sys.argv[1]))); print(list(R[0].keys())); g=lambda *k: np.array([[float(r[x]) for x in k] for r in R]); ms=g('ms')[:,0]; e=g('eyex','eyey','eyez'); c=g('carx','cary','carz'); cam=g('camx','camy','camz')
d2=lambda X:np.r_[0,np.linalg.norm(np.diff(X,2,axis=0),axis=1),0]*100
E,C,K=d2(e),d2(c),d2(cam); sp=np.r_[0,np.linalg.norm(np.diff(c,axis=0),axis=1)]*100
for a in range(0,len(ms),100): s=slice(a,a+100); print('%5.1f s  speed %4.0f km/h  eye %.2f (%.1f)  car read %.2f (%.1f)  camera %.2f (%.1f)  car steps standing still %d  arm %.2f m'%((ms[a]-ms[0])/1000,np.linalg.norm(c[min(a+99,len(c)-1)]-c[a])/(ms[min(a+99,len(ms)-1)]-ms[a])*3600,*[f(x[s]) for x in (E,C,K) for f in (lambda v:np.sqrt((v**2).mean()),max)],(sp[s]<1e-6).sum(),np.linalg.norm(e[s]-c[s],axis=1).mean()))
i=int(np.argmax(E)); print('worst picture',i); 
for j in range(max(1,i-6),i+7): print('%d dt %.1f | car step %s | cam step %s | eye step %s'%(j,ms[j]-ms[j-1],np.round((c[j]-c[j-1])*100,1),np.round((cam[j]-cam[j-1])*100,1),np.round((e[j]-e[j-1])*100,1)))
