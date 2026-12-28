import sys,re
src=open('build/dis.py').read(); src=src[:src.index("for st,n,b,z in m.programs(d):")]; exec(src)
want=sys.argv[1]; L=[]
for st,n,b,z in m.programs(d):
    if re.search(want,n): L.append((st,n,z)); open('build/dis_%s_%s.txt'%(st,re.sub(r'\W','_',n)),'w').write(dis(d[b:b+z]).replace('\0',''))
print(len(L)); print(' '.join('%s:%s'%(a,b) for a,b,c in L[:150]))
