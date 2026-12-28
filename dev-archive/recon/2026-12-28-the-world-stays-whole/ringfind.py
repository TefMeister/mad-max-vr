"""Three copies of the car's 4x4 in a row (0x40 apart), up to three pointers behind the car object; and what they lie in. Read only."""
import sys, os, time
S=os.path.dirname(os.path.abspath(__file__)); src=open(S+'/owner3.py').read(); exec(src[:src.index("if __name__")]); np.seterr(all='ignore'); import warnings; warnings.simplefilter('ignore')
C=u64(E+0x17ff3b0); sl=np.frombuffer(rb(C+0x208,64),np.float32).astype(float)
def buf(p,n):
    while n>=0x80:
        b=rb(p,n)
        if b: return b
        n//=2
    return b''
def rows(b):
    if len(b)<192: return []
    f=np.frombuffer(b[:len(b)//4*4],np.float32); k=np.arange(0,len(f)-47,2); g=np.ones(len(k),bool)
    for j in range(3): g&=(np.abs(f[k+16*j+12]-sl[12])<1.5)&(np.abs(f[k+16*j+13]-sl[13])<1.5)&(np.abs(f[k+16*j+14]-sl[14])<1.5)&(np.abs(f[k+16*j+8]-sl[8])<.05)
    return [int(x)*4 for x in k[g]]
def ptrs(b):
    v=np.frombuffer(b[:len(b)//8*8],np.uint64); i=np.nonzero((v>0x10000)&(v<0x7FFFFFFF0000)&(v%8==0)&~((v>=E)&(v<E+0x4000000)))[0]; return [(int(j)*8,int(v[j])) for j in i]
seen={C}; L=[(C,())]; H={}; t0=time.time(); SZ={0:0x3000,1:0x1000,2:0x600,3:0x400}
for depth in range(4):
    N=[]
    for p,path in L:
        b=buf(p,SZ[depth])
        for x in rows(b): H.setdefault(p+x,[]).append((path,x,cls(u64(p))))
        if depth<3:
            for o,q in ptrs(b):
                if q not in seen: seen.add(q); N.append((q,path+(o,)))
    print('depth',depth,len(L),'objects,',len(H),'rows found, %.0f s'%(time.time()-t0)); L=N
    if time.time()-t0>35: break
for a,v in H.items():
    for path,x,c in v[:3]: print('%x'%a,'CCar','->'.join('+%#x'%o for o in path),'at +%#x'%x,c)
