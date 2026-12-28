"""tracerun.py OUT.csv smooth throttle yaw : drive with the head at yaw, record 1200 writes, stop."""
import sys, os, time, shutil
S=os.path.dirname(os.path.abspath(__file__)); src=open(os.path.join(S,'sweep.py')).read(); exec(src[:src.index("out=sys.argv[1]")])
import vgamepad as vg
G='D:/SteamLibrary/steamapps/common/Mad Max/'; F=G+'madmax_vr_fp.txt'; C=G+'madmax_vr_cartrace.csv'; keep=open(S+'/fp_keep.txt').read().rstrip('\n')+'\n'
out,sm,th,yaw=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
if os.path.exists(C): os.remove(C)
open(F,'w').write(keep+'car_smooth %s\ncar_trace 0\n'%sm); p=vg.VX360Gamepad(); time.sleep(1.5)
try:
    p.right_trigger_float(th); p.update(); time.sleep(1.5); pose(yaw,0); time.sleep(1.2)
    open(F,'w').write(keep+'car_smooth %s\ncar_trace 1\n'%sm); t=time.time()
    while not os.path.exists(C) and time.time()-t<7: time.sleep(.05)
finally:
    p.right_trigger_float(0); p.left_trigger_float(.9); p.update(); time.sleep(1.8); p.reset(); p.update(); pose(0,0); open(F,'w').write(keep)
time.sleep(.3); shutil.move(C,out); print(out)
