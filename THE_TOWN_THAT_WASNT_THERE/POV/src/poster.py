"""Poster with the eyes from The Eyes film. poster.py <frame of the film at 10.6 s>"""
import sys
FD="../BRAINQUAKE_BLIND_SPOT/film52/src/fonts/"
import numpy as np;from PIL import Image,ImageDraw,ImageFont,ImageFilter;r=np.random.default_rng(4);W,H=1080,1500
f=lambda n,s:ImageFont.truetype(FD+n+'.ttf',s);paper=Image.new('RGB',(W,H),(206,196,172));d=ImageDraw.Draw(paper);ink=(26,23,22);red=(122,24,20)
def mid(t,y,ft,c,sp=0):
    w=sum(d.textlength(q,ft)+sp for q in t)-sp;x=(W-w)/2
    for q in t:d.text((x,y),q,c,ft);x+=d.textlength(q,ft)+sp
mid('MISSING',50,f('space-grotesk-700',212),red,6);_e=Image.open(sys.argv[1]).convert('L').crop((215,760,875,1090)).resize((720,360),3);ph=Image.new('L',(720,812),4);_m=np.zeros((360,720));_m[40:320,50:670]=255;_m=Image.fromarray(_m.astype('uint8')).filter(ImageFilter.GaussianBlur(26));ph.paste(_e,(0,225),_m);a=np.asarray(ph,float);a=np.clip((a-a.min())/(np.percentile(a,99.5)-a.min()),0,1)**.85*215+18;a+=r.normal(0,11,a.shape);ph=Image.fromarray(np.clip(a,0,255).astype('uint8')).convert('RGB');ph=Image.blend(ph,Image.new('RGB',ph.size,(190,176,146)),.14);paper.paste(ph,(180,300));d.rectangle((180,300,899,1111),outline=ink,width=4)
mid('YOU',1118,f('space-grotesk-700',132),ink,8);mid('MISSING SINCE:',1276,f('inter-600',50),ink,5);mid('TOMORROW',1326,f('space-grotesk-700',136),red,4)
p=np.asarray(paper,float);n=np.asarray(Image.fromarray((r.random((150,108))*255).astype('uint8')).resize((W,H),3),float)/255;n2=np.asarray(Image.fromarray((r.random((40,29))*255).astype('uint8')).resize((W,H),3),float)/255;p*=(.80+.16*n+.12*n2)[...,None];yy,xx=np.mgrid[0:H,0:W];e=np.minimum(np.minimum(xx,W-xx),np.minimum(yy,H-yy));p*=(.72+.28*np.clip(e/90,0,1))[...,None]
for x in(361,722):p*=(1-.13*np.exp(-((xx-x-6*np.sin(yy/140))/3)**2))[...,None]
p*=(1-.15*np.exp(-((yy-752)/3)**2))[...,None];Image.fromarray(np.clip(p+r.normal(0,3,p.shape),0,255).astype('uint8')).save('POV/assets/poster.png')
