"""binofilm.py OUT N : N times binoculars up and away; after "away" pictures as fast as they come, keeps the first six that show the world again."""
import sys, time
S='SCRATCH/'
src=open(S+'sweep.py').read(); exec(src[:src.index("out=sys.argv[1]")])
import vgamepad as vg
BTN=vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_DOWN; p=vg.VX360Gamepad(); time.sleep(1.0); pose(0,-22); time.sleep(.8); R=[]
def world(im):
    w,h=im.size; c=im.convert('L').resize((32,18)); return c.getpixel((0,9))>60 or c.getpixel((0,2))>60      # the binocular view has black corners
for k in range(int(sys.argv[2])):
    p.press_button(BTN); p.update(); time.sleep(.3); p.reset(); p.update(); time.sleep(1.4)
    p.press_button(BTN); p.update(); t0=time.time(); row=[]; released=False
    while time.time()-t0<1.3 and len(row)<6:
        if not released and time.time()-t0>.25: p.reset(); p.update(); released=True
        try: im,q=shot()
        except (SystemExit,OSError): continue
        if world(im): row.append((time.time()-t0,im))
    p.reset(); p.update(); time.sleep(1.1); R.append(row)
WID=320; Z=None
for r,row in enumerate(R):
    for i,(t,im) in enumerate(row):
        w,h=im.size; im=im.crop((int(.35*w),int(.45*h),w,h)); im=im.resize((WID,int(im.height*WID/im.width))); ImageDraw.Draw(im).text((3,1),'%.2f'%t,fill=(255,0,0))
        if Z is None: Z=Image.new('RGB',(WID*6,im.height*len(R)))
        Z.paste(im,(i*WID,r*im.height))
Z.save(S+sys.argv[1]+'.jpg',quality=88); pose(0,0); print(Z.size,[len(r) for r in R])
