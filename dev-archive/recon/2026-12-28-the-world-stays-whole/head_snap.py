"""Quick head snap: from 0 straight to YAW, pictures at a few moments after it: snap.py OUT.jpg yaw t t t ..."""
import sys,time
src=open(sys.path[0]+'/head_sweep.py').read().split("T=[]")[0].replace('out=sys.argv[1];','')
exec(src)
out,yaw,ts=sys.argv[1],float(sys.argv[2]),list(map(float,sys.argv[3:])); T=[]
for t in ts:
    pose(0,0); time.sleep(2.5); t0=time.time(); pose(yaw,0); time.sleep(max(0,t-(time.time()-t0))); im,q=shot(); real=time.time()-t0
    im=im.resize((560,int(im.height*560/im.width))); d=ImageDraw.Draw(im); d.rectangle((0,0,230,14),fill=(0,0,0)); d.text((4,2),'snap to %+.0f, %.2f s after'%(yaw,real),fill=(255,255,0)); T.append(im)
pose(0,0); h=T[0].height; R=(len(T)+1)//2; Sh=Image.new('RGB',(1120,h*R))
for i,im in enumerate(T): Sh.paste(im,((i%2)*560,(i//2)*h))
Sh.save(out,quality=85); print(out)
