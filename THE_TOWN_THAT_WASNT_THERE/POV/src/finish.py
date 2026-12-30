"""finish.py <k> <exr> <out.png> : fog, rain, colour, glow, words"""
import sys,json,numpy as np,cv2;sys.path.insert(0,'shared');import post,OpenImageIO as oi
from PIL import Image,ImageDraw,ImageFont
k=int(sys.argv[1]);f=oi.ImageInput.open(sys.argv[2]);ch,px,s=[],[],0
while f.seek_subimage(s,0):sp=f.spec();ch+=list(sp.channelnames);px.append(np.array(f.read_image(format='float')).reshape(sp.height,sp.width,-1));s+=1
px=np.concatenate(px,2);g=lambda q:px[:,:,[j for j,x in enumerate(ch) if q in x][0]];rgb=np.stack([g('Combined.'+q) for q in 'RGB'],2);J=json.load(open(sys.argv[2]+'.json'));c=J['cam'];cv=tuple(np.array(x) for x in c[:4])+(c[4],)
RED=(1,.10,.045);fog=[(p,RED,w*{'lamp':.62,'far':.30,'diner':.12}.get(n,0)) for p,w,n in J['fog']]
kw={1:dict(dens=.026,exp=1.05),2:dict(inside=3,rain=0,dens=.012,exp=1.5),3:dict(inside=60,rain=0,exp=1.5),4:dict(dens=.012,rain=.3,exp=1.35)}[k]
im=post.finish(rgb,g('Mist')*90,cv,fog,3.2,fogc=(.010,.013,.024),**kw).astype('f4')/255
im=np.clip(im,0,1);im=im*.45+im*im*(3-2*im)*.55;y=im.mean(2,keepdims=True);im=np.clip(y+(im-y)*1.15,0,1);H,W=im.shape[:2]
T={1:('SOMEONE ','DISAPPEARS'),2:('TIME ','STOPS'),3:('EVERY NIGHT AT ','3:17'),4:('THE NEXT ONE IS ','YOU')}[k];_s=int(W*.088)
while ImageFont.truetype('POV/assets/p8.ttf',_s).getlength(''.join(T))>W*.86:_s-=1
ft=ImageFont.truetype('POV/assets/p8.ttf',_s);m=Image.new('RGBA',(W,H));d=ImageDraw.Draw(m);w=d.textlength(''.join(T),ft);x=(W-w)/2;yy=H*.755
for t,cl in zip(T,((255,255,255,255),(255,59,42,255))):d.text((x,yy),t,cl,ft,anchor='lm',stroke_width=int(W*.007),stroke_fill=(8,6,8,255));x+=d.textlength(t,ft)
a=np.asarray(m).astype('f4')/255;im=im*(1-a[...,3:])+a[...,:3]*a[...,3:];cv2.imwrite(sys.argv[3],(im[:,:,::-1]*255).astype('u1'))
