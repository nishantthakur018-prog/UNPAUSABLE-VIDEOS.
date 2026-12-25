"""Recreation of the Big Ear printout layout (illustrative - NOT the original document).
Rows = 12 s steps, columns = 50 channels. The famous column reads DOWNWARD: 6 E Q U J 5 in channel 2."""
import random, json, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
OUT=sys.argv[1]; rnd=random.Random(1977); W,H=4096,3072
f=ImageFont.truetype(OUT+'/fonts/ibm-plex-mono-500.ttf',46); cw=27.0; X0,Y0,LH=760,250,58.; ROW=20
base=np.full((H,W,3),(236,229,211),np.float32); n=np.random.default_rng(1)
for s,a in ((8,3),(64,4),(400,6)):
    t=Image.fromarray((n.random((H//s+2,W//s+2))*255).astype('uint8')).resize((W,H),3); base+=(np.asarray(t,np.float32)[...,None]/255-.5)*a
base+=n.normal(0,2.2,(H,W,1)); im=Image.fromarray(base.clip(0,255).astype('uint8')); 
ink=Image.new('L',(W,H),0); d=ImageDraw.Draw(ink)
def put(x,y,s,a=None):
    for i,c in enumerate(s):
        if c!=' ': d.text((x+i*cw,y+rnd.uniform(-1.5,1.5)),c,font=f,fill=int((a or 205)*rnd.uniform(.72,1.0)))
seq='6EQUJ5'; col=3 # channel 2 sits in the 2nd data column
for r in range(46):
    y=Y0+r*LH; row=''
    for c in range(50):
        v=rnd.random(); ch=' ' if v<.60 else '1' if v<.86 else '2' if v<.955 else '3' if v<.988 else '4'
        if c==1: ch=seq[r-ROW] if ROW<=r<ROW+6 else (' ' if v<.65 else '1')
        put(X0+c*cw*1.62,y,ch,235 if (c==1 and ROW<=r<ROW+6) else None)
    x2=X0+50*cw*1.62+60; sec=r*12
    put(x2,y,f"{rnd.uniform(-.4,.6):5.2f} {rnd.uniform(.1,.9):4.2f}  22 {16+(sec//60):02d} {sec%60:02d}")
ink=ink.filter(ImageFilter.GaussianBlur(1.0)); A=np.asarray(ink,np.float32)[...,None]/255; tex=n.random((H,W,1)); A=A*(.72+.28*tex)
img=np.asarray(im,np.float32)*(1-A)+np.array([38,36,48],np.float32)*A; im=Image.fromarray(img.clip(0,255).astype('uint8')); d=ImageDraw.Draw(im)
for i in range(22):  # sprocket holes
    y=70+i*(H-140)/21
    for x in (64,W-64): d.ellipse((x-24,y-24,x+24,y+24),fill=(26,20,16)); 
for x in (128,W-128):
    for y in range(0,H,18): d.line((x,y,x,y+8),fill=(196,186,164),width=2)
# red pen: strokes in texture pixels, shared with the animation
cx=X0+1*cw*1.62+13; y0=Y0+ROW*LH; y1=y0+6*LH
circ=[(cx+math.cos(a)*(52+3*math.sin(2*a)),(y0+y1)/2+6+math.sin(a)*((y1-y0)/2+34+5*math.cos(a))) for a in [-1.9+i*(2*math.pi+.42)/90 for i in range(91)]]
def cr(pts,k=14):
    o=[]; P=[pts[0]]+pts+[pts[-1]]
    for i in range(1,len(P)-2):
        a,b,c,e=P[i-1:i+3]
        for j in range(k):
            t=j/k; o.append(tuple(.5*((2*b[q])+(-a[q]+c[q])*t+(2*a[q]-5*b[q]+4*c[q]-e[q])*t*t+(-a[q]+3*b[q]-3*c[q]+e[q])*t**3) for q in (0,1)))
    return o+[pts[-1]]
g=lambda L,ox,oy,s:cr([(ox+x*s,oy+y*s) for x,y in L])
ox,oy,s=205,y0+20,2.55
strokes=[circ,
 g([(0,0),(6,40),(16,82),(24,96),(34,60),(42,26),(48,58),(58,94),(68,80),(80,34),(88,-8)],ox,oy,s),
 g([(112,48),(100,52),(92,72),(98,92),(112,95),(124,80),(122,58),(110,48),(118,52),(130,50)],ox,oy,s),
 g([(134,46),(138,74),(146,94),(154,72),(160,54),(165,76),(174,94),(184,70),(190,40)],ox,oy,s),
 g([(208,-10),(207,24),(203,66)],ox,oy,s), g([(201,90),(204,92),(203,95),(200,93)],ox,oy,s)]
json.dump({'W':W,'H':H,'strokes':strokes,'cells':[[cx,y0+i*LH+30] for i in range(6)]},open(OUT+'/tex/pen.json','w'))
im.save(OUT+'/tex/printout.jpg',quality=93)
L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L)
for st in strokes:
    for i in range(len(st)-1):
        w=7+2*math.sin(i*.21); d.line((*st[i],*st[i+1]),fill=235,width=int(w)); d.ellipse((st[i][0]-w/2,st[i][1]-w/2,st[i][0]+w/2,st[i][1]+w/2),fill=235)
a=np.asarray(L.filter(ImageFilter.GaussianBlur(1.2)),np.float32)[...,None]/255*.9
Image.fromarray((np.asarray(im,np.float32)*(1-a)+np.array([186,22,30],np.float32)*a).astype('uint8')).save(OUT+'/tex/printout_wow.jpg',quality=93)
