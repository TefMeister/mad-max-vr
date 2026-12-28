import sys, os
S=os.path.dirname(os.path.abspath(__file__)); src=open(S+'/owner3.py').read(); exec(src[:src.index("if __name__")]); np.seterr(all='ignore')
for s in (0x17ff3b0,0x1947b58,0x1947b78,0x1947b98,0x1947bb8,0x1947bd8): print(hex(s),'%x'%u64(E+s),cls(u64(u64(E+s))))
C=u64(E+0x17ff3b0); f=lambda o: np.frombuffer(rb(C+o,64),np.float32)
for o in (0x208,0x4620,0x4660,0x46a0): v=f(o); R=v[[0,1,2,4,5,6,8,9,10]].reshape(3,3); print(hex(o),np.round(v,3).tolist(),'off square %.4f'%np.abs(R@R.T-np.eye(3)).max())
b=rb(C,0x8000); g=np.frombuffer(b,np.float32); sl=f(0x208)
print('places like the car at',[hex(int(i)*4) for i in np.nonzero((np.abs(g[:-2]-sl[12])<3)&(np.abs(g[2:]-sl[14])<3))[0]])
