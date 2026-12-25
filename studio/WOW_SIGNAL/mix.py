# BRAINQUAKE / THE WOW! SIGNAL: original score, sound design and final mix.  mix.py <scratch> <stem|mix>
import sys,json,os,numpy as np,soundfile as sf
from scipy.signal import resample_poly,oaconvolve,butter,sosfilt,sosfiltfilt
S,what=sys.argv[1],sys.argv[2]; SR=48000; I=json.load(open(S+'/info.json')); Q=json.load(open('film/cues.json')); D=Q['dur']; N=int(D*SR)+SR; os.makedirs(S+'/stem',exist_ok=True)
sh={s['id']:s for s in I['shots']}; cu={c['id']:c for c in Q['cues']}; ch={k:v for k,v in Q['chapters'].items()}
A=lambda i,o=0:sh[i]['a']+o; C=lambda i,o=0:cu[i]['t']+o; ZZ=lambda i,o=0:cu[i]['t']+cu[i]['d']+o
rng=np.random.default_rng(1977); db=lambda x:10**(x/20); hz=lambda m:440*2**((m-69)/12)
f_=lambda k,f,o=2:butter(o,f,k,fs=SR,output='sos'); filt=lambda x,k,f,o=2:sosfilt(f_(k,f,o),x,axis=0)
def ad(b,x,t,g=1,pan=0):
    i=int(t*SR); j=0
    if i<0: j=-i; i=0
    x=x[j:]; n=min(len(x),len(b)-i)
    if n<=0: return
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    b[i:i+n]+=x[:n]*g
def fade(x,a,r):
    x=x.copy(); a=min(int(a*SR),len(x)); r=min(int(r*SR),len(x)); e=np.ones(len(x))
    if a:e[:a]*=np.sin(np.linspace(0,np.pi/2,a))**2
    if r:e[-r:]*=np.cos(np.linspace(0,np.pi/2,r))**2
    return x*(e[:,None] if x.ndim>1 else e)
def ir(sec,lp,seed=1,pre=.02):
    r=np.random.default_rng(seed); n=int(sec*SR); t=np.arange(n)/SR; x=r.standard_normal((n,2))*np.exp(-6.9*t/sec)[:,None]; x=filt(filt(x,'low',lp),'high',160); x=np.vstack([np.zeros((int(pre*SR),2)),x]); return x/np.sqrt((x**2).sum()/2)
rev=lambda x,h:np.stack([oaconvolve(x[:,c],h[:,c])[:len(x)] for c in(0,1)],1)
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
# the six readings (6 14 26 30 19 5) set as six pitches: the only melody in the film
MOTIF=[62,65,72,74,69,60]
def felt(m,vel=.6,dur=5):  # felt piano
    t=np.arange(int(dur*SR))/SR; f=hz(m); x=0
    for k in range(1,9): x=x+np.sin(2*np.pi*f*k*np.sqrt(1+.0004*k*k)*t+k)*np.exp(-t*(.75+.42*k+f/900))*(vel**(k*.55))/k**1.15
    n=rng.standard_normal(len(t))*np.exp(-t*60)*.05; x=x+filt(n,'low',900); a=int(.006*SR); x[:a]*=np.linspace(0,1,a); return fade(x*.5,0,.8)
def bell(m,dur=6):
    t=np.arange(int(dur*SR))/SR; f=hz(m); return fade(sum(np.sin(2*np.pi*f*r*t+i)*np.exp(-t*(.6+i*.55))*g for i,(r,g) in enumerate([(1,.6),(2.0,.25),(2.76,.16),(5.4,.06)])),.003,1)*.5
def pad(ms,dur,br,seed):   # bowed, slowly breathing
    n=int(dur*SR); t=np.arange(n)/SR; r=np.random.default_rng(seed); o=np.zeros((n,2))
    for m in ms:
        for c in(0,1):
            for _ in range(2):
                f=hz(m)*(1+r.uniform(-.0022,.0022)); ph=2*np.pi*f*t+.9*np.sin(2*np.pi*r.uniform(.07,.17)*t+r.uniform(0,6))
                x=0
                for k in range(1,8): x=x+np.sin(k*ph+r.uniform(0,6))/k**(2.7-br)
                o[:,c]+=x*(.8+.2*np.sin(2*np.pi*r.uniform(.05,.12)*t+r.uniform(0,6)))/(1+max(0,m-50)*.03)
    return o*.12
