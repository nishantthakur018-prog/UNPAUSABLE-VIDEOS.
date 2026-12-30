"""Finishing + assembly.  python scene_transitions.py post s2 | endcard | assemble [--preview]
post: adds light-shaft layer, bloom, vignette and fine grain -> renders/scene_renders/<scene>.mp4 (each scene stays its own file)
assemble: FFmpeg cross-dissolves the scene files, overlays the text layer, adds the mix -> renders/final"""
import cv2,numpy as np,os,sys,subprocess,glob
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR=f'{ROOT}/renders/scene_renders'; W,H=1080,1920
LEN=dict(s1=165,s2=330,s3=330,s4=480,s5=480,s6=465,s7=90); START=dict(s1=0,s2=5,s3=15,s4=25,s5=40,s6=55,s7=70); DIS=dict(s2=.5,s3=1.,s4=1.,s5=1.,s6=1.,s7=.5)
hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)     # BGR
def writer(p): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','11','-preset','veryfast','-threads','2','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',p],stdin=subprocess.PIPE)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VIG=1-.20*np.clip((np.hypot((xx-W/2)/(W*.72),(yy-H/2)/(H*.62))-.55)/.75,0,1)[...,None]**1.6
def finish(a,seed,bloom=.34,gain=1.,grain=1.7):
    a=a*gain; q=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA); b=np.clip(q-105,0,None)*1.25; b=.55*cv2.GaussianBlur(b,(0,0),7)+.45*cv2.GaussianBlur(b,(0,0),26); b=cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)*bloom
    a=255-(255-np.clip(a,0,255))*(255-np.clip(b,0,255))/255; a=a*VIG; g=np.random.RandomState(seed).normal(0,grain,(H,W,1)).astype(np.float32); return np.clip(a+g*(.55+.45*np.clip(a.mean(2,keepdims=True)/90,0,1))+.5,0,255).astype(np.uint8)
def grade(s,f):
    if s=='s5': return 1+.55*max(0,1-f/190)          # lift the night a little so phones can read it
    if s=='s4': return 1.06
    return 1.
def comp(s,f,src='/tmp/bq'):
    a=cv2.imread(f'{src}/{s}/{f:04d}.png').astype(np.float32)
    if a.shape[0]!=H: a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)
    p=f'{src}/{s}_beam/{f:04d}.png'
    if os.path.exists(p): b=cv2.imread(p,cv2.IMREAD_UNCHANGED).astype(np.float32)/257; b=cv2.GaussianBlur(b,(0,0),1.6); b=np.clip(cv2.resize(b,(W,H),interpolation=cv2.INTER_CUBIC),0,255); a=255-(255-a)*(255-b)/255
    return finish(a,f*7+ord(s[1]),gain=grade(s,f))
def post(s):
    miss=[f for f in range(LEN[s]) if not os.path.exists(f'/tmp/bq/{s}/{f:04d}.png')]
    if miss: sys.exit(f'{s}: {len(miss)} frames missing, first {miss[0]}')
    w=writer(f'{SR}/{s}.mp4'); [w.stdin.write(comp(s,f).tobytes()) for f in range(LEN[s])]; w.stdin.close(); assert w.wait()==0; print(s,'finished')
def end_frame(f):
    t=f/30; o=lambda u:1-(1-min(1,max(0,u)))**4; e=lambda u:(lambda q:q*q*(3-2*q))(min(1,max(0,u)))
    r=np.hypot((xx-W/2)/900,(yy-700)/900)[...,None]; a=hx('#071321')*np.clip(1.25-r,0,1)+hx('#080B12')*np.clip(r,0,1)*.6; a=a*e(t/.4)
    def scr(a,im,cx,cy,k):
        h,w=im.shape[:2]; x,y=int(cx-w/2),int(cy-h/2); x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h); s=a[y0:y1,x0:x1]; a[y0:y1,x0:x1]=255-(255-s)*(255-np.clip(im[y0-y:y1-y,x0-x:x1-x]*k,0,255))/255
    s=int(690*(1.07-.07*o(t/1.3))+4*t); b=cv2.resize(BRAIN,(s,s),interpolation=cv2.INTER_AREA); scr(a,b,W/2,610,e(t/.55)*(1+.9*np.exp(-t/.22)))
    m=WORD*np.clip((o((t-.30)/.9)*1300-np.abs(np.arange(1080)-540)*1.0)/120,0,1)[None,:,None]; scr(a,m.astype(np.float32),W/2,945,e((t-.30)/.4))
    u=o((t-.65)/1.0)
    if u>0:
        L=np.exp(-(np.abs(xx[1015:1050]-W/2)/(300*u+1))**4)*np.exp(-((yy[1015:1050]-1032)/1.3)**2); G=np.exp(-(np.abs(xx[985:1080]-W/2)/(260*u+1))**2)*np.exp(-((yy[985:1080]-1032)/16)**2)*.20; a[985:1080]+=G[...,None]*hx('#35D9E8'); a[1015:1050]+=L[...,None]*hx('#35D9E8')*.9
    return finish(a*(1-e((t-2.55)/.42)),f,bloom=.2,grain=1.2)
def endcard():
    global BRAIN,WORD; BRAIN=cv2.imread(f'{ROOT}/assets/logo/brainquake_logo.png').astype(np.float32); y,x=np.mgrid[-1:1:1024j,-1:1:1024j]; BRAIN=np.clip(BRAIN-6,0,255)*np.clip((1.02-np.maximum(abs(x),abs(y)))/.14,0,1)[...,None].astype(np.float32); WORD=cv2.imread(f'{ROOT}/assets/logo/brainquake_wordmark_from_endcard.png').astype(np.float32)
    w=writer(f'{SR}/s7.mp4'); [w.stdin.write(end_frame(f).tobytes()) for f in range(LEN['s7'])]; w.stdin.close(); w.wait(); print('end card done')
def assemble(out,src=SR):
    S=list(LEN); a=['ffmpeg','-v','error','-stats','-y']
    for s in S: a+=['-i',f'{src}/{s}.mp4']
    a+=['-i',f'{SR}/text_layer.mkv','-i',f'{ROOT}/assets/audio/final_mix.wav']; fc=''; last='0:v'
    for i,s in enumerate(S[1:],1): fc+=f"[{last}][{i}:v]xfade=transition=fade:duration={DIS[s]}:offset={START[s]}[x{i}];"; last=f'x{i}'
    fc+=f"[{last}][7:v]overlay=format=auto:shortest=0,scale=out_color_matrix=bt709:in_color_matrix=bt709,format=yuv420p[v]"
    a+=['-filter_complex',fc,'-map','[v]','-map','8:a','-t','73','-r','30','-c:v','libx264','-profile:v','high','-crf','16','-preset','slow','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart',out]; subprocess.run(a,check=True); print(out)
if __name__=='__main__':
    c=sys.argv[1]
    if c=='post': [post(s) for s in sys.argv[2:]]
    if c=='endcard': endcard()
    if c=='assemble': assemble(sys.argv[2] if len(sys.argv)>2 else f'{ROOT}/renders/final/BRAINQUAKE_NEW_YEAR_2027_1080x1920.mp4')
