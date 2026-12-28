import json,re,os,zlib,sys
G='D:/SteamLibrary/steamapps/common/Mad Max/'
def pull(rx,out):
    R=json.load(open('files.json')); seen=set(); n0=0; todo={}
    for t,h,off,p,s,m,names in R:
        for n,at,sz in names:
            if at and n not in seen and re.search(rx,n): seen.add(n); todo.setdefault((t,off,p,s),[]).append((n,at,sz))
    for (t,off,p,s),L in todo.items():
        with open(G+t[:-3]+'arc','rb') as f: f.seek(off); raw=f.read(p)
        d=raw if p==s else zlib.decompress(raw,-15)
        for n,at,sz in L:
            q=os.path.join(out,n); os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(d[at:at+sz]); n0+=1
    print(n0,'files')
if __name__=='__main__': pull(sys.argv[1],sys.argv[2])
