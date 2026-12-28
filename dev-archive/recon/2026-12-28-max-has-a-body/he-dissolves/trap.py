"""trap.py : whip the head 60 -> -60 at the save spot until the game's camera sits closer than 0.75 m, and stay there"""
import time,sys,re
S='SCRATCH/'
src=open(S+'sweep.py').read(); src=src[:src.index("out=sys.argv[1]")]; exec(src)
src=open(S+'squeeze.py').read(); exec(src[src.index("L='D:"):src.index("for y in (")])
for k in range(int(sys.argv[1])):
    pose(60,-20); time.sleep(1.9); pose(-60,-20); time.sleep(2.3); d=dist(); im,q=shot(); print('try',k,'camera %.2f m, arms %.3f'%(d,skin(im)))
    if d<0.75: print('TRAPPED'); break
