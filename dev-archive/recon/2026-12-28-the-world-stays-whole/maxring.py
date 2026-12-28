"""Does Max himself keep a drawn place the same way? Looks behind the chains the mod uses for him. Read only."""
import sys, os, re
S=os.path.dirname(os.path.abspath(__file__)); src=open(S+'/owner3.py').read(); exec(src[:src.index("if __name__")]); np.seterr(all='ignore')
t=open(os.path.expanduser('~/github-backups/staging/mad-max-vr/proxy-dxgi/src/mm_fp_provider.c')).read(); i=t.index('FpChain k_'); print(t[i:i+700])
for s,a,b in re.findall(r'\{\s*(0x[0-9a-f]+),\s*(0x[0-9a-f]+),\s*(0x[0-9a-f]+)',t[i:]):
    s,a,b=int(s,16),int(a,16),int(b,16); p=u64(E+s); q=u64(p+a) if ok(p) else 0; print(hex(s),cls(u64(p)) if ok(p) else None,'| +',hex(a),cls(u64(q)) if ok(q) else None,'| place at +',hex(b))
