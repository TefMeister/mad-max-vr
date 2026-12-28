"""Every packed file's kind, and every package's list of names (first part of each file only)."""
import glob,os,struct,sys,zlib,json
from concurrent.futures import ProcessPoolExecutor
G='D:/SteamLibrary/steamapps/common/Mad Max'
def one(tab):
    d=open(tab,'rb').read(); out=[]
    with open(tab[:-3]+'arc','rb') as f:
        for o in range(8,len(d)-15,16):
            h,off,p,s=struct.unpack_from('<IIII',d,o); f.seek(off); raw=f.read(min(p,49152))
            try: b=raw if p==s else zlib.decompressobj(-15).decompress(raw,131072)
            except Exception: b=b''
            names=[]
            if b[4:8]==b'SARC':
                q=16; end=16+struct.unpack_from('<I',b,12)[0]
                while q+4<=min(end,len(b)-12):
                    n=struct.unpack_from('<I',b,q)[0]
                    if not 0<n<400 or q+12+n>len(b): break
                    at,sz=struct.unpack_from('<II',b,q+4+n); names.append((b[q+4:q+4+n].rstrip(b'\0').decode('latin1'),at,sz)); q+=12+n
            out.append((os.path.relpath(tab,G).replace('\\','/'),h,off,p,s,b[:16].hex(),names))
    return out
if __name__=='__main__':
    tabs=[t for r in ('archives_win64','patch_win64','dlc_win64') for t in glob.glob(G+'/'+r+'/**/*.tab',recursive=True)]
    with ProcessPoolExecutor(6) as ex: R=[r for part in ex.map(one,tabs) for r in part]
    json.dump(R,open(sys.argv[1],'w')); print(len(tabs),'indexes',len(R),'files',sum(1 for r in R if r[6]),'packages')
