import sys, os, json
S=os.path.dirname(os.path.abspath(__file__)); src=open(S+'/owner3.py').read(); exec(src[:src.index("if __name__")]); np.seterr(all='ignore'); C=json.load(open(S+'/car_k3.json')); CAR=u64(E+0x17ff3b0); print('CCar %x %s table exe+%x'%(CAR,cls(u64(CAR)),u64(CAR)-E)); D={}
for s,a,b in C:
    p=u64(E+s)
    if p==CAR: D[(s,None)]=1
    if a is not None and ok(p) and u64(p+a)==CAR: D[(s,a)]=1
    if a is None and p+b==CAR+0x208: D[(s,None)]=1
print(len(D),'lasting ways to the car object itself:',[tuple(x if x is None else hex(x) for x in k) for k in D][:24])
for (s,a) in list(D)[:24]:
    o=u64(E+s); print('  ',hex(s),None if a is None else hex(a),cls(u64(o)) if ok(o) else None)
