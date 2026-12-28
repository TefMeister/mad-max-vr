"""incar.py : six looks around in the chase view, then the head turning steadily, full-size pictures of the turn kept."""
import time
S='SCRATCH/'
src=open(S+'sweep.py').read(); exec(src[:src.index("out=sys.argv[1]")])
P=[]
for y,pt in ((0,-8),(0,-30),(40,-15),(-40,-15),(90,-15),(-90,-15)):
    pose(y,pt); time.sleep(1.1); im,q=shot(); im=im.resize((640,int(im.height*640/im.width))); ImageDraw.Draw(im).text((3,1),'yaw %d pitch %d'%(y,pt),fill=(255,255,0)); P.append(im)
pose(-30,-12); time.sleep(1); t0=time.time(); k=0; T=[]
while time.time()-t0<4:
    y=-30+15*(time.time()-t0)
    try: pose(y,-12)
    except PermissionError: pass
    if time.time()-t0>.8*(k+1) and k<3:
        try: im,q=shot(); T.append((y,im)); k+=1
        except (SystemExit,OSError): pass
    time.sleep(.008)
for i,(y,im) in enumerate(T): im.save(S+'turn%d.jpg'%i,quality=92); im=im.resize((640,int(im.height*640/im.width))); ImageDraw.Draw(im).text((3,1),'turning, yaw %.0f'%y,fill=(255,255,0)); P.append(im)
h=P[0].height; Z=Image.new('RGB',(1920,h*((len(P)+2)//3)))
for i,im in enumerate(P): Z.paste(im,(i%3*640,i//3*h))
Z.save(S+'incar.jpg',quality=88); pose(0,0); print(Z.size,len(T))
