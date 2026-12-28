"""In the car: throttle for a while with the right stick held to one side; pictures on the way. drive_look.py OUT.jpg rx ry throttle lx"""
import sys,time,vgamepad as vg
A=sys.argv[:]; sys.argv=['x','none']
exec(open(__file__.replace('drive_look.py','sweep.py')).read().split("out=sys.argv[1]")[0])
rx,ry,th,lx=map(float,A[2:6]); pose(0,0); p=vg.VX360Gamepad(); time.sleep(1.2); T=[]
def snap(n):
    im,q=shot(); im=im.resize((560,int(im.height*560/im.width))); d=ImageDraw.Draw(im); d.rectangle((0,0,230,14),fill=(0,0,0)); d.text((4,2),n,fill=(255,255,0)); T.append(im)
snap('before'); p.right_trigger_float(th); p.left_joystick_float(lx,0); p.update(); time.sleep(1.5); snap('throttle only')
p.right_joystick_float(rx,ry); p.update()
for t in (0.6,1.2,1.8): time.sleep(.55); snap('stick %.0f %.0f for %.1f s'%(rx,ry,t))
p.right_joystick_float(0,0); p.right_trigger_float(0); p.left_trigger_float(1); p.update(); time.sleep(1.6); snap('let go, braking'); p.reset(); p.update(); time.sleep(.3)
h=T[0].height; S=Image.new('RGB',(1120,h*3))
for i,im in enumerate(T): S.paste(im,((i%2)*560,(i//2)*h))
S.save(A[1],quality=85); print(A[1],S.size)
