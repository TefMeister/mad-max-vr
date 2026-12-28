import sys,os,time,json,struct
S='SCRATCH/'
FW=open(S+'fadewatch.py').read().replace("OUT = sys.argv[1]","OUT=''"); exec(FW[:FW.index("t0 = time.time()\nif not to_a()")]); exec(FW[FW.index("def at(C):"):FW.index("for rnd in range(3)")])
t0=time.time()
def jump(): pose(60,-20); time.sleep(1.7); pose(-60,-20); time.sleep(2.0); return gone(),dist()
first=None; C=None; ref={}
for k in range(14):
    g,d=jump()
    if not g and d<1.1: print('turn',k,'half way, skipped (%.2f m)'%d); continue
    if C is None:
        if first is None or first[0]==g:
            first=(g,{}); 
            for base,size in M.regions(h):
                if size>(1<<30): continue
                for off in range(0,size,64<<20):
                    b=M.readb(h,base+off,min(64<<20,size-off))
                    if b: first[1][base+off]=np.frombuffer(b[:len(b)//4*4],np.float32).copy()
            print('turn',k,'gone' if g else 'there','%.2f m: whole memory kept, %.0f s'%(d,time.time()-t0)); continue
        A=[];X=[];Y=[]
        for a,v in first[1].items():
            b=M.readb(h,a,len(v)*4)
            if not b or len(b)<len(v)*4: continue
            w=np.frombuffer(b,np.float32)
            with np.errstate(all='ignore'): i=np.nonzero((v>=-0.001)&(v<=1.001)&(w>=-0.001)&(w<=1.001)&(np.abs(v-w)>0.25))[0]
            A.append(i.astype(np.int64)*4+a); X.append(v[i]); Y.append(w[i])
        C=np.concatenate(A); ref={first[0]:np.concatenate(X),g:np.concatenate(Y)}; first=None; print('turn',k,'gone' if g else 'there','%.2f m: %d numbers differ, %.0f s'%(d,len(C),time.time()-t0)); continue
    v=at(C); keep=np.abs(v-ref[g])<0.02; C=C[keep]; ref={q:r[keep] for q,r in ref.items()}; print('turn',k,'gone' if g else 'there','%.2f m: %d left, %.0f s'%(d,len(C),time.time()-t0))
    if len(C)<40 or time.time()-t0>100: break
pose(0,0); json.dump([[int(a),float(x),float(y)] for a,x,y in zip(C,ref[True],ref[False])],open(S+'sieve.json','w'))
for a,x,y in list(zip(C,ref[True],ref[False]))[:70]: print(hex(int(a)),'gone %.3f there %.3f'%(x,y))
