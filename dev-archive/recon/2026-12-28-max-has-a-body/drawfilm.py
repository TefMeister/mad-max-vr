"""drawfilm.py OUT FROM TO N [up|down] : raises the shotgun N times (LB) and takes one picture a little later each time, FROM..TO seconds after the press (or after the release)."""
import sys, time
S='SCRATCH/'
src=open(S+'sweep.py').read(); exec(src[:src.index("out=sys.argv[1]")])
import vgamepad as vg
LB=vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_SHOULDER; p=vg.VX360Gamepad(); time.sleep(1.0); pose(0,-22); time.sleep(.8)
a,b,n=float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]); down=len(sys.argv)>5 and sys.argv[5]=='down'; P=[]
for i in range(n):
    t=a+(b-a)*i/max(1,n-1); p.press_button(LB); p.update(); t0=time.time()
    if down: time.sleep(1.1); p.reset(); p.update(); t0=time.time()
    while time.time()-t0<t: time.sleep(.002)
    try: im,q=shot()
    except (SystemExit,OSError): im=None
    p.reset(); p.update(); time.sleep(1.25 if not down else 1.0)
    if im is None: continue
    w,h=im.size; im=im.crop((int(.30*w),int(.42*h),w,h)); im=im.resize((480,int(im.height*480/im.width))); ImageDraw.Draw(im).text((3,1),'%.2f s'%t,fill=(255,0,0)); P.append((t,im))
P.sort(key=lambda x:x[0]); h=P[0][1].height; Z=Image.new('RGB',(1920,h*((len(P)+3)//4)))
for i,(t,im) in enumerate(P): Z.paste(im,(i%4*480,i//4*h))
Z.save(S+sys.argv[1]+'.jpg',quality=88); pose(0,0); print(Z.size)
