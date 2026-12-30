import cv2,numpy as np,sys,os,glob
from PIL import Image,ImageDraw,ImageFont
Y=(255,214,64);WH=(255,255,255);RD=(255,72,60);CY=(110,225,255)
CAP=[(-4,40,[('WHAT IS AT',WH,84),("EARTH'S CENTRE?",Y,92)]),(44,100,[('2,890 KM DOWN',CY,96),('THE CORE BEGINS',WH,70)]),(104,170,[('AN OCEAN OF',WH,80),('LIQUID IRON',(255,140,40),100)]),(176,240,[('4,500 TO 5,500 °C',(255,140,40),84),('AND IT NEVER STOPS MOVING',WH,56)]),(244,282,[('SOMETHING SOLID',WH,80),('IS COMING',RD,92)]),(290,350,[('5,150 KM',CY,110),('THE CORE TURNS SOLID',WH,66)]),(356,410,[('3.6 MILLION TIMES',CY,80),('THE AIR PRESSURE',WH,72)]),(416,462,[('AS HOT AS THE',WH,72),('SURFACE OF THE SUN',Y,76)]),(470,502,[('6,371 KM',CY,110),('THE CENTRE',WH,80)]),(506,548,[('YOU WEIGH',WH,84),('NOTHING HERE',Y,96)]),(552,588,[('EARTH PULLS YOU',WH,76),('FROM EVERY SIDE',Y,76)]),(592,628,[("IT'S MOVING AGAIN",WH,80)]),(632,662,[('NOW EVERYTHING',WH,76),('FALLS UP',RD,104)]),(664,690,[('WE NEVER TURNED AROUND',WH,64),('SO WHY IS IT COUNTING UP?',Y,62)])]
F=lambda s:ImageFont.truetype('p8.ttf',s)
def layer(L,base):
    im=Image.new('RGBA',(1080,1920));d=ImageDraw.Draw(im);y=base
    for t,c,s in L:
        f=F(s)
        while d.textlength(t,font=f)>960:s-=2;f=F(s)
        d.text((540,y),t,font=f,fill=c+(255,),anchor='mm',stroke_width=max(5,s//11),stroke_fill=(0,0,0,235));y+=int(s*1.12)
    a=np.asarray(im).astype(np.float32);sh=cv2.GaussianBlur(a[...,3],(0,0),14)*.55;return a,sh
C=[(a,b)+layer(L,1390) for a,b,L in CAP]
yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32);vg=1-.42*np.clip((((xx-540)/760)**2+((yy-960)/1250)**2),0,1)**1.6
def do(p,out):
    f=int(os.path.basename(p)[1:5]);r=np.random.default_rng(f);a=cv2.imread(p).astype(np.float32);a=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
    a+=(a-cv2.GaussianBlur(a,(0,0),1.6))*.55;q=cv2.resize(np.clip(a,0,255),(270,480),interpolation=cv2.INTER_AREA);b=np.clip(q-150,0,105)*1.6;b=cv2.GaussianBlur(b,(0,0),6)*.5+cv2.GaussianBlur(b,(0,0),22)*.6;b=cv2.resize(b,(1080,1920));a=np.clip(a,0,255);a=255-(255-a)*(1-np.clip(b,0,255)/255*.55)
    a[...,2]=cv2.warpAffine(a[...,2],np.float32([[1.0012,0,-.65],[0,1.0012,-1.1]]),(1080,1920),borderMode=cv2.BORDER_REPLICATE)
    a=255*np.power(np.clip(a,0,255)/255,.80)*1.04
    a*=vg[...,None];g=cv2.resize(r.normal(0,1,(1280,720)).astype(np.float32),(1080,1920));a+=(g*(3.2+3.5*np.exp(-((a.mean(2)-70)/70)**2)))[...,None]
    for s,e,t,sh in C:
        if s<=f<e:
            k=min(1,(f-s+1)/4)*min(1,(e-f)/3) if e<690 else min(1,(f-s+1)/3);a*=(1-sh/255*k)[...,None];al=t[...,3:]/255*k;a=a*(1-al)+t[...,2::-1]*al
    cv2.imwrite(out,np.clip(a,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':
    src,dst,k,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);os.makedirs(dst,exist_ok=True)
    for p in sorted(glob.glob(src+'/f*.jpg'))[k::n]:do(p,f'{dst}/{os.path.basename(p)}')
