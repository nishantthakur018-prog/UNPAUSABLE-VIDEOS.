"""Kinetic typography: reusable, frame-accurate text animation -> one transparent layer for the whole film.
python create_typography.py            writes renders/scene_renders/text_layer.mkv (FFV1 + alpha) and qa/typography_sheet.csv
python create_typography.py --frames 40,300   writes test stills to /tmp/bq/type"""
import skia, numpy as np, os, sys, math, subprocess, csv
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W,H,FPS,TOTAL=1080,1920,30,2190
F={k:skia.Typeface.MakeFromFile(f'{ROOT}/assets/fonts/{v}') for k,v in dict(title='SpaceGrotesk-Bold.ttf',body='Inter-Medium.otf',mono='IBMPlexMono-Medium.ttf').items()}
C=dict(ice='#EDF4FA',cyan='#35D9E8',amber='#FFB547',violet='#8667FF',mid='#080B12')
hx=lambda h,a=1.:skia.Color(int(h[1:3],16),int(h[3:5],16),int(h[5:7],16),int(255*max(0,min(1,a))))
cl=lambda x:max(0.,min(1.,x)); out3=lambda u:1-(1-cl(u))**3; out5=lambda u:1-(1-cl(u))**5; io=lambda u:(lambda q:q*q*(3-2*q))(cl(u)); in3=lambda u:cl(u)**3
# ---- the script: every line of the film.  t0 = starts to appear, t1 = starts to leave (seconds)
# rows: (text, size, font, colour).  '|accent|' marks a coloured word
L=[]
def line(t0,t1,y,rows,inn,out='fade',din=.8,dout=.45,track=(0,0),scale=(1,1),scrim=.42,lead=1.10,sfx='',stag=.035,shade=0): L.append(dict(t0=t0,t1=t1,y=y,rows=rows,inn=inn,out=out,din=din,dout=dout,track=track,scale=scale,scrim=scrim,lead=lead,sfx=sfx,stag=stag,shade=shade))
T='title'
line(.70,2.30,390,[('ANOTHER',150,T,'ice'),('YEAR.',150,T,'ice')],'chars','slide',din=.9,track=(2,16),scale=(1,1.03),sfx='sub impact 0.70')
line(2.70,4.55,390,[('ANOTHER',150,T,'ice'),('CHANCE.',150,T,'cyan')],'persp','light',din=1.0,track=(2,14),scale=(1,1.03),sfx='whoosh 2.45')
line(5.90,8.15,745,[('ONE YEAR',118,T,'ice'),('FROM NOW…',118,T,'ice')],'mask',din=.9)
line(8.60,11.70,630,[('YOU’LL MEET',112,T,'ice'),('YOURSELF',112,T,'ice'),('AGAIN.',112,T,'ice')],'words',din=.8,stag=.30)
line(12.70,14.85,470,[('WILL YOU',142,T,'ice'),('BE |PROUD?|',142,T,'amber')],'scale',din=1.0,scale=(.90,1.03),sfx='low piano note 12.5')
line(15.45,18.00,560,[('8,760',338,T,'amber'),('HOURS.',128,T,'ice')],'persp','sand',din=.8,dout=1.15,scale=(1,1.02),scrim=.75,lead=1.02,shade=.55,sfx='bass hit 15.45')
line(19.20,21.30,300,[('THAT’S ALL YOU GET',84,T,'ice'),('IN A YEAR.',84,T,'ice')],'mask',din=.8,scrim=.5)
line(21.70,24.50,330,[('TIME WILL PASS',116,T,'ice'),('EITHER WAY.',116,T,'ice')],'words',din=.8,stag=.17,track=(0,5),scrim=.5)
S=('body',47)
line(29.55,31.45,0,[('YOUR HEALTH.',54,'body','ice'),('YOUR ENERGY.',54,'body','ice')],'words',din=.6,stag=.22,scrim=.3)
line(32.60,34.40,0,[('YOUR SKILLS.',54,'body','ice'),('YOUR FREEDOM.',54,'body','ice')],'words',din=.6,stag=.22,scrim=.3)
line(35.60,37.40,0,[('YOUR KNOWLEDGE.',54,'body','ice'),('YOUR DISCIPLINE.',54,'body','ice')],'words',din=.6,stag=.22,scrim=.3)
line(40.90,43.05,420,[('YOU DON’T HAVE',104,T,'ice'),('TO CHANGE',104,T,'ice'),('EVERYTHING.',104,T,'ice')],'mask','fade',din=.9,dout=.5)
line(43.55,45.35,420,[('JUST START',136,T,'ice'),('SOMEWHERE.',136,T,'ice')],'chars',din=.8,track=(0,6))
line(45.80,47.00,420,[('ONE',104,T,'ice'),('WORKOUT.',172,T,'amber')],'scale','up',din=.45,dout=.28,scale=(.94,1.02),sfx='impact 45.8')
line(47.25,48.75,420,[('ONE',104,T,'ice'),('NEW SKILL.',164,T,'cyan')],'mask','up',din=.45,dout=.28,scale=(1,1.02),sfx='impact 47.3')
line(49.00,51.00,420,[('ONE BETTER',104,T,'ice'),('DECISION.',172,T,'violet')],'scale','fade',din=.5,dout=.4,scale=(.94,1.02),sfx='impact 49.0')
line(51.45,54.60,400,[('SMALL ACTIONS.',116,T,'ice'),('REPEATED DAILY.',116,T,'ice')],'words','fade',din=.8,stag=.42,track=(0,3),scrim=.5)
line(55.80,57.55,745,[('ONE YEAR',118,T,'ice'),('FROM NOW…',118,T,'ice')],'mask',din=.8)
line(58.10,61.85,592,[('WHO WILL',186,T,'ice'),('YOU BE?',186,T,'ice')],'scale','fade',din=1.4,dout=.55,scale=(.88,1.05),sfx='climax impact 57.5')
line(62.35,64.15,545,[('MAKE ONE',148,T,'ice'),('PROMISE.',148,T,'amber')],'words',din=.7,stag=.16)
line(64.55,65.95,545,[('KEEP IT.',196,T,'ice')],'persp','light',din=.7,dout=.6)
line(66.45,69.75,500,[('WHAT IS YOUR',116,T,'ice'),('|ONE GOAL|',176,T,'amber'),('FOR 2027?',150,T,'ice')],'mask','fade',din=.9,dout=.4,lead=1.02)
line(67.45,69.75,815,[('WRITE IT BELOW.',72,T,'cyan')],'chars','fade',din=.6,dout=.4,track=(0,4))
line(71.15,99,1085,[('QUESTION WHAT YOU THINK YOU KNOW.',43,'body','ice')],'words',din=.7,stag=.07,scrim=0)
DOOR_Y=os.environ.get('DOOR_Y'); 
for q in L:
    if not q['y']: q['y']=float(DOOR_Y or 530)

