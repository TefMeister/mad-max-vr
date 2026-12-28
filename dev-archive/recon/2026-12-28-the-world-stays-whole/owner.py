"""owner.py OUT.json : fixed ways from the car's lasting objects to the smooth copy (X + 0x160). Read only."""
import sys, os, struct, json, time
A=sys.argv[1:]; sys.argv=['x','none','none']; S=os.path.dirname(os.path.abspath(__file__)); src=open(S+'/carscan.py').read(); exec(src[:src.index("h = M.openp(pid())")]); h=M.openp(pid()); E=0x140000000
rb=lambda a,n: M.readb(h,a,n)
def u64(a): b=rb(a,8); return struct.unpack('<Q',b)[0] if b and len(b)==8 else 0
ok=lambda p:0x10000<p<0x7FFFFFFFFFFF
X=u64(u64(E+0x19323b0)); m=np.frombuffer(rb(X+0x160,64),np.float32); print('X = %x, first words'%X,[hex(u64(X+i*8)) for i in range(4)],'4x4 at',m[12:15])
def q(a,n):
    b=rb(a,n)
    while b is None and n>0x100: n//=2; b=rb(a,n)
    return np.frombuffer(b[:len(b)//8*8],np.uint64) if b else np.zeros(0,np.uint64)
C=json.load(open(S+'/car_k3.json')); roots={}
for s,a,b in C:
    p=u64(E+s)
    if not ok(p): continue
    roots.setdefault(p,((s,),)); 
    if a is not None and ok(u64(p+a)): roots.setdefault(u64(p+a),((s,),(a,)))
print(len(roots),'root objects')
LO,HI=X-0x600,X+0x1a0; hits=[]
def show(path,v): hits.append((path,int(v)-X))
seen=set(roots); lvl=[(p,r) for p,r in roots.items()]; t0=time.time()
for depth in (1,2):
    nxt=[]
    for p,path in lvl:
        v=q(p,0x1000 if depth==1 else 0x800)
        for i in np.nonzero((v>=LO)&(v<=HI))[0]: show(path+((int(i)*8,),),v[i])
        if depth==1:
            for i in np.nonzero((v>0x10000)&(v<0x7FFFFFFF0000)&(v%8==0)&~((v>=E)&(v<E+0x4000000)))[0]:
                t=int(v[i])
                if t not in seen: seen.add(t); nxt.append((t,path+((int(i)*8,),)))
    print('depth',depth,':',len(lvl),'objects,',len(hits),'hits so far, %.0f s'%(time.time()-t0)); lvl=nxt
json.dump([[ [x[0] for x in p],d] for p,d in hits],open(A[0],'w'))
for p,d in sorted(hits,key=lambda t:(len(t[0]),t[0]))[:40]: print(' -> '.join(hex(x[0]) for x in p),'  lands at X%+#x'%d)
