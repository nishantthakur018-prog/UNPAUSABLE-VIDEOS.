# Converts the two type fonts to outline data the 3D typography engine can use -> src/fonts.json
import json,sys
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
keep=" ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,:;'’?!-—–+/&↓|"
class P(BasePen):
    def __init__(s,gs):super().__init__(gs);s.o=[]
    def _moveTo(s,p):s.o+=['m',*p]
    def _lineTo(s,p):s.o+=['l',*p]
    def _qCurveToOne(s,c,p):s.o+=['q',*p,*c]
    def _curveToOne(s,a,b,p):s.o+=['b',*p,*a,*b]
    def _closePath(s):pass
out={}
for k,f in {'sg':'SpaceGrotesk-Bold.ttf','mono':'IBMPlexMono-Medium.ttf'}.items():
    t=TTFont('assets/fonts/'+f);gs=t.getGlyphSet();cm=t.getBestCmap();g={}
    for c in keep:
        if ord(c) not in cm:print(k,'missing',c);continue
        p=P(gs);gs[cm[ord(c)]].draw(p);g[c]={'ha':gs[cm[ord(c)]].width,'o':' '.join(str(round(x,1)) if not isinstance(x,str) else x for x in p.o)}
    h=t['hhea'];out[k]={'glyphs':g,'familyName':k,'ascender':h.ascent,'descender':h.descent,'underlinePosition':-100,'underlineThickness':50,'boundingBox':{'xMin':0,'xMax':1000,'yMin':h.descent,'yMax':h.ascent},'resolution':t['head'].unitsPerEm}
json.dump(out,open('src/fonts.json','w'))
