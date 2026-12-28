
import sys,csv,subprocess,numpy as np
S=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'
def run(ms,H):
    r=subprocess.run([S+'glide_lab.exe'],input='\n'.join('%.6f %.9f %.9f %.9f'%(m,*h) for m,h in zip(ms,H))+'\n',capture_output=True,text=True,timeout=20); return np.array([[float(x) for x in l.split()] for l in r.stdout.split('\n') if l])
def say(name,ms,H):
    X=run(ms,H); d=np.linalg.norm(np.diff(X,2,axis=0),axis=1)[200:]*100; b=np.linalg.norm(H-X,axis=1)[200:]*100
    print('%-34s shake %.2f (most %.2f)  behind him: mean %.1f, most %.1f cm'%(name,np.sqrt((d**2).mean()),d.max(),b.mean(),b.max()))
rng=np.random.default_rng(1)
for fps in (45,60,72,80,90,120,144,166):
  for jit in (0,.15):
    for ph in (3.,17.):
        dt=np.full(1600,1000/fps)*(1+jit*rng.uniform(-1,1,1600)); ms=np.cumsum(dt); H=np.zeros((1600,3)); H[:,0]=np.floor((ms+ph)*30/1000)*.148
        say('%d fps, %s, phase %d'%(fps,'uneven' if jit else 'even',ph),ms,H)
for f in ('ct_walk.csv','w24_off.csv','w24_on.csv','n24_off.csv'):
    R=list(csv.DictReader(open(S+f))); g=lambda *k: np.array([[float(r[x]) for x in k] for r in R]); say('recorded '+f,g('ms')[:,0],g('carx','cary','carz'))
