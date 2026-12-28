import re,sys,statistics as st
# game frames a second from "cbfp stereo frame=N" lines, grouped by the view in use
for p in sys.argv[1:]:
    prev=None; G={}
    for l in open(p,errors='replace'):
        m=re.match(r'\[(\d+):(\d+):([\d.]+)\] cbfp stereo frame=(\d+):.*shared_w=([\d.]+)',l)
        if not m: continue
        t=int(m[1])*3600+int(m[2])*60+float(m[3]); f=int(m[4]); w=m[5]
        if prev and prev[2]==w and t>prev[0] and f>prev[1]: G.setdefault(w,[]).append(((f-prev[1])/(t-prev[0]),m[0][1:9]))
        prev=(t,f,w)
    print(p.replace('\\','/').split('/')[-2][:60])
    for w,v in G.items():
        if len(v)>=4: r=[x[0] for x in v]; print('  view',w,'n',len(r),'fps median %.0f  low %.0f  high %.0f'%(st.median(r),min(r),max(r)),'from',v[0][1],'to',v[-1][1])
