"""getin.py OUT : head 95 left, small steps until the game shows its "enter vehicle" prompt, then hold Y; sits 3 s, gets out; pictures of in, seat and exit."""
import sys, time
S='SCRATCH/'
src=open(S+'sweep.py').read(); exec(src[:src.index("out=sys.argv[1]")])
import vgamepad as vg
Y=vg.XUSB_BUTTON.XUSB_GAMEPAD_Y; p=vg.VX360Gamepad(); time.sleep(1.0); T0=time.time(); R=[]
def dark(im):
    w,h=im.size; c=im.convert('L').crop((int(.415*w),int(.905*h),int(.443*w),int(.945*h))); d=list(c.getdata()); return sum(v<45 for v in d)/len(d)
def film(name,sec,n):
    t0=time.time(); row=[]
    for i in range(n):
        while time.time()-t0<sec*(i+1)/(n+.3): time.sleep(.005)
        im,q=shot(); im=im.resize((480,int(im.height*480/im.width))); ImageDraw.Draw(im).text((3,1),'%s %.2f s'%(name,time.time()-t0),fill=(255,255,0)); row.append(im)
    while time.time()-t0<sec: time.sleep(.005)
    R.extend(row[i:i+4] for i in range(0,len(row),4))
pose(95,-10); time.sleep(1.2); found=False
for k in range(14):
    im,q=shot(); d=dark(im); print('%.2f'%d,end=' ')
    if d>.2: found=True; break
    ly,lx=((.6,0),(.6,0),(0,.6),(0,.6),(-.6,0),(0,-.6),(0,-.6),(0,-.6))[k%8]
    p.left_joystick_float(lx,ly); p.update(); time.sleep(.13); p.reset(); p.update(); time.sleep(.9)
print('prompt',found,'%.0f s'%(time.time()-T0)); film('here',.3,4)
p.press_button(Y); p.update(); film('in',1.8,4); p.reset(); p.update(); film('sit',3.4,8)
if found:
    p.press_button(Y); p.update(); film('out',1.6,8); p.reset(); p.update(); film('after',3.6,16)
pose(0,0); h=R[0][0].height; Z=Image.new('RGB',(1920,h*len(R)))
for r,row in enumerate(R):
    for i,im in enumerate(row): Z.paste(im,(i*480,r*h))
Z.save(S+sys.argv[1]+'.jpg',quality=84); print(Z.size)
