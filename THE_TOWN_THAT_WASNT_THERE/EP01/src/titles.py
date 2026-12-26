"""Puts the words on the picture and joins it with the sound. titles.py <frames> <out.mp4> <first s> <last s> [width] ; STEP=2 for half the frames"""
import sys,os,json,subprocess,numpy as np;from PIL import Image,ImageDraw,ImageFont,ImageFilter
FR,OUT,A,B=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]);W=int(sys.argv[5]) if len(sys.argv)>5 else 720;H=W*16//9;K=W/1080;ST=int(os.environ.get('STEP',1));FD='../BRAINQUAKE_BLIND_SPOT/film52/src/fonts/'
fo=lambda n,s:ImageFont.truetype(FD+n+'.ttf',max(6,round(s*K)));BIG,CAP,MONO=(lambda s:fo('space-grotesk-700',s)),(lambda s:fo('inter-600',s)),(lambda s:fo('ibm-plex-mono-600',s));WH,AM=(237,244,250),(255,181,71)
L=json.load(open('EP01/audio/lines.json'));ss=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))));env=lambda a,b,t,i=.18,o=.18:ss(a,a+i,t)*(1-ss(b-o,b,t))
def words(d,lay,y,f,a,sp=0):                       # one centred row: [(text,colour),...]
    w=sum(sum(d.textlength(c,f)+sp for c in s) for s,_ in lay)-sp;x=(W-w)/2
    for s,c in lay:
        for q in s:d.text((x,y*K),q,(*c,int(255*a)),f);x+=d.textlength(q,f)+sp
CAPS=[('n2',['how he got here']),('s1',["shouldn't"]),('d1',['tonight?']),('s2',['someone is gone.']),('n3',['joke']),('n4',['clock']),('d2',['he go?']),('s3',['Who?']),('d3',['under the light!']),('s4',['nobody']),('n5',['poster']),('n6',[]),('n7',['Tomorrow.'])]
def over(t):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    a=env(-.5,3.5,t,.001,.05) if t<4 else 0
    if a:
        words(d,[('EVERY NIGHT AT 3:17',WH)],1330,BIG(80),a,1*K);words(d,[('SOMEONE DISAPPEARS',AM)],1426,BIG(80),a)
    a=env(4.3,6.4,t,.1,.25)
    if a:words(d,[('7 MINUTES EARLIER',WH)],300,MONO(58),a,6*K)
    a=env(37.5,39.0,t,.3,.05)
    if a:words(d,[('PART 2: HE TRIES TO LEAVE',WH)],292,MONO(46),a,3*K)
    for i,k in CAPS:
        l=next(x for x in L if x['id']==i);a=env(l['t']-.05,l['t']+l['d']+(.22 if i!='n7' else .5),t,.10,.12)
        if a<=0:continue
        s=l['text'].replace('three seventeen','3:17');f=CAP(58);ws=s.split(' ');rows=[]
        while ws:
            r=[ws.pop(0)]
            while ws and d.textlength(' '.join(r+[ws[0]]),f)<840*K:r.append(ws.pop(0))
            rows.append(' '.join(r))
        for n,r in enumerate(rows):
            lay=[(r,WH)]
            for q in k:
                if q in r:j=r.index(q);lay=[(r[:j],WH),(q,AM),(r[j+len(q):],WH)]
            words(d,lay,1440+n*76,f,a)
    sh=Image.new('RGBA',(W,H),(0,0,0,0));sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(9*K)).point(lambda v:min(255,int(v*1.5))));return Image.alpha_composite(sh,im) if im.getbbox() else None
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(30/ST),'-i','-','-ss',str(A),'-t',str(B-A),'-i','EP01/audio/mix.wav','-map','0:v','-map','1:a','-r','30','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT],stdin=subprocess.PIPE);miss=0
    for i in range(round(A*30),round(B*30),ST):
        f=f'{FR}/{i:05d}.jpg'
        if os.path.exists(f):last=Image.open(f).convert('RGB').resize((W,H),Image.LANCZOS)
        else:miss+=1
        o=over(i/30);x=last.copy();o and x.paste(o,(0,0),o);p.stdin.write(x.tobytes())
    p.stdin.close();p.wait();print('frames missing:',miss)
