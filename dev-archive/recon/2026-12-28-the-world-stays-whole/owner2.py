import sys, os, struct, json, time
from collections import Counter
sys.argv=['x','none','none']; S=os.path.dirname(os.path.abspath(__file__)); src=open(S+'/carscan.py').read(); exec(src[:src.index("h = M.openp(pid())")]); h=M.openp(pid()); E=0x140000000
rb=lambda a,n: M.readb(h,a,n)
def u64(a): b=rb(a,8); return struct.unpack('<Q',b)[0] if b and len(b)==8 else 0
X=u64(u64(E+0x19323b0))
print('words before X that look like class tables:'); 
v=np.frombuffer(rb(X-0x800,0xa00),np.uint64)
for i,w in enumerate(v):
    if E<=w<E+0x2000000 and u64(int(w))>=E and u64(int(w))<E+0x2000000: print('  X%+#x: exe+%x'%(i*8-0x800,int(w)-E),end='')
print()
t0=time.time(); P=[]
for base,size in M.regions(h):
    for off in range(0,size,64<<20):
        b=rb(base+off,min(64<<20,size-off))
        if not b: continue
        f=np.frombuffer(b[:len(b)//8*8],np.uint64); k=np.nonzero((f>=X-0x1000)&(f<X+0x400))[0]; P+=[(base+off+int(i)*8,int(f[i])-X) for i in k]
print(len(P),'pointers into it, %.0f s'%(time.time()-t0)); C=Counter(d for _,d in P)
for d,n in C.most_common(14): print('  to X%+#x: %d, from'%(d,n),['%x'%a if a>=E+0x4000000 or a<E else 'EXE+%x'%(a-E) for a,e in P if e==d][:7])
json.dump([X,P],open(S+'/own2.json','w'))
