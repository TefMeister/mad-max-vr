"""ground.py OUT : pictures at five tilts and two turns, plus the measured height of the eye over the sand (straight from the copied depth)"""
import time,sys
S='SCRATCH/'
out=sys.argv[1]
src=open(S+'sweep.py').read(); src=src[:src.index("out=sys.argv[1]")]; exec(src)
F='D:/SteamLibrary/steamapps/common/Mad Max/madmax_vr_fp.txt'; keep=open(F).read(); base=keep if keep.endswith('\n') else keep+'\n'; T=[]
try:
    for i,(y,p) in enumerate(((0,0),(0,-30),(0,-60),(60,-20),(-60,-20),(0,20))):
        pose(y,p); time.sleep(2.2)
        if i<3: open(F,'w').write(base+'sun_probe %d\n'%(20+i)); time.sleep(1.8)
        im,q=shot(); w,h=im.size; im=im.resize((640,int(h*640/w)),Image.LANCZOS); ImageDraw.Draw(im).text((3,1),'yaw %d pitch %d'%(y,p),fill=(255,255,0)); T.append(im)
finally: open(F,'w').write(keep); pose(0,0)
h=T[0].height; Z=Image.new('RGB',(1920,h*2))
for i,im in enumerate(T): Z.paste(im,((i%3)*640,(i//3)*h))
Z.save(S+out,quality=92)
