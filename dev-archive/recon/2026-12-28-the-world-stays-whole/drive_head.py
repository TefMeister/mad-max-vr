"""Drive while the head turns: drive_head.py OUT.jpg throttle steer yaw[:seconds] ...  (+ yaw = left). One picture at the end of each leg."""
import sys, os, time
S=os.path.dirname(os.path.abspath(__file__)); src=open(os.path.join(S,'sweep.py')).read(); exec(src[:src.index("out=sys.argv[1]")])
import vgamepad as vg
p=vg.VX360Gamepad(); time.sleep(1.2); A=sys.argv; T=[]
try:
    p.right_trigger_float(float(A[2])); p.left_joystick_float(float(A[3]),0); p.update()
    for a in A[4:]:
        y,_,s=a.partition(':'); pose(float(y),0); time.sleep(float(s or 1.2)); im,q=shot(); T.append((float(y),time.strftime('%H:%M:%S'),im))
finally:
    p.right_trigger_float(0); p.left_joystick_float(0,0); p.left_trigger_float(.9); p.update(); time.sleep(1.5); p.reset(); p.update(); pose(0,0); time.sleep(.5)
L=[]
for y,t,im in T:
    im=im.resize((560,int(im.height*560/im.width))); d=ImageDraw.Draw(im); d.rectangle((0,0,200,14),fill=(0,0,0)); d.text((4,2),'driving, head %+.0f  %s'%(y,t),fill=(255,255,0)); L.append(im)
h=L[0].height; R=(len(L)+1)//2; O=Image.new('RGB',(1120,h*R))
for i,im in enumerate(L): O.paste(im,((i%2)*560,(i//2)*h))
O.save(A[1],quality=85); print(A[1],O.size)