def strg(m,dur,seed):
    n=int(dur*SR); t=np.arange(n)/SR; r=np.random.default_rng(seed); x=np.zeros((n,2))
    for c in(0,1):
        for _ in range(4):
            f=hz(m)*(1+r.uniform(-.003,.003)); ph=2*np.pi*np.cumsum(f*(1+.0032*np.sin(2*np.pi*r.uniform(4.6,5.6)*t+r.uniform(0,6))))/SR; x[:,c]+=sum(np.sin(k*ph)/k**1.5 for k in range(1,6))
    return filt(x,'low',2600)*.08
if what=='pads':   # chapter harmony: (start, length per chord, chords, brightness)
    H=[('1',[[38,50,57,62],[34,50,58,62],[31,50,55,62],[33,52,57,62]],10.5),('2',[[41,53,57,60],[36,52,55,64],[38,50,57,65],[34,53,58,62]],10),('3',[[38,50,53,57],[38,51,55,58],[36,48,55,60],[33,49,52,57]],9.5),('4',[[34,50,53,58],[41,48,57,60],[31,50,55,58],[38,50,57,62]],9.5),('5',[[38,50,57,64],[36,50,55,62],[34,50,57,60],[31,50,53,58]],10),('6',[[31,50,55,58],[38,50,53,57],[39,51,55,58],[33,49,52,57]],9),('7',[[38,50,57,59],[38,51,54,57],[34,50,53,58],[33,50,52,57]],9.5),('8',[[41,53,57,60],[34,53,58,62],[36,52,55,60],[38,50,57,60]],9.5),('9',[[34,53,58,62],[41,53,57,60],[36,55,60,64],[38,50,57,62]],10)]
    b=np.zeros((N,2)); keys=list(ch)+['e']; T=list(ch.values())+[D+3]
    for i,(c,cs,L) in enumerate(H):
        t=ch[c]; j=0; e=T[i+1]
        while t<e-2:
            l=min(L,e-t); x=pad(cs[j%4],l+4.5,.25+.25*(c in'589'),j+i*50); ad(b,fade(x,3.4,4.2),t-1.2); t+=l; j+=1
    sub=np.sin(2*np.pi*np.cumsum(np.full(N,hz(26))*(1+.002*np.sin(np.arange(N)/SR*.4)))/SR)*.10; b+=sub[:,None]
    b=b+rev(b,ir(5.5,3800,2))*.55; sf.write(S+'/stem/pads.wav',b.astype('f4'),SR,subtype='FLOAT')
