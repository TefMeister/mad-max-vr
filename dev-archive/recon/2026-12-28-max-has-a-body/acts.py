"""acts.py OUT pitch[,yaw] "name:buttons:seconds;..." : each act = hold these (a b x y lb rb ls rs lt rt up down left right, or l:x,y written lx=..,ly=..) that long;
four pictures per act, one row each. Dump requested in the middle of the acts whose name ends in '*' (madmax_vr_body_dump_<name>.bin copy)."""
import sys, time, shutil
S = 'SCRATCH/'
src = open(S + 'sweep.py').read(); src = src[:src.index("out=sys.argv[1]")]; exec(src)
import vgamepad as vg
G = 'D:/SteamLibrary/steamapps/common/Mad Max/'
X = vg.XUSB_BUTTON
N = dict(a=X.XUSB_GAMEPAD_A, b=X.XUSB_GAMEPAD_B, x=X.XUSB_GAMEPAD_X, y=X.XUSB_GAMEPAD_Y, lb=X.XUSB_GAMEPAD_LEFT_SHOULDER, rb=X.XUSB_GAMEPAD_RIGHT_SHOULDER, ls=X.XUSB_GAMEPAD_LEFT_THUMB,
         rs=X.XUSB_GAMEPAD_RIGHT_THUMB, up=X.XUSB_GAMEPAD_DPAD_UP, down=X.XUSB_GAMEPAD_DPAD_DOWN, left=X.XUSB_GAMEPAD_DPAD_LEFT, right=X.XUSB_GAMEPAD_DPAD_RIGHT)
out, (pitch, yaw), acts = sys.argv[1], ([float(v) for v in sys.argv[2].split(',')] + [0.0])[:2], [a.split(':') for a in sys.argv[3].split(';')]
p = vg.VX360Gamepad(); time.sleep(1.0); pose(yaw, pitch); time.sleep(.6); R = []
for name, keys, sec in acts:
    lx = ly = 0.0
    for k in filter(None, keys.split(',')):
        if k == 'lt': p.left_trigger_float(1.0)
        elif k == 'rt': p.right_trigger_float(1.0)
        elif k[:3] == 'lx=': lx = float(k[3:])
        elif k[:3] == 'ly=': ly = float(k[3:])
        else: p.press_button(N[k])
    p.left_joystick_float(lx, ly); p.update(); t0 = time.time(); T = []
    if name.endswith('*'):
        b = open(G + 'madmax_vr_body.txt').read().replace('dump 1\n', ''); open(G + 'madmax_vr_body.txt', 'w').write(b)
        time.sleep(.5); open(G + 'madmax_vr_body.txt', 'w').write(b + 'dump 1\n')
    many = 16 if name.endswith('+') else 4        # name+ : sixteen pictures, four rows
    for i in range(many):
        while time.time() - t0 < float(sec) * (i + 1) / (many + .3): time.sleep(.005)
        im, q = shot(); im = im.resize((480, int(im.height * 480 / im.width))); ImageDraw.Draw(im).text((3, 1), '%s %.2f s' % (name, time.time() - t0), fill=(255, 255, 0)); T.append(im)
    if name.endswith('*'):
        time.sleep(1.2); shutil.copy(G + 'madmax_vr_body_dump.bin', S + 'dump_%s.bin' % name[:-1])
    p.reset(); p.update(); R += [T[i:i + 4] for i in range(0, len(T), 4)]; time.sleep(.7)
pose(0, 0); h = R[0][0].height; Z = Image.new('RGB', (1920, h * len(R)))
for r, T in enumerate(R):
    for i, im in enumerate(T): Z.paste(im, (i * 480, r * h))
Z.save(S + out + '.jpg', quality=84); print(out, Z.size)