def layout(l):
    """glyph list per row at rest: char, x advance, word index, colour"""
    rows=[]; wi=0; hs=[r[1] for r in l['rows']]; ys=[]; y=0
    for i,r in enumerate(l['rows']):
        if i: y+=(hs[i-1]*.42+hs[i]*.58)*l['lead']
        ys.append(y)
    mid=(ys[0]+ys[-1])/2; k=0
    for (txt,size,fn,col),yy in zip(l['rows'],ys):
        f=skia.Font(F[fn],size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); acc='|' in txt; on=not acc; g=[]; x=0
        for ch in txt:
            if ch=='|': on=not on; continue
            if ch==' ' and g: wi+=1
            a=f.getWidths([f.unicharToGlyph(ord(ch))])[0]; g.append([ch,x,a,wi,col if on else 'ice',k]); x+=a+size*(-.012 if fn=='title' else .012); k+= ch!=' '
        wi+=1; cap=size*(.70 if fn!='body' else .727)
        rows.append(dict(f=f,g=g,w=x,base=l['y']+yy-mid+cap/2,size=size,cap=cap))
    return rows,wi,k
LAY=[layout(l) for l in L]
RNG=np.random.RandomState(7); SAND={}
def sand_points(i):
    if i in SAND: return SAND[i]
    sf=skia.Surface(W,H); c=sf.getCanvas(); c.clear(0); draw_line(c,i,L[i]['t1']-1e-3,plain=True); a=sf.toarray(colorType=skia.kRGBA_8888_ColorType); ys,xs=np.nonzero(a[...,3]>140); s=RNG.choice(len(ys),min(15000,len(ys)//9),replace=False)
    ys,xs=ys[s],xs[s]; SAND[i]=(xs,ys,a[ys,xs][:,:3],RNG.rand(len(s)),RNG.normal(0,1,len(s)),RNG.rand(len(s))); return SAND[i]
def draw_line(c,i,t,plain=False):
    l=L[i]; rows,nw,nk=LAY[i]; a=t-l['t0']; b=t-l['t1']
    if a<0 or b>l['dout']+.02: return
    life=max(.01,l['t1']+l['dout']-l['t0']); p=cl(a/life); o=cl(b/l['dout']) if b>0 else 0; inn=l['inn']; out=l['out'] if o>0 else ''
    ga=1.
    if out in('fade','slide','up','light'): ga*=1-io(o)
    tr=l['track'][0]+(l['track'][1]-l['track'][0])*out3(a/max(1.2,life)*1.1); sc=l['scale'][0]+(1-l['scale'][0])*out5(a/(l['din']*1.6)) if inn=='scale' else 1; sc*=1+(l['scale'][1]-1)*p
    if out=='light': sc*=1+.10*io(o); tr+=26*io(o)
    c.save(); cy=l['y']; c.translate(W/2,cy)
    if inn=='persp':                                # letters settle out of depth
        e=out5(a/(l['din']*1.5)); ang=math.radians(34*(1-e)-1.5*p); ca,sa=math.cos(ang),math.sin(ang); z=-260*(1-e); c.concat(skia.Matrix.MakeAll(1,0,0, 0,ca,40*(1-e), 0,-sa/1500.,1-z/1500.))
    c.scale(sc,sc); c.translate(-W/2,-cy)
    if out=='slide': c.translate(0,-46*in3(o))
    if out=='up': c.translate(0,-60*in3(o))
    # soft dark halo keeps contrast on any background
    def glyphs(paintf,halo=False):
        for r in rows:
            n=len(r['g']); extra=tr*(r['size']/150); x0=W/2-(r['w']+extra*(n-1))/2
            clip=inn=='mask' and not halo
            if clip: c.save(); c.clipRect(skia.Rect(0,r['base']-r['cap']-r['size']*.16,W,r['base']+r['size']*.25))
            for j,(ch,x,adv,w,col,k) in enumerate(r['g']):
                if ch==' ': continue
                if inn=='chars': u=(a-l['stag']*(k//2)*2)/l['din']; al=io(u*1.4); dy=0; dx=(1-out5(u))*-14; bl=(1-out3(u))*7
                elif inn=='words': u=(a-l['stag']*w)/l['din']; al=io(u*1.3); dy=(1-out5(u))*34; dx=0; bl=(1-out3(u))*5
                elif inn=='mask': u=(a-.10*rows.index(r)-.012*j)/l['din']; al=1. if u>0 else 0.; dy=(1-out5(u))*r['size']*1.05; dx=0; bl=0; 
                elif inn=='scale': u=a/l['din']; al=io(u*1.5); dy=dx=0; bl=(1-out3(u))*10
                else: u=a/l['din']; al=io(u*1.4); dy=dx=0; bl=(1-out3(u))*6
                if halo and inn=='mask': al=io(u*1.4); dy=0
                if out=='light': bl+=18*io(o)
                if al<=0: continue
                paintf(r,ch,x0+x+extra*j+dx,r['base']+dy,al*ga,bl,col)
            if clip: c.restore()
    if not plain and l['scrim']:
        def h(r,ch,x,y,al,bl,col): p_=skia.Paint(AntiAlias=True,Color=hx('#02040A',al*l['scrim']*.62),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,r['size']*.16+6)); c.drawString(ch,x,y+3,r['f'],p_)
        glyphs(h,True)
    def d(r,ch,x,y,al,bl,col):
        p_=skia.Paint(AntiAlias=True,Color=hx(C[col],al)); 
        if bl>.4: p_.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,bl))
        c.drawString(ch,x,y,r['f'],p_)
        if out=='light' and not plain: q=skia.Paint(AntiAlias=True,Color=hx('#FFE3B0',.7*al*io(o*2)),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,30)); c.drawString(ch,x,y,r['f'],q)
    if out!='sand' or plain: glyphs(d)
    c.restore()
