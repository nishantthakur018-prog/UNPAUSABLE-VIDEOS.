import cv2,numpy as np,sys,os,glob
from PIL import Image,ImageDraw,ImageFont
Y=(255,214,64);WH=(255,255,255);RD=(255,72,60);CY=(110,225,255)
CAP=[(-4,38,[('SOMEONE CALLED THIS ELEVATOR',WH,58)]),(40,74,[('FROM THE BOTTOM',WH,78),('OF THE OCEAN',Y,96)]),(82,130,[('NOBODY LIVES',WH,84),('DOWN THERE',Y,96)]),
(142,204,[('332 METRES',CY,104),('DEEPEST SCUBA DIVE EVER',WH,60)]),(214,260,[('1,000 METRES',CY,104),('THE LAST SUNLIGHT IS GONE',WH,58)]),(276,340,[('3,800 METRES',CY,104),('THE TITANIC',WH,84)]),
(356,412,[('PRESSURE NOW: OVER',WH,64),('1,000x THE SURFACE',Y,80)]),(430,474,[('THE BOTTOM',WH,100),('NOBODY IS HERE',Y,78)]),(500,546,[('SO WHO IS KNOCKING?',RD,78)]),(560,586,[('WAIT...',WH,110)]),(592,626,[("THERE'S ONE MORE BUTTON",WH,60),('THE CENTRE OF THE EARTH',RD,62)]),(629,640,[('IT KEEPS GOING DOWN',WH,76)])]
F=lambda s:ImageFont.truetype('p8.ttf',s)
def layer(L,base):
    im=Image.new('RGBA',(1080,1920));d=ImageDraw.Draw(im);y=base
    for t,c,s in L:
        f=F(s)
        while d.textlength(t,font=f)>960:s-=2;f=F(s)
        d.text((540,y),t,font=f,fill=c+(255,),anchor='mm',stroke_width=max(5,s//11),stroke_fill=(0,0,0,235));y+=int(s*1.12)
    a=np.asarray(im).astype(np.float32);sh=cv2.GaussianBlur(a[...,3],(0,0),14)*.55;return a,sh
C=[(a,b)+layer(L,1580 if a<72 else 400 if a==500 else 1390) for a,b,L in CAP]
yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32);vg=1-.42*np.clip((((xx-540)/760)**2+((yy-960)/1250)**2),0,1)**1.6
def do(p,out):
    f=int(os.path.basename(p)[1:5]);r=np.random.default_rng(f);a=cv2.imread(p).astype(np.float32);a=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
    a+=(a-cv2.GaussianBlur(a,(0,0),1.6))*.55;q=cv2.resize(np.clip(a,0,255),(270,480),interpolation=cv2.INTER_AREA);b=np.clip(q-150,0,105)*1.6;b=cv2.GaussianBlur(b,(0,0),6)*.5+cv2.GaussianBlur(b,(0,0),22)*.6;b=cv2.resize(b,(1080,1920));a=np.clip(a,0,255);a=255-(255-a)*(1-np.clip(b,0,255)/255*.55)
    a[...,2]=cv2.warpAffine(a[...,2],np.float32([[1.0012,0,-.65],[0,1.0012,-1.1]]),(1080,1920),borderMode=cv2.BORDER_REPLICATE)
    a=255*np.power(np.clip(a,0,255)/255,.80)*1.04
    a*=vg[...,None];g=cv2.resize(r.normal(0,1,(1280,720)).astype(np.float32),(1080,1920));a+=(g*(3.2+3.5*np.exp(-((a.mean(2)-70)/70)**2)))[...,None]
    if f>=627:a*=max(0,.55-.05*(f-627)) if f>=627 else 1
    for s,e,t,sh in C:
        if s<=f<e:
            k=min(1,(f-s+1)/4)*min(1,(e-f)/3) if e<640 else min(1,(f-s+1)/3);a*=(1-sh/255*k)[...,None];al=t[...,3:]/255*k;a=a*(1-al)+t[...,2::-1]*al
    cv2.imwrite(out,np.clip(a,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':
    src,dst,k,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);os.makedirs(dst,exist_ok=True)
    for p in sorted(glob.glob(src+'/f*.jpg'))[k::n]:do(p,f'{dst}/{os.path.basename(p)}')
