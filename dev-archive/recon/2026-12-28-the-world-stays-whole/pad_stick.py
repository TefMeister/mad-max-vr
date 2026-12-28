"""Hold the pretend pad's sticks: stick.py SECONDS lx ly [rx ry]; prints Max's place, the camera's place and lens before, during and after."""
import sys,time,re,vgamepad as vg
LOG='D:/SteamLibrary/steamapps/common/Mad Max/madmax_vr_proxy_log.txt'
def st():
    f=open(LOG,'rb'); f.seek(0,2); f.seek(max(0,f.tell()-90000)); s=f.read().decode('latin1')
    a=re.findall(r'camera \(slot 9\) (\S+) (\S+) (\S+?); head world (\S+) (\S+) (\S+?);',s); w=re.findall(r'shared_w=([\d.]+)',s)
    y=re.findall(r'sideways steer: ([^\n]{0,60})',s)
    if not a: return 'no eye line'
    import math
    c=list(map(float,a[-1])); dx,dz=c[3]-c[0],c[5]-c[2]
    return 'max %.1f %.1f %.1f | camera looks %.1f deg | lens %s | %s'%(c[3],c[4],c[5],-math.degrees(math.atan2(dx,dz)),w[-1] if w else '-',y[-1] if y else '-')
p=vg.VX360Gamepad(); time.sleep(1.2); v=list(map(float,sys.argv[2:]))+[0,0]; sec=float(sys.argv[1]); print('before',st())
p.left_joystick_float(v[0],v[1]); p.right_joystick_float(v[2],v[3]); p.update(); time.sleep(sec/2+.5); print('during',st()); time.sleep(max(0,sec/2-.5)); p.reset(); p.update(); time.sleep(1.3); print('after ',st())
