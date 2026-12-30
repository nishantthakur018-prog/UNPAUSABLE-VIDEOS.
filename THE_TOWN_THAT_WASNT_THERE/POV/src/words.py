"""Big words on the picture + sound. words.py <frames> <out.mp4> <first s> <last s> [width]. No narrator: only what people say, two short cards and the end card."""
import sys,os,json,subprocess;from PIL import Image,ImageDraw,ImageFont,ImageFilter
FR,OUT,A,B=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]);W=int(sys.argv[5]) if len(sys.argv)>5 else 720;H=W*16//9//2*2;K=W/1080;T=json.load(open('POV/src/time.json'));END=T['end']
fo=lambda s:ImageFont.truetype('POV/assets/p8.ttf',max(6,round(s*K)));WH,RD,AM=(255,255,255),(255,59,42),(255,190,92);ss=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))))
L={l['id']:l for l in T['lines']};s1,d1,s2,d2,s3=(L[k] for k in('s1','d1','s2','d2','s3'));e=lambda l:l['t']+l['d']
# start, end, rows, red word, colour, y, size   (he says = white, you say = amber)
C=[(0.0,2.9,['WATCH THE MAN'],'WATCH',WH,1330,96),(4.0,6.1,['7 MINUTES EARLIER'],'',WH,330,72),
(s1['t'],e(s1)+.2,["YOU SHOULDN'T","BE HERE TONIGHT"],"SHOULDN'T",WH,1310,88),(d1['t'],e(d1)+.15,['WHAT HAPPENS','TONIGHT?'],'',AM,1310,88),
(s2['t'],s2['t']+2.55,['AT 3:17…'],'3:17',WH,1310,112),(s2['t']+2.75,s2['t']+4.35,['THE SIREN SOUNDS'],'SIREN',WH,1310,88),(s2['t']+4.7,e(s2)+.1,['THEN SOMEONE','IS GONE'],'GONE',WH,1310,96),
(d2['t'],e(d2)+.15,['WHERE DID','HE GO?'],'',AM,1310,96),(s3['t'],s3['t']+1.25,['WHO?'],'WHO?',WH,1310,150),(END+.25,99,['TO BE','CONTINUED'],'',WH,860,120)]
def over(t):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    for a,b,rows,red,col,y,s in C:
        if not a-.02<=t<b:continue
        k=(1 if a==0 else ss(a-.02,a+.12,t))*(1-ss(b-.12,b,t));f=fo(s*(1 if a==0 else .86+.14*ss(a-.02,a+.14,t)));q=int(255*k)
        while max(d.textlength(r,f) for r in rows)>.88*W:s*=.97;f=fo(s)
        for n,r in enumerate(rows):
            x=(W-d.textlength(r,f))/2;yy=(y+n*s*1.12)*K;bits=[(r,col)]
            if red and red in r:i=r.index(red);bits=[(r[:i],col),(red,RD),(r[i+len(red):],col)]
            for w,c in bits:
                if w:d.text((x,yy),w,(*c,q),f,stroke_width=max(1,round(7*K)),stroke_fill=(6,7,12,q));x+=d.textlength(w,f)
    if not im.getbbox():return None
    sh=Image.new('RGBA',(W,H),(0,0,0,0));sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(12*K)).point(lambda v:int(v*.7)));return Image.alpha_composite(sh,im)
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-ss',str(A),'-t',str(B-A),'-i','POV/audio/mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-crf',os.environ.get('CRF','17'),'-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT],stdin=subprocess.PIPE);miss=0;last=Image.new('RGB',(W,H))
    for i in range(round(A*30),round(B*30)):
        f=f'{FR}/{i:05d}.jpg'
        if i/30>=END:last=Image.new('RGB',(W,H))
        elif os.path.exists(f):last=Image.open(f).convert('RGB').resize((W,H),Image.LANCZOS)
        else:miss+=1
        o=over(i/30);x=last.copy();o and x.paste(o,(0,0),o);p.stdin.write(x.tobytes())
    p.stdin.close();p.wait();print('frames missing:',miss)