if what=='keys':   # felt piano, bells, strings, pulse
    b=np.zeros((N,2)); p=np.zeros((N,2)); st=np.zeros((N,2))
    def mot(t,g=.5,gap=.95,oc=0,stop=6,inst=felt):
        for k,m in enumerate(MOTIF[:stop]): ad(b,inst(m+oc,.45+.3*[.2,.5,.9,1,.6,.2][k]),t+k*gap,g,(k-2.5)*.14)
    for t,g,gap,oc,n in [(3.0,.55,1.0,0,2),(C('never1977') if 'never1977' in cu else A('c1_never',.4),.5,.9,0,6),(A('c1_title',2.4),.65,.8,0,6),(A('c2_dawn',.6),.5,1.1,0,6),(A('c2_drift',.6),.42,1.0,12,6),(A('c2_whatif',5),.4,1.0,0,4),(A('c3_abund',1.5),.42,1.0,12,6),(A('c3_gone',.8),.5,1.25,0,6),(A('c4_desk',.8),.5,.85,0,6),(A('c4_serious',.3),.55,1.0,0,6),(A('c5_open',.5),.42,1.0,12,6),(A('c5_patch',.5),.42,1.0,0,6),(A('c5_end',1),.5,1.3,0,6),(A('c6_absence',.6),.5,1.0,0,6),(A('c7_sky',1),.42,1.0,12,5),(A('c7_honest',.8),.5,1.2,0,6),(A('c8_star',.4),.42,.9,12,6),(A('c8_archive',.5),.5,1.1,0,6),(A('c8_still',.3),.5,1.0,0,5),(A('c9_ask',.5),.55,.9,0,6),(A('c9_claim',.4),.5,1.2,0,6),(A('c9_some',.4),.55,1.35,0,6),(A('c9_final',.6),.7,.72,0,6)]: mot(t,g,gap,oc,n)
    # low walking bass notes under the quieter passages
    for a,z,ms,step in [(A('c2_globe'),A('c2_whatif'),[41,36,38,34],5),(A('c4_code'),A('c4_bars'),[34,41,31,38],4.75),(A('c8_ata'),A('c8_search'),[41,34,36,38],4.75),(A('c9_know'),A('c9_dont'),[46,41,48,50],3.3)]:
        t=a+1; j=0
        while t<z-2: ad(b,felt(ms[j%4]+12,.4,6),t,.34,-.2); ad(b,felt(ms[j%4]+24+[7,4][j%2],.3,5),t+step/2,.22,.25); t+=step; j+=1
    # pulse: heartbeat in tension, muted ostinato in the search
    def pulse(a,z,bpm,g,up=1,ost=None):
        t=a; k=0; q=60/bpm; n=int(.32*SR); tt=np.arange(n)/SR; hit=np.sin(2*np.pi*(46*tt+22*(1-np.exp(-tt*28))/28*2))*np.exp(-tt*13)
        while t<z:
            u=(t-a)/(z-a); v=g*(.35+.65*u if up else 1); ad(p,hit,t,v); 
            if k%2==0: ad(p,hit,t+q*.32,v*.45)
            if ost:
                for h in(0,.5): m=ost[(k*2+int(h*2))%len(ost)]; n2=int(.5*SR); t2=np.arange(n2)/SR; x=sum(np.sin(2*np.pi*hz(m)*r*t2)/r**1.6 for r in(1,2,3,4))*np.exp(-t2*11); x[:120]*=np.linspace(0,1,120); ad(p,x,t+h*q,v*.16,.35*(-1)**(k+int(h*2)))
            t+=q; k+=1
    o1=[62,57,62,65,62,57,60,57]; o2=[62,58,62,67,65,62,58,55]
    pulse(C('appears'),C('rises',5.0),72,.5); pulse(A('c1_72'),A('c1_fall'),72,.35); pulse(A('c2_path',.5),A('c2_path',11),84,.32,1,o1); pulse(A('c2_narrow',2),A('c2_narrow',17),80,.3,1,o1); pulse(A('c3_curve',1),A('c3_gone'),76,.42,1,o2); pulse(A('c4_run'),A('c4_chars'),96,.3,1,o1); pulse(A('c4_twelve',2),A('c4_twelve',11),60,.32); pulse(A('c4_bars',.3),A('c4_shape'),80,.45,1,o1); pulse(A('c5_pass'),C('consistent',1),76,.4,1,o2); pulse(A('c5_twice',1),C('once',.2),76,.32); pulse(A('c6_years',.5),A('c6_vla'),96,.42,1,o1); pulse(A('c6_vla'),A('c6_flat'),96,.34,0,o2); pulse(A('c7_why',1),A('c7_cand'),84,.32,1,o2); pulse(A('c7_human',1),A('c7_comet',9),84,.3,0,o1); pulse(A('c7_cloud',3),ZZ('cloud',-2.2),88,.45,1,o2); pulse(A('c8_gbt'),C('result'),96,.42,1,o1); pulse(A('c8_not',8),A('c8_not',15),84,.26,0,o1); pulse(A('c9_know',.3),A('c9_dont'),84,.40,1,o1)
    for t,l,m,g in [(C('rises'),6,74,.5),(A('c1_title',.5),8,69,.5),(A('c2_dawn'),10,72,.42),(A('c2_drift'),8,65,.35),(A('c3_beam'),12,70,.4),(A('c4_u30',1),9,74,.45),(A('c5_pass',2),12,69,.38),(A('c6_dot'),12,63,.35),(A('c7_world'),6,71,.35),(A('c7_cloud',2),11,74,.45),(A('c8_ata',1),8,72,.36),(A('c8_search'),6,69,.36),(A('c8_revised',1),9,72,.42),(A('c9_ask'),7,74,.4),(A('c9_know',4),16,69,.42),(A('c9_claim'),9,65,.42),(A('c9_some',1),11,74,.5),(A('c9_final',1.0),6.5,69,.42)]:
        for q,k in ((m,1),(m-12,.8),(m-5 if m not in(63,71) else m-7,.45)): ad(st,fade(strg(q,l+3,int(t*7+q)),l*.45,3.4),t,g*k)
    for t in (1.1,A('c1_title',.2),A('c5_twice',9),C('dontknow',.3),A('c9_final',.2)): ad(b,bell(86),t,.22,.3)
    h=ir(4.2,5200,5); b=b+rev(b,h)*.8; st=st+rev(st,h)*.7; p=p+rev(p,ir(1.6,3000,8))*.18
    sf.write(S+'/stem/keys.wav',b.astype('f4'),SR,subtype='FLOAT'); sf.write(S+'/stem/str.wav',st.astype('f4'),SR,subtype='FLOAT'); sf.write(S+'/stem/pulse.wav',p.astype('f4'),SR,subtype='FLOAT')
