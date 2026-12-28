"""footrun.py OUT.csv ly rx headsweep_deg [nod_deg] [extra setting ...] : on foot, left stick ly, right stick rx, head sweeping, record 1200 pictures"""
import sys, os, time, shutil, math
S=os.path.dirname(os.path.abspath(__file__)); src=open(os.path.join(S,'sweep.py')).read(); exec(src[:src.index("out=sys.argv[1]")])
import vgamepad as vg
_pose=pose
def pose(y,p,must=False):
    for _ in range(20 if must else 1):
        try: _pose(y,p); return
        except PermissionError:
            for f in os.listdir(D):
                if f.startswith('head_pose_command.json.tmp'):
                    try: os.remove(os.path.join(D,f))
                    except OSError: pass
            if must: time.sleep(.02)
G='D:/SteamLibrary/steamapps/common/Mad Max/'; F=G+'madmax_vr_fp.txt'; C=G+'madmax_vr_cartrace.csv'; keep=open(S+'/fp_keep.txt').read().rstrip('\n')+'\n'
out,ly,rx,sw=sys.argv[1],*map(float,sys.argv[2:5]); nod=float(sys.argv[5]) if len(sys.argv)>5 else 0; keep+=''.join(x+'\n' for x in sys.argv[6:]); plain=open(S+'/fp_keep.txt').read()
if os.path.exists(C): os.remove(C)
open(F,'w').write(keep+'car_trace 0\n'); p=vg.VX360Gamepad(); time.sleep(1.5)
try:
    p.left_joystick_float(0,ly); p.right_joystick_float(rx,0); p.update(); time.sleep(.8); open(F,'w').write(keep+'car_trace 1\n'); t=time.time()
    while not os.path.exists(C) and time.time()-t<10:
        pose(sw*math.sin((time.time()-t)*2.0),nod*math.sin((time.time()-t)*2.6)); time.sleep(.004)
finally:
    p.reset(); p.update(); pose(0,0,True); open(F,'w').write(plain)
time.sleep(.3); shutil.move(C,out); print(out)
