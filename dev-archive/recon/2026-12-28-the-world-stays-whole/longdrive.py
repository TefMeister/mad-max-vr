"""longdrive.py OUT.csv seconds record_at [steer] : left and right circles near the start; brakes when 170 m out or dropping (it once went off a cliff); changing throttle, the head sweeping and nodding; four pictures; records 1200 pictures."""
import sys, os, time, shutil, math
S=os.path.dirname(os.path.abspath(__file__)); src=open(os.path.join(S,'footrun.py')).read(); exec(src[src.index("import sys"):src.index("out,ly,rx,sw")])
import re; TH=float(sys.argv[5]) if len(sys.argv)>5 else .75
out,secs,at=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); ST=float(sys.argv[4]) if len(sys.argv)>4 else .5
def where():
    with open(G+'madmax_vr_proxy_log.txt','rb') as f: f.seek(-40000,2); return [tuple(map(float,m)) for m in re.findall(r'car at (-?[\d.]+) (-?[\d.]+) (-?[\d.]+),',f.read().decode('latin1'))][-1]
home=where(); lastlook=0; back=0; hist=[]; low=home[1]
if os.path.exists(C): os.remove(C)
open(F,'w').write(keep+'car_trace 0\n'); p=vg.VX360Gamepad(); time.sleep(1.5); t0=time.time(); on=False; ims=[]; print('start',time.strftime('%H:%M:%S'))
try:
    while (t:=time.time()-t0)<secs:
        if t-lastlook>.5:
            lastlook=t; x=where(); far=math.hypot(x[0]-home[0],x[2]-home[2])
            if far>170 or x[1]<low-4: print('guard: braked, %.0f m out, %.1f m high (was %.1f)'%(far,x[1],low)); break
            low=x[1]; hist.append((t,x))
            old=[q for q in hist if t-q[0]>=2]
            if t>back+3 and old and math.hypot(x[0]-old[-1][1][0],x[2]-old[-1][1][2])<1.5: back=t+1.8; print('stuck at %.0f s: backing up'%t)
        if t<back:
            p.right_trigger_float(0); p.left_trigger_float(1); p.left_joystick_float(-ST,0); p.update(); pose(80*math.sin(t*.8),8*math.sin(t*1.3)); time.sleep(.004); continue
        p.left_trigger_float(0)
        p.right_trigger_float(TH+.2*math.sin(t*.9)); p.left_joystick_float(ST*(1 if int(t/12)%2==0 else -1),0); p.update()
        pose(80*math.sin(t*.8),8*math.sin(t*1.3))
        if not on and t>at: open(F,'w').write(keep+'car_trace 1\n'); on=True; print('recording from',time.strftime('%H:%M:%S'))
        if len(ims)<6 and t>4+len(ims)*3.2: im,q=shot(); ims.append((time.strftime('%H:%M:%S'),80*math.sin(t*.8),im))
        time.sleep(.004)
finally:
    p.reset(); p.left_trigger_float(.9); p.update(); time.sleep(2.2); p.reset(); p.update(); pose(0,0,True); open(F,'w').write(keep); print('stop',time.strftime('%H:%M:%S'))
O=None
for i,(s,y,im) in enumerate(ims):
    im=im.resize((560,int(im.height*560/im.width))); d=ImageDraw.Draw(im); d.rectangle((0,0,210,14),fill=(0,0,0)); d.text((4,2),'driving %s head %+.0f'%(s,y),fill=(255,255,0))
    if O is None: O=Image.new('RGB',(1120,im.height*3))
    O.paste(im,((i%2)*560,(i//2)*im.height))
O.save(S+'/ld.jpg',quality=85)
if os.path.exists(C): shutil.move(C,out); print(out)