if what=='sfx':
    b=np.zeros((N,2)); wet=np.zeros((N,2)); bank={}
    def L(n):
        if n not in bank:
            x,sr=sf.read(f'audio/bank/{n}.wav',always_2d=True); x=np.repeat(x,2,1) if x.shape[1]==1 else x[:,:2]; x=resample_poly(x,SR,sr,axis=0) if sr!=SR else x; bank[n]=x/(np.abs(x).max()+1e-9)
        return bank[n]
    def loop(n,d):
        x=L(n); k=int(d*SR)
        if len(x)>=k: o=int(rng.integers(0,len(x)-k+1)); return x[o:o+k]
        c=int(.4*SR); o=x
        while len(o)<k: y=x.copy(); y[:c]*=np.linspace(0,1,c)[:,None]; z=o[-c:]*np.linspace(1,0,c)[:,None]; o=np.vstack([o[:-c],z+y[:c],y[c:]])
        return o[:k]
    def pitch(x,r): n=int(len(x)/r); i=np.arange(n)*r; return np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
    tt=lambda d:np.arange(int(d*SR))/SR; stereo=lambda x:np.stack([x,x],1)
    def sweep(d,f0,f1,k=1.6):  # filtered noise riser
        n=int(d*SR); x=rng.standard_normal((n,2)); o=np.zeros((n,2)); H=2048; w=np.hanning(H)[:,None]
        for i in range(0,n-H,H//2):
            u=(i/n)**k; f=f0*(f1/f0)**u; X=np.fft.rfft(x[i:i+H]*w,axis=0); q=np.fft.rfftfreq(H,1/SR); X*=np.exp(-(np.log((q+1)/f)/.55)**2)[:,None]; o[i:i+H]+=np.fft.irfft(X,H,axis=0)*u**1.2
        return o/np.abs(o).max()
    for e in I['ev']:
        t,s,g=e['t'],e['s'],e.get('gain',1); d=e.get('d') or 0; v=0; x=None; pan=0
        if s=='note': x=stereo(bell(MOTIF[e['n']]+12,5)+.6*felt(MOTIF[e['n']],.8)); q,v=.42,.7
        elif s=='ping': y=tt(3.5); x=stereo(np.sin(2*np.pi*1420*y)*np.exp(-y*3.2)*.6+np.sin(2*np.pi*710*y)*np.exp(-y*2.2)*.5); x[:200]*=np.linspace(0,1,200)[:,None]; q,v=.34,1.1
        elif s=='last_wave': y=tt(5); x=stereo(np.sin(2*np.pi*1420*y*(1-.004*y))*np.exp(-y*1.1)*(.6+.4*np.sin(2*np.pi*5*y))); q,v=.20,1.4
        elif s=='scan': y=sweep(1.7,300,5200,1); x=fade(y,.02,1.2)+.25*stereo(np.sin(2*np.pi*(180*tt(1.7)+260*tt(1.7)**2))*np.exp(-tt(1.7)*2.2))[:len(y)]; q,v=.17,.8
        elif s in('riser','riser_soft'): l=d or 3; x=fade(sweep(l,120,3800),.1,.06)+.35*stereo(np.sin(2*np.pi*np.cumsum(hz(38)*2**(np.linspace(0,1,int(l*SR))**2))/SR)*np.linspace(0,1,int(l*SR))**2); q,v=(.36 if s=='riser' else .2),.4
        elif s=='drop': y=tt(2.6); x=stereo(np.sin(2*np.pi*np.cumsum(38+74*np.exp(-y*3.2))/SR)*np.exp(-y*1.7)); x[:300]*=np.linspace(0,1,300)[:,None]; q,v=.6,.25
        elif s=='impact': x=L('impact'); q,v=.75,.35
        elif s=='hit_soft': x=L('soft'); q,v=.55,.4
        elif s=='slab': x=pitch(L('soft'),1.35); q,v=.38,.25
        elif s=='stamp': x=L('stamp'); q,v=.32,.3
        elif s=='relay': x=pitch(L(['relay','relay2','shutter'][int(t*10)%3]),.8); q,v=.42,.5
        elif s=='door': x=pitch(L('door'),.8); q,v=.5,.5
        elif s=='tick': x=L('tick'); q,v=.16,.5
        elif s=='clock': x=pitch(L('clock'),.85); q,v=.5,.6
        elif s=='step': x=L('step'); q,v=.35,.6
        elif s=='tickrun':
            l=d or 2; x=np.zeros((int((l+.4)*SR),2)); y=L('clock')[:int(.12*SR)]; u=0
            while u<l: ad(x,fade(y,.001,.05),u,.5+.3*rng.random()); u+=.045+.05*rng.random()+.10*(u/l)**3
            q,v=.24,.15
        elif s=='paper_flap': x=pitch(L(['flap1','flap2','flap3','flap4','flap5'][int(t*13)%5]),rng.uniform(.72,1.0)); q,v=.5,.22
        elif s=='paper_slide': x=pitch(L('slide'),.6); q,v=.42,.3
        elif s=='paper_run':
            x=np.zeros((int((d+.6)*SR),2))
            for u in np.arange(0,d,.17): ad(x,pitch(L(['flap1','flap2','flap4'][int(u*17)%3]),rng.uniform(.8,1.2)),u,.4+.4*rng.random())
            q,v=.34,.2
        elif s=='squeeze': x=pitch(L('dead'),1.0); q,v=.25,.4
        elif s=='pen_circle': x=pitch(L('pencil'),.62)[:int(1.6*SR)]; x=fade(x,.03,.3); q,v=.75,.12
        elif s=='pen_write': x=pitch(L('pencil'),.72)[:int(2.4*SR)]; x=fade(x,.03,.3); q,v=.7,.12
        elif s=='pen_dot': x=L('stamp'); q,v=.4,.5
        elif s=='print_line' or s=='printer':
            l=d or .55; x=np.zeros((int((l+.4)*SR),2)); y=pitch(L('typekey'),1.5)[:int(.07*SR)]; u=0
            while u<l: ad(x,fade(y,.001,.03),u,.5+.4*rng.random()); u+=.031 if (u%.5)<.36 else .09
            q,v=.20,.3
        elif s=='metal_ring': x=pitch(L('pipe'),.42); x=filt(x,'low',2200); q,v=.13,1.6
        elif s=='metal_creak': x=pitch(L('creak'),.45)[:int(4*SR)]; x=fade(filt(x,'low',2600),.3,1.5); q,v=.26,.9
        elif s=='clank': x=pitch(L('gate'),.8); q,v=.36,.5
        elif s=='motor': x=fade(filt(pitch(loop('motor',(d or 3)*.7),.7),'low',1100),.6,1.0); q,v=.30,.3
        elif s=='whoosh_low': x=pitch(L('whoosh2'),.42); q,v=.42,.35
        elif s=='shimmer': x=stereo(np.zeros(5*SR)); [ad(x,bell(m,3),.12*k+rng.random()*.1,.22,(-1)**k*.6) for k,m in enumerate([86,89,93,98,96,101,105])]; q,v=.17,1.2
        elif s=='hum': x=fade(loop('machine',9),2,4); q,v=.13,.2
        elif s=='wind': x=fade(filt(loop('wind',(d or 5)+2),'low',2600),1.2,1.8); q,v=.30,0
        elif s=='wind_grass': x=fade(loop('grass',(d or 6)+1.6),1,1.5); q,v=.42,0
        elif s=='crickets': x=fade(loop('crickets',(d or 5)+1.6),1.2,1.6); q,v=.30,0
        elif s=='birds': x=fade(loop('birds',(d or 5)+1.6),1.2,1.6); q,v=.34,0
        elif s=='room': x=fade(loop('hum',(d or 6)+1.4)*.6+loop('machine',(d or 6)+1.4)*.25,.8,1.4); q,v=.30,0
        elif s=='earth_rumble': x=fade(filt(loop('quake',(d or 6)+1),'low',160),1.4,1.8); q,v=.42,0
        elif s in('static','tuning'):
            l=d or 1.8; n=rng.standard_normal((int(l*SR),2)); x=filt(n,'band',[700,4200]); y=tt(l)[:len(x)]; x*=(.5+.5*np.abs(np.sin(2*np.pi*.9*y+np.sin(y*7))))[:,None]
            if s=='tuning': x=x*.5+stereo(np.sin(2*np.pi*np.cumsum(900+700*np.sin(y*5)*np.exp(-y*1.6))/SR)*.7*np.exp(-y*1.1))
            x=fade(x/np.abs(x).max(),.25,.5); q,v=.10,.2
        else: print('no sound for',s); continue
        ad(b,x,t,g*q); 
        if v: ad(wet,x,t,g*q*v)
    # continuous beds, so silence is a choice and not a gap
    for a,z,n,g in [(A('c2_seti',-.3),A('c2_narrow'),'room',.10),(A('c3_clock',-.2),A('c3_freq',1),'machine',.09),(A('c8_archive'),A('c8_revised'),'room',.10)]: ad(b,fade(loop(n,z-a),1,1.2),a,g)
    b=b+rev(wet,ir(3.2,5200,11))*.6; sf.write(S+'/stem/sfx.wav',b.astype('f4'),SR,subtype='FLOAT')
if what=='vo':
    v=np.zeros(N)
    for c in Q['cues']: x,sr=sf.read(c['wav']); x=resample_poly(x,SR,sr); i=int(c['t']*SR); v[i:i+len(x)]+=x[:N-i]
    v=filt(v,'high',72); v=v+filt(v,'low',170)*.22-filt(v,'band',[330,560],1)*.16+filt(v,'high',3600)*.20
    e=np.sqrt(np.maximum(sosfilt(f_('low',14,1),v**2),1e-9)); L=20*np.log10(e+1e-6); gr=np.where(L>-26,(-26-L)*.52,0); gr=sosfilt(f_('low',9,1),gr); v=v*db(gr)
    v=v/np.percentile(np.abs(v[np.abs(v)>.01]),99.5)*.55; s=np.stack([v,v],1); s=s+rev(s,ir(1.1,4200,21,.012))*.045
    sf.write(S+'/stem/vo.wav',s.astype('f4'),SR,subtype='FLOAT')
if what=='mix':
    R=lambda n:sf.read(f'{S}/stem/{n}.wav',dtype='float32')[0][:N]
    from scipy.ndimage import maximum_filter1d,uniform_filter1d
    def lim(m,th): q=np.minimum(1,th/np.maximum(maximum_filter1d(np.abs(m).max(1),481),1e-9)); q=uniform_filter1d(q,481); print('limiter: deepest cut %.1f dB'%(20*np.log10(q.min()))); return m*q[:,None]
    T=np.arange(N)/SR; vo=lim(R('vo'),.62); e=np.sqrt(sosfiltfilt(f_('low',2.2,1),(vo[:,0]**2).astype('f8')).clip(1e-10)); act=np.clip(e/.05,0,1)
    dk=(1-.52*act)[:,None].astype('f4'); ds=(1-.32*act)[:,None].astype('f4')
    # how loud the score stands, by hand, shot by shot
    P=[(0,0),(1.1,.25),(6,.6),(A('c1_night'),.5),(C('appears'),.55),(C('rises',4.7),1.15),(C('rises',5.4),.25),(A('c1_fall'),.6),(A('c1_circle'),.45),(A('c1_never'),.75),(A('c1_title',.5),1.1),(A('c2_globe'),1),(A('c2_dawn'),.95),(A('c2_path'),.85),(A('c2_whatif'),.6),(A('c2_narrow'),.8),(A('c3_night',-1),.7),(A('c3_night',2),.8),(A('c3_clock'),.35),(A('c3_empty',3),.3),(A('c3_freq'),.65),(A('c3_beam'),.95),(A('c3_gone',.5),.45),(A('c4_desk'),.8),(A('c4_chars'),.35),(A('c4_random'),.55),(A('c4_bars'),.8),(A('c4_u30',5),1.1),(A('c4_shape'),.75),(A('c4_serious'),.8),(A('c5_open'),.9),(A('c5_pass'),.95),(A('c5_twice'),.7),(C('once',-.1),.75),(C('once',.6),.12),(C('switched'),.4),(A('c5_end'),.8),(A('c6_years'),1.05),(A('c6_vla'),1),(A('c6_flat',.2),.15),(A('c6_dot'),.5),(A('c6_absence'),.8),(A('c7_sky'),.75),(A('c7_world'),.9),(A('c7_why'),.75),(A('c7_no'),.35),(A('c7_human'),.7),(ZZ('cloud',-2.3),1.15),(A('c7_notconf'),.6),(A('c7_honest'),.75),(A('c8_ata'),.95),(A('c8_gbt'),.9),(C('result',-.1),1.05),(C('result',.4),.05),(C('none',2.6),.05),(A('c8_not'),.45),(A('c8_archive'),.7),(A('c8_revised',5),.95),(A('c8_still'),.7),(A('c9_ask'),.95),(A('c9_know',14),1.1),(C('dontknow',-.2),1.0),(C('dontknow',1.4),.08),(A('c9_maybe'),.45),(A('c9_claim'),.75),(A('c9_some',7),1.1),(A('c9_six'),.4),(C('oneword',-.2),.12),(C('wowend',-.3),0),(A('c9_final',.1),0),(A('c9_final',1.0),1.0),(D-1.2,.8),(D-.05,0),(D+1,0)]
    P.sort(); g=np.interp(T,[p[0] for p in P],[p[1] for p in P]).astype('f4')[:,None]
    mus=(R('pads')*.17+R('keys')*1.05+R('str')*1.0+R('pulse')*1.35)*g; m=vo*1.0+mus*dk*1.2+R('sfx')*ds*1.15; np.save(S+'/stem/mus.npy',(mus*dk*1.2)[::48].mean(1))
    end=np.clip((D-T)/.35,0,1)[:,None]; m*=end.astype('f4'); m=filt(m,'high',28)
    G=float(sys.argv[3]) if len(sys.argv)>3 else 1.0; m*=G
    m=lim(m,db(-2.6))
    m=m[:int(round(D*30))*SR//30]; sf.write('audio/mix.wav',m,SR,subtype='PCM_24'); print('peak',np.abs(m).max())