def shade(c,t):
    for l in L:
        if l['shade'] and l['t0']-.3<t<l['t1']+l['dout']:
            k=io((t-l['t0']+.3)/.8)*(1-io((t-l['t1'])/l['dout'])); c.drawRect(skia.Rect(0,0,W,1150),skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0,0),skia.Point(0,1150)],[hx('#0A0710',l['shade']*k),hx('#0A0710',l['shade']*.95*k),hx('#0A0710',0)],[0,.55,1])))
def sand(arr,i,t):
    l=L[i]; o=(t-l['t1'])
    if l['out']!='sand' or not 0<=o<=l['dout']: return
    xs,ys,col,r1,n1,r2=sand_points(i); d=.45*(xs/W)*.7+.22*r1; u=np.maximum(0,o-d); life=l['dout']-d
    x=xs+n1*26*u+30*u*u*0; y=ys+900*u*u*(.6+.8*r2)+14*u; al=np.clip((life-u)/.30,0,1); s=np.where(u<=0,2,1)
    xi=x.astype(int); yi=y.astype(int)
    for dx in range(3):
        for dy in range(4):
            m=(xi+dx<W)&(yi+dy<H)&(xi+dx>=0)&((u<=0)|((dx<2)&(dy<3))); A=(al*255)[m]; Y,X=yi[m]+dy,xi[m]+dx; k=(al[m]*(.75+.25*r1[m]))[:,None]
            arr[Y,X,:3]=np.maximum(arr[Y,X,:3],(col[m]*k).astype(np.uint8)); arr[Y,X,3]=np.maximum(arr[Y,X,3],A.astype(np.uint8))
