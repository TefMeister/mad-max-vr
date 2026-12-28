import sys, os, struct, json
sys.argv=['x','none','none']; S=os.path.dirname(os.path.abspath(__file__)); src=open(S+'/carscan.py').read(); exec(src[:src.index("h = M.openp(pid())")]); h=M.openp(pid()); E=0x140000000
rb=lambda a,n: M.readb(h,a,n)
ok=lambda p:0x10000<p<0x7FFFFFFFFFFF
def u64(a): b=rb(a,8); return struct.unpack('<Q',b)[0] if b and len(b)==8 else 0
def cls(vt):
    """class name from a table's address, by the compiler's own type notes"""
    if not (E<=vt<E+0x4000000): return None
    col=u64(vt-8); b=rb(col,24) if E<=col<E+0x4000000 else None
    if not b: return None
    sig,off,cd,td,ch,se=struct.unpack('<6I',b); n=rb(E+td+16,120) if td<0x4000000 else None
    return (n.split(b'\0')[0].decode('latin1')+('+%x'%off if off else '')) if n and n[:1]==b'.' else None
def owner(a,back=0x1800):
    """the object an address lies in: the nearest word before it that is a class table"""
    v=np.frombuffer(rb(a-back,back+8) or b'',np.uint64)
    for i in range(len(v)-1,-1,-1):
        if E<=int(v[i])<E+0x4000000:
            c=cls(int(v[i]))
            if c: return a-back+i*8,c,'exe+%x'%(int(v[i])-E)
    return None
if __name__=='__main__':
    X,P=json.load(open(S+'/own2.json')); O=X-0x278; print('O = %x'%O, cls(u64(O)), 'exe+%x'%(u64(O)-E))
    for a,d in P:
        if d in (-0x278,0x228): o=owner(a); print('  %x -> O%+#x  in %s'%(a,d+0x278,None if not o else '%x + %#x  %s %s'%(o[0],a-o[0],o[1],o[2])))
    print('the lasting car objects:')
    for s,o1 in ((0x17ff3b0,0x640),(0x17f5228,0x3c8),(0x17f54a8,0xe0),(0x193e190,None),(0x1947ab8,None)):
        p=u64(E+s); print('  [%#x] = %x %s'%(s,p,cls(u64(p))), '' if o1 is None else '| +%#x = %x %s'%(o1,u64(p+o1),cls(u64(u64(p+o1)))))
