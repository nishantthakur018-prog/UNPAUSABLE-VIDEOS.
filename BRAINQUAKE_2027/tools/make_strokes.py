# Single-line handwriting strokes for the notebook -> src/strokes.json
import json,sys,random
from HersheyFonts import HersheyFonts
random.seed(27);h=HersheyFonts();h.load_default_font('futural');out={}
for k,s in {'day':'2027 - DAY ONE','tom':'NO MORE TOMORROWS.','prom':'MY ONE PROMISE:'}.items():
    x=0;L=[]
    for ch in s:
        st=[list(map(tuple,q)) for q in h.strokes_for_text(ch)] if ch!=' ' else []
        xs=[p[0] for q in st for p in q];w=(max(xs)-min(xs)) if xs else 9;mn=min(xs) if xs else 0
        sl=.10+random.uniform(-.03,.03);dy=random.uniform(-.7,.7);sc=random.uniform(.94,1.06)
        for q in st:
            # densify + smooth so that corners look drawn by hand
            p=[]
            for a,b in zip(q,q[1:]):
                for i in range(4):p.append((a[0]+(b[0]-a[0])*i/4,a[1]+(b[1]-a[1])*i/4))
            p.append(q[-1]);p=[tuple(sum(p[max(0,min(len(p)-1,j+o))][c] for o in(-1,0,1))/3 for c in(0,1)) for j in range(len(p))] if len(p)>4 else p
            L.append([[round(x+((px-mn)*sc+sl*py),2),round(py*sc+dy,2)] for px,py in p])
        x+=w*sc+6.0
    ys=[p[1] for q in L for p in q];out[k]={'w':round(x-6,2),'y0':min(ys),'y1':max(ys),'s':L}
json.dump(out,open(sys.argv[1],'w'));print({k:(v['w'],v['y0'],v['y1'],len(v['s'])) for k,v in out.items()})
