"""Mad Max .bsk (Havok 2013.2 packfile, 64-bit): bones with parents and rest pose. bsk.py FILE [json]"""
import struct,sys,json,math
def load(p):
    d=open(p,'rb').read(); assert d[:8].hex()=='57e0e05710c0c010'
    o=64+(16 if struct.unpack_from('<h',d,62)[0]==16 or d[64:78]!=b'__classnames__' else 0); sec={}
    while d[o:o+2]==b'__':
        tag=d[o:o+19].rstrip(b'\0').rstrip(b'\xff').split(b'\0')[0].decode(); v=struct.unpack_from('<7I',d,o+20); sec[tag]=v; o+=48
        if d[o:o+2]!=b'__' and d[o+16:o+18]==b'__': o+=16
    B,lf,gf,vf,ex,im,en=sec['__data__']; cn=sec['__classnames__'][0]; loc={}; glo={}; vir=[]
    for q in range(B+lf,B+gf,8):
        a,b=struct.unpack_from('<iI',d,q); 
        if a>=0: loc[a]=b
    for q in range(B+gf,B+vf-11,12):
        a,s,b=struct.unpack_from('<iII',d,q)
        if a>=0: glo[a]=b
    for q in range(B+vf,B+ex-11,12):
        a,s,b=struct.unpack_from('<iII',d,q)
        if a>=0: vir.append((a,d[cn+b:d.index(b'\0',cn+b)].decode()))
    out=[]
    for a,c in vir:
        if c!='hkaSkeleton': continue
        st=lambda x: d[B+x:d.index(b'\0',B+x)].decode('latin1')
        # hkReferencedObject 16, name ptr, parentIndices, bones, referencePose, referenceFloats, floatSlots (each array: ptr, size, cap)
        name=st(loc[a+16]); n=struct.unpack_from('<I',d,B+a+24+8)[0]; par=struct.unpack_from('<%dh'%n,d,B+loc[a+24]); bo=loc[a+40]; rp=loc[a+56]
        bones=[]
        for i in range(n):
            t=struct.unpack_from('<12f',d,B+rp+48*i); bones.append(dict(i=i,name=st(loc[bo+16*i]),parent=par[i],t=t[0:3],q=t[4:8],s=t[8:11]))
        out.append(dict(name=name,bones=bones))
    return out
def qrot(q,v):
    x,y,z,w=q; t=[2*(y*v[2]-z*v[1]),2*(z*v[0]-x*v[2]),2*(x*v[1]-y*v[0])]
    return [v[0]+w*t[0]+y*t[2]-z*t[1],v[1]+w*t[1]+z*t[0]-x*t[2],v[2]+w*t[2]+x*t[1]-y*t[0]]
def qmul(a,b):
    ax,ay,az,aw=a; bx,by,bz,bw=b
    return [aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz]
def world(bones):
    for b in bones:
        if b['parent']<0: b['wt'],b['wq']=list(b['t']),list(b['q'])
        else:
            p=bones[b['parent']]; r=qrot(p['wq'],b['t']); b['wt']=[p['wt'][k]+r[k] for k in range(3)]; b['wq']=qmul(p['wq'],b['q'])
    return bones
if __name__=='__main__':
    for sk in load(sys.argv[1]):
        world(sk['bones']); print(sk['name'],len(sk['bones']),'bones')
        for b in sk['bones']:
            if not b['name'].startswith('f') : print('%3d %-34s %3d  %7.3f %7.3f %7.3f   len %.3f'%(b['i'],b['name'],b['parent'],*b['wt'],math.dist((0,0,0),b['t'])))
        if len(sys.argv)>2: json.dump(sk,open(sys.argv[2],'w'))