def moving(t): return any((l['t0']-.05<t<l['t0']+l['din']*1.3+l['stag']*12) or (l['t1']<=t<l['t1']+l['dout']+.05) for l in L)
def frame(f):
    """premultiplied RGBA; 4-tap 180-degree shutter while anything moves"""
    taps=[0,.125,.25,.375] if moving(f/FPS) else [0]; acc=np.zeros((H,W,4),np.float32)
    act=[i for i,l in enumerate(L) if l['t0']-.31<=(f+.4)/FPS and f/FPS<=l['t1']+l['dout']+.03]
    if not act: return acc
    for s in taps:
        t=(f+s)/FPS; sf=skia.Surface(W,H); c=sf.getCanvas(); c.clear(0); shade(c,t)
        for i in act: draw_line(c,i,t)
        a=np.array(sf.toarray(alphaType=skia.kPremul_AlphaType,colorType=skia.kRGBA_8888_ColorType))
        for i in act: sand(a,i,t)
        acc+=a
    return acc/len(taps)
def straight(a): al=a[...,3:]; o=a.copy(); o[...,:3]=np.where(al>0,a[...,:3]*255/np.maximum(al,1e-3),0); return np.clip(o+.5,0,255).astype(np.uint8)
def sheet():
    with open(f'{ROOT}/qa/typography_sheet.csv','w',newline='') as h:
        w=csv.writer(h); w.writerow('text,start_frame,settled_frame,exit_start_frame,end_frame,hold_s,in_style,out_style,start_y,end_y,start_scale,end_scale,tracking_px,opacity,easing,motion_blur,colour,sound_sync'.split(','))
        for l in L:
            t1=min(l['t1'],TOTAL/FPS); dy={'words':34,'mask':l['rows'][0][1]*1.05,'persp':40}.get(l['inn'],0); w.writerow([' / '.join(r[0].replace('|','') for r in l['rows']),round(l['t0']*FPS),round((l['t0']+l['din'])*FPS),round(t1*FPS),min(TOTAL,round((l['t1']+l['dout'])*FPS)),round(t1-l['t0'],2),l['inn'],l['out'],round(l['y']+dy),l['y'],l['scale'][0],l['scale'][1],f"{l['track'][0]}>{l['track'][1]}",'0>1>0','quint-out in / smoothstep out','180 deg, 4 taps while moving','+'.join(dict.fromkeys(C[r[3]] for r in l['rows'])),l['sfx']])
        for n,a,b in(('BODY.',96,150),('MONEY.',186,240),('MIND.',276,330)): w.writerow([n+' (3D sign on the wall)',750+a,750+a+28,'','','','3D emission + tracking','','','',1,1,'3D','0>1','smoothstep','-',C['ice'],'door opens'])
if __name__=='__main__':
    sheet()
    if '--frames' in sys.argv:
        from PIL import Image; os.makedirs('/tmp/bq/type',exist_ok=True)
        for f in map(int,sys.argv[sys.argv.index('--frames')+1].split(',')): Image.fromarray(straight(frame(f)),'RGBA').save(f'/tmp/bq/type/{f:04d}.png')
    else:
        out=f'{ROOT}/renders/scene_renders/text_layer.mkv'; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','ffv1','-level','3','-slices','9','-pix_fmt','bgra',out],stdin=subprocess.PIPE)
        for f in range(TOTAL): p.stdin.write(straight(frame(f)).tobytes())
        p.stdin.close(); p.wait(); print('text layer done')
