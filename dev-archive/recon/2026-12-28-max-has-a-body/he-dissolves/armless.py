"""armless.py SECS : head whips between +60 and -60 every 2.5 s; every picture: is there an arm where the arms were? Keeps the ones without."""
import time,sys
S='SCRATCH/'
src=open(S+'sweep.py').read(); src=src[:src.index("out=sys.argv[1]")]; exec(src)
def tryp(y,p):
    for _ in range(20):
        try: pose(y,p); return
        except PermissionError: time.sleep(.01)
def skin(im):   # reddish skin share in the right lower half, where his bare right arm lies
    im=im.resize((320,180)); px=im.crop((200,90,320,180)).getdata()
    return sum(1 for r,g,b in px if r>g*1.45 and r>b*1.7 and r>60)/len(px)
bad=[]; n=0; vals=[]; side=60; t0=time.time(); last=-9
while time.time()-t0<float(sys.argv[1]):
    if time.time()-last>2.5: side=-side; tryp(side,-20); last=time.time()
    try: im,q=shot()
    except (SystemExit,PermissionError,OSError): continue
    v=skin(im); n+=1; vals.append((v,time.time()-last,side))
    if v<0.03: bad.append((im.resize((480,270)),time.time()-last,side,time.strftime('%H:%M:%S')))
tryp(0,0); vals.sort(); print('pictures',n,'without arms',len(bad),'least',[('%.3f'%a,'%.2f s'%b,c) for a,b,c in vals[:4]],'middle %.3f'%vals[n//2][0])
for i,b in enumerate(bad[:8]): print('  gone: %.2f s after a turn to %d at %s'%b[1:])
if bad:
    Z=Image.new('RGB',(1920,270*((min(len(bad),8)+3)//4)))
    for i,b in enumerate(bad[:8]): Z.paste(b[0],((i%4)*480,(i//4)*270))
    Z.save(S+'armless.jpg',quality=85)
