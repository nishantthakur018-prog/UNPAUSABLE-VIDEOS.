"""5-second test: hook (street, man vanishes) -> Daniel speaks to us. clip5.py [WAN=1 uses the moving street]"""
import numpy as np,cv2,subprocess,soundfile as sf,os,glob
from PIL import Image,ImageDraw,ImageFont;from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
W,H,F=720,1280,25;CUT=2.96;OFF=2.50;D=5.4;S=48000;R=np.random.default_rng(5);n=int(D*F);rd=lambda p:cv2.resize(cv2.imread(p),(1080,1890),interpolation=cv2.INTER_LANCZOS4).astype('f4')/255
A,E=rd('i/street.png'),rd('i/street_empty.png')
if os.environ.get('WAN'):
    c=cv2.VideoCapture('w_street.mp4');WV=[]
    while 1:
        ok,f=c.read()
        if not ok:break
        WV.append(f)
nz=lambda h,w,o:cv2.normalize(sum(cv2.resize(R.random((h*2**i//64+2,w*2**i//64+2)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)/2**i for i in range(o)),None,0,1,cv2.NORM_MINMAX)
FG=[nz(H,W*3,5),nz(H,W*3,6)];GR=[R.normal(0,1,(H,W)).astype('f4') for _ in range(9)];yy,xx=np.mgrid[:H,:W].astype('f4');VG=1-.38*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.3)*1.7,0,1)
def cam(im,z,dx=0,dy=0,rot=0):
    h,w=im.shape[:2];s=max(W/w,H/h)*z;M=cv2.getRotationMatrix2D((w/2,h/2),rot,s);M[0,2]+=W/2-w/2+dx;M[1,2]+=H/2-h/2+dy;return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
hand=lambda t,k:(k*(np.sin(t*1.7)+.5*np.sin(t*3.1+1)),k*(np.cos(t*1.3)+.5*np.sin(t*2.6)))
def fog(t,i,sp,lo):x=int(t*sp+80)%(2*W);return np.clip((FG[i][:,x:x+W]-lo)/(1-lo),0,1)
def rain(t,m,L,v,a,seed):
    q=np.random.default_rng(seed);im=np.zeros((H,W),'f4');X,Y,s=q.random(m)*W*1.1,q.random(m)*H,.6+.8*q.random(m)
    for x,y,k in zip(X,Y,s):
        yy_=(y+t*v*k)%(H+200)-100;x_=x-yy_*.05;cv2.line(im,(int(x_),int(yy_)),(int(x_-L*k*.05),int(yy_+L*k)),float(a*k),1,cv2.LINE_AA)
    return cv2.GaussianBlur(im,(3,3),0)
ft=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',44)
def txt(s,col=(255,255,255)):
    m=Image.new('RGBA',(W,H));d=ImageDraw.Draw(m);d.text((W/2,H*.755),s,font=ft,fill=col+(255,),anchor='mm');a=np.asarray(m).astype('f4')/255;sh=cv2.GaussianBlur(a[...,3],(0,0),7);return a[...,2::-1]*a[...,3:],a[...,3:],np.clip(sh*1.5,0,.8)[...,None]
C=[(0.0,.95,txt('Every night')),(1.2,2.86,txt('at 3:17',(255,181,71))),(3.02,4.1,txt('someone in my town')),(4.12,5.4,txt('disappears',(255,181,71)))]
dark=[(1.55,1.63),(2.18,2.26),(2.34,2.42),(OFF,2.70)]
p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 15 -preset slow -pix_fmt yuv420p c5v.mp4'.split(),stdin=subprocess.PIPE)
for i in range(n):
    t=i/F
    if t<CUT:
        z=1.05+.13*(t/CUT)**1.2;hx,hy=hand(t,1.6)
        src=E if t>=OFF else (cv2.resize(WV[min(int(t*24*.9),len(WV)-1)],(1080,1872),interpolation=cv2.INTER_LANCZOS4).astype('f4')/255 if os.environ.get('WAN') else A)
        x=cam(src,z,hx,hy-14*z);l=cv2.GaussianBlur(x.max(2),(0,0),60)[...,None]
        x=x+(fog(t,0,34,.35)*.5+fog(t,1,-60,.45)*.35*np.clip(yy/H*1.6-.5,0,1))[...,None]*(.10*np.array([.80,.62,.50])+l*np.array([.45,.62,.80])*.42)
        x+=(rain(t,420,30,1500,.30,1)+rain(t,60,75,2300,.20,2))[...,None]*(.12+l*1.1)*np.array([.9,.9,.95])
        k=.17 if any(a<=t<b for a,b in dark) else (.93+.07*np.sin(t*41))
        if k<.5:x=x*k*np.array([1.5,1.05,.65])+np.array([.022,.012,.006])
        else:x=x*k
    else:
        u=t-CUT;f=min(88+round((u+.02)*25),max(int(os.path.basename(q)[:4]) for q in glob.glob('k2/[0-9]*.png')));im=cv2.imread(f'k2/{f:04d}.png').astype('f4')/255
        hx,hy=hand(t,2.0);x=cam(im,1.36+.05*u/2.4,hx-14,hy+118,.25*np.sin(t*.9));l=cv2.GaussianBlur(x.max(2),(0,0),50)[...,None]
        x=x*(1+.035*np.sin(t*9)*np.clip(1-xx/W*1.3,0,1)[...,None])+fog(t,0,22,.4)[...,None]*l*.05*np.array([1,.9,.8])
    x=np.maximum(x,0);b=cv2.GaussianBlur(np.maximum(x-.62,0),(0,0),16);x=x+b*np.array([.45,.6,.8])*1.2;x=x*VG[...,None];x=x/(1+.12*x)*1.1;x=np.clip(x,0,1);x=x*x*(3-2*x)*.35+x*.65
    x+=(GR[i%9]*.018*(1-.5*x.mean(2)))[...,None]
    for a,b_,(c,al,sh) in C:
        if a<=t<b_:e=min(1,(t-a)/.12);x=x*(1-sh*e*.55);x=x*(1-al*e)+c*e
    p.stdin.write((np.clip(x,0,1)*255).astype('u1').tobytes())
    if i in(0,25,60,64,76,90,105,130):cv2.imwrite(f'c_{i:03d}.png',(np.clip(x,0,1)*255).astype('u1'))
p.stdin.close();p.wait()
N=int(D*S);T=lambda d:np.arange(int(d*S))/S;bp=lambda x,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=S,output='sos'),x);M=np.zeros((N,2))
def put(a,s,v=1):
    a=np.atleast_2d(a.T).T;j=int(s*S);a=a[:N-j];M[j:j+len(a)]+=a*v
v,sr=sf.read('v3.wav');v=resample_poly(v,S,sr);v*=.13/np.sqrt((v[abs(v)>.01]**2).mean());v=sosfilt(butter(2,80,'high',fs=S,output='sos'),v)
def ir(d,k,lo,hi):x=R.standard_normal((int(d*S),2))*np.exp(-T(d)*k)[:,None];x=np.stack([bp(x[:,i],lo,hi) for i in(0,1)],1);return x/np.sqrt((x**2).sum(0))
def wet(a,q,k):a=np.concatenate([a,np.zeros(int(.8*S))]);return a[:,None]+k*np.stack([fftconvolve(a,q[:,i])[:len(a)] for i in(0,1)],1)
sm=lambda a:a*np.minimum(1,np.minimum(np.arange(len(a)),np.arange(len(a))[::-1])/480)
ST,RM=ir(1.8,3,250,3000),ir(.35,17,200,5000);put(wet(sm(v[int(.03*S):int(2.86*S)]),ST,.10),.03);put(wet(sm(v[int(3.52*S):int(5.97*S)]),RM,.16),CUT+.02)
s,_=sf.read('/home/user/UNPAUSABLE-VIDEOS./THE_TOWN_THAT_WASNT_THERE/shared/audio/siren_317.wav');x=s[int(2.55*S):int((2.55+OFF)*S)].copy();x[-500:]*=np.linspace(1,0,500)[:,None];put(x,0,.30)
ra=np.stack([bp(R.standard_normal(N),900,8000)+.8*bp(R.standard_normal(N),200,900) for _ in(0,1)],1);wi=np.stack([bp(R.standard_normal(N),60,280) for _ in(0,1)],1);tt=np.arange(N)/S;o=np.interp(tt,[0,OFF,OFF+.02,2.68,2.72,CUT,CUT+.02,D],[1,1,.12,.12,1,1,.32,.32])[:,None];M+=(ra*.022+wi*.075)*o
for a,b in dark:z=T(b-a+.03);put(bp(np.tanh(4*np.sin(2*np.pi*60*z))*.5+R.standard_normal(len(z))*.4,300,6500)*np.hanning(len(z))**.4,a,.12)
z=T(2.4);put(np.sin(2*np.pi*(38*z+30*(1-np.exp(-z*20))/20))*np.exp(-z*2)*np.minimum(1,z*400),OFF,.42)
z=T(D-CUT);e=np.minimum(1,z/1.2);put(sum(np.sin(2*np.pi*f*z+i)*.5**(i*.5) for i,f in enumerate((55,55.4,82.4,87.3,110.3)))*e*.018,CUT);put(np.sin(2*np.pi*120*z)*.0035+np.sin(2*np.pi*60*z)*.006,CUT)
import pyloudnorm as pl;m=M*10**((-15-pl.Meter(S).integrated_loudness(M))/20);k=np.abs(m).max();m=np.tanh(m*1.0/.86)*.86 if k>.86 else m;m[-1200:]*=np.linspace(1,0,1200)[:,None];sf.write('c5.wav',m,S)
os.system('ffmpeg -v error -y -i c5v.mp4 -i c5.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart c5.mp4');print('peak',round(20*np.log10(abs(m).max()),1))
