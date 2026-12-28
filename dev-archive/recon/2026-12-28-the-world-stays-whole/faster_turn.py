"""Make the walking cameras turn faster. Reads the file given and writes only the output path given; it never picks the game folder itself.
  python faster_turn.py list   <in.blo> <out.blo> <top speed> <damping> [all]   the six cameras Max walks with ('all': all 16 that share the script)
  python faster_turn.py script <out.xvmc> <run-up per second>                   the 0.64 s run-up inside exploration.xvmc (1.25 = the game's own)"""
import sys,struct,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from rtpc import load,walk
from mmarc import lookup3,index,read
CORE={'CameraOnGroundExploration','CameraOnGroundCombat','CameraOnGroundOverShoulder','CameraOnGroundStronghold','OnGroundExplorationNarrowSpace','OnGroundExplorationNarrowSpaceSqueeze'}
def out(p,b): os.makedirs(os.path.dirname(os.path.abspath(p)),exist_ok=True); open(p,'wb').write(b)
if sys.argv[1]=='list':
    raw=bytearray(open(sys.argv[2],'rb').read()); T,D=lookup3('max_top_speed'),lookup3('angular_damping'); new={T:float(sys.argv[4]),D:float(sys.argv[5])}; n=0
    for c in walk(load(bytes(raw))):
        nm={h:v for h,t,v,a in c['props']}.get(lookup3('name'))
        for m in c['kids']:
            p={h:(t,v,a) for h,t,v,a in m['props']}
            if p.get(0xa210299b,(0,''))[1]!='scripts/camera/exploration.xpy' or (nm not in CORE and 'all' not in sys.argv[6:]): continue
            r=[]
            for h,w in new.items():
                t,v,a=p[h]; assert t==2,(nm,t); struct.pack_into('<f',raw,a,w); r.append('%s @0x%X %.2f -> %.2f'%('top speed' if h==T else 'damping',a,v,w))
            n+=1; print('%-38s'%nm,' | '.join(r))
    out(sys.argv[3],raw); print(n,'cameras')
else:
    d=bytearray(read(index()[lookup3('exploration.xvmc')][-1])); at=0x30c8
    assert len(d)==31851 and struct.unpack_from('<f',d,at)[0]==1.25
    struct.pack_into('<f',d,at,float(sys.argv[3])); out(sys.argv[2],d); print('exploration.xvmc @0x%X 1.25 ->'%at,sys.argv[3],bytes(d[at:at+4]).hex())
