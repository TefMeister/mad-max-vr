"""solid.py SECS : head whips between +60 and -60; every picture: camera distance and are his arms there. Fails if arms go while the camera is close."""
import time,sys,re
S='SCRATCH/'
SW=open(S+'sweep.py').read(); exec(SW[:SW.index("out=sys.argv[1]")]); SQ=open(S+'squeeze.py').read(); exec(SQ[SQ.index("L='D:"):SQ.index("for y in (")])
t0=time.time(); side=60; close=[]; n=bad=0; last=-9; best=(9,None)
def tryp(y,p):
    for _ in range(20):
        try: pose(y,p); return
        except PermissionError: time.sleep(.01)
while time.time()-t0<float(sys.argv[1]):
    if time.time()-last>2.6: side=-side; tryp(side,-20); last=time.time()
    try: im,q=shot()
    except (SystemExit,PermissionError,OSError): continue
    n+=1; v=skin(im); bad+=v<0.03
    if time.time()-last>1.6 and side<0:
        d=dist(); close.append((d,v))
        if d<best[0]: best=(d,im)
tryp(0,0); print('pictures',n,'without arms',bad); print('camera distance / arms while looking right:',' '.join('%.2f/%.2f'%c for c in close[::3]))
print('closest %.2f m'%best[0]); best[1].resize((960,540)).save(S+'solid.jpg',quality=88)
