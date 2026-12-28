"""Head sweep in the OpenXR simulator, left eye, one contact sheet: sweep.py OUT.jpg yaw[,pitch] ...  (+ = left)"""
import json,os,sys,time,math,uuid
from PIL import Image,ImageDraw
D=os.path.join(os.environ['LOCALAPPDATA'],'OpenXR-Simulator')
def put(n,o):
    t=os.path.join(D,n+'.tmp'+uuid.uuid4().hex[:6]); open(t,'w').write(json.dumps(o)); os.replace(t,os.path.join(D,n))
def pose(y,p): put('head_pose_command.json',dict(x=0.0,y=1.7,z=0.0,yaw=math.radians(y),pitch=math.radians(p)))
def shot():
    c=uuid.uuid4().hex; put('screenshot_request.json',dict(capture_id=c,eye='left',layer='all',after_sync=0))
    s=os.path.join(D,'screenshot_status.%s.json'%c); t=time.time()
    while not os.path.exists(s):
        if time.time()-t>5: raise SystemExit('no picture from the simulator')
        time.sleep(.02)
    time.sleep(.05); st=json.load(open(s)); b=os.path.join(D,'screenshot.%s.bmp'%c); im=Image.open(b).convert('RGB'); os.remove(s); os.remove(b)
    e=next(e for e in st['geometry']['eyes'] if e['eye']=='left'); x,y,w,h=map(int,e['viewport']); return im.crop((x,y,x+w,y+h)),st['geometry']['head']['orientation']
DWELL=2.2
LOG='D:/SteamLibrary/steamapps/common/Mad Max/madmax_vr_proxy_log.txt'
def last(k):
    f=open(LOG,'rb'); f.seek(0,2); f.seek(max(0,f.tell()-60000)); L=[l for l in f.read().decode('latin1').splitlines() if k in l]
    return L[-1][:230] if L else '-'
out=sys.argv[1]; T=[]
for a in sys.argv[2:]:
    y,p=(list(map(float,a.split(',')))+[0])[:2]; pose(y,p); time.sleep(DWELL); im,q=shot(); print('%+.0f'%y, last('sideways steer'))
    im=im.resize((560,int(im.height*560/im.width))); d=ImageDraw.Draw(im); d.rectangle((0,0,170,14),fill=(0,0,0)); d.text((4,2),'head %+.0f side %+.0f up'%(y,p),fill=(255,255,0)); T.append(im)
pose(0,0); C=2; h=T[0].height; R=(len(T)+C-1)//C; S=Image.new('RGB',(560*C,h*R))
for i,im in enumerate(T): S.paste(im,((i%C)*560,(i//C)*h))
S.save(out,quality=85); print(out,S.size)
