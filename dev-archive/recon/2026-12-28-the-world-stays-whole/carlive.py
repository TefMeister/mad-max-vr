"""Read the car's 4x4 through several surviving chains while it drives: carlive.py IN.json SECONDS throttle steer"""
import sys, os, json, struct, time, math
A=sys.argv[1:]; sys.argv=['x','none','none']
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'carscan.py')).read(); exec(src[:src.index("h = M.openp(pid())")]); h=M.openp(pid()); E=0x140000000
def u64(a):
    b=M.readb(h,a,8); return struct.unpack('<Q',b)[0] if b and len(b)==8 else 0
def rd(c):
    s,a,b=c; p=u64(E+s); p=p if a is None else (u64(p+a) if 0x10000<p<0x7FFFFFFFFFFF else 0)
    m=M.readb(h,p+b,64) if 0x10000<p<0x7FFFFFFFFFFF else None
    return np.frombuffer(m,np.float32) if m and len(m)==64 else None
C=[tuple(x) for x in json.load(open(A[0]))]; ref=(0x17f54a8,0xe0,0x90)
import vgamepad as vg
p=vg.VX360Gamepad(); time.sleep(1.2); T,t,l=map(float,A[1:4])
p.right_trigger_float(t); p.left_joystick_float(l,0); p.update(); t0=time.time(); bad={}
while time.time()-t0<T:
    r=rd(ref); vals=[(c,rd(c)) for c in C]; r2=rd(ref); 
    if r is None or r2 is None: print('ref lost'); break
    tol=0.3+float(np.linalg.norm(r2[12:15]-r[12:15]))
    for c,v in vals:
        if v is None or np.linalg.norm(v[12:15]-r[12:15])>tol: bad[c]=bad.get(c,0)+1
    print('%.1f s  car %.1f %.1f %.1f  heading %.1f  lean %.1f'%(time.time()-t0,*r[12:15],math.degrees(math.atan2(-r[8],-r[10])),math.degrees(math.acos(max(-1,min(1,float(r[5]))))))); time.sleep(.5)
p.right_trigger_float(0); p.left_joystick_float(0,0); p.left_trigger_float(.8); p.update(); time.sleep(1.2); p.reset(); p.update(); time.sleep(.5)
K=[c for c in C if c not in bad]; json.dump(K,open(A[0].replace('.json','_live.json'),'w')); print(len(C),'chains,',len(K),'followed the car all the way; ref in it:',ref in K)
