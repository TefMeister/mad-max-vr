import time,os
S='SCRATCH/'
src=open(S+'sweep.py').read(); src=src[:src.index("out=sys.argv[1]")]; import sys; exec(src)
F='D:/SteamLibrary/steamapps/common/Mad Max/madmax_vr_fp.txt'; keep=open(F).read(); base=keep if keep.endswith('\n') else keep+'\n'; T=[]
def grab(n):
    im,q=shot(); w,h=im.size; im=im.resize((640,int(h*640/w)),Image.LANCZOS); ImageDraw.Draw(im).text((3,1),n,fill=(255,255,0)); T.append(im)
try:
    for i,p in ((1,0),(2,-30)):
        pose(0,p); time.sleep(3); open(F,'w').write(base+'sun_probe %d\n'%i); time.sleep(3); grab('probe %d, pitch %d'%(i,p))
finally: open(F,'w').write(keep)
Z=Image.new('RGB',(1280,T[0].height))
for i,im in enumerate(T): Z.paste(im,(i*640,0))
Z.save(S+'twoprobes.jpg',quality=90)
