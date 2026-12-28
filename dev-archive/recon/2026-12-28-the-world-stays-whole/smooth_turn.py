"""Slow smooth head turn for the jitter recorder: smooth.py SECONDS AMPLITUDE_DEG [period_s]; prints how far the camera lagged."""
import sys,time,math,re
src=open(sys.path[0]+'/head_sweep.py').read().split("T=[]")[0].replace('out=sys.argv[1];','')
exec(src)
sec,amp=float(sys.argv[1]),float(sys.argv[2]); per=float(sys.argv[3]) if len(sys.argv)>3 else 8.0
_put=put
def put(n,o):
    for i in range(20):
        try: return _put(n,o)
        except PermissionError: time.sleep(.001)
t0=time.time(); n=0
while (t:=time.time()-t0)<sec:
    pose(amp*math.sin(2*math.pi*t/per),0); n+=1; time.sleep(max(0,(n/90.0)-(time.time()-t0)))
pose(0,0)
L=open(r'D:/SteamLibrary/steamapps/common/Mad Max/madmax_vr_proxy_log.txt',errors='replace'); L.seek(0,2); L.seek(max(0,L.tell()-900000))
o=[float(m[1]) for l in L if (m:=re.search(r'sideways steer: camera .* off by (-?[\d.]+)',l))][-int(sec):]
print('poses',n,'camera behind the head, once a second:',o)
