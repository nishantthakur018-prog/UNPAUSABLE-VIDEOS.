import json,re,textwrap
c=json.load(open('film/cues.json'))['cues']; f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,round(t%1*1000)%1000); o=[]
for q in c:
    tx=q['text'].replace('Seti','SETI').replace('Eeman','Ehman').replace('L G M','L.G.M').replace('Wow signal','Wow! signal'); tx='Wow!' if q['id']=='h17' else tx
    p=[]; b=''
    for w in tx.split():
        if len(b)+len(w)+1>78: p.append(b); b=w
        else: b=(b+' '+w).strip()
        if len(b)>38 and re.search(r'[.?!,:]$',b): p.append(b); b=''
    if b: p.append(b)
    L=sum(map(len,p)); t=q['t']
    for s in p: d=q['d']*len(s)/L; o.append((t,t+d,'\n'.join(textwrap.wrap(s,42)))); t+=d
o=[(a,min(max(b,a+1.0),o[i+1][0] if i+1<len(o) else 1e9),s) for i,(a,b,s) in enumerate(o)]
open('deliver/The_Wow_Signal_V2.srt','w').write('\n'.join(f'{i+1}\n{f(a)} --> {f(b)}\n{s}\n' for i,(a,b,s) in enumerate(o))); print(len(o),max(s.count('\n') for *_,s in o))
