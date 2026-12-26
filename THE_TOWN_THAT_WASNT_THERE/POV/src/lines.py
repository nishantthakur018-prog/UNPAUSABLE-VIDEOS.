"""Cuts the two recordings into the five lines of the script and writes the one timeline (time.json)."""
import json,subprocess,numpy as np,soundfile as sf
K,D='POV/audio/take_shopkeeper.wav','POV/audio/take_daniel.wav';CLK=21.0;G2=27.2
def cut(f,parts,gap,sp,out):
    a,r=sf.read(f);o=[]
    for i,(x,y) in enumerate(parts):
        q=a[max(0,int((x-.03)*r)):int((y+.09)*r)].copy();n=int(.012*r);q[:n]*=np.linspace(0,1,n);q[-n*4:]*=np.linspace(1,0,n*4);o+=[q]+([np.zeros(int(gap[i]*r))] if i<len(gap) else [])
    sf.write('/tmp/_l.wav',np.concatenate(o),r);subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/_l.wav','-af',f'atempo={sp}','-ar','48000',out],check=True);b,r=sf.read(out);e=[float(np.sqrt((b[int(i*r/30):int((i+1)*r/30)]**2).mean())) for i in range(int(len(b)/r*30))];m=np.percentile(e,96);return round(len(b)/r,2),[round(min(1,x/m),2) for x in e]
L=[('s1','S',7.1,"You shouldn't be here tonight.",K,[(.02,2.58)],[],1.1),('d1','D',12.0,'What happens tonight?',D,[(.02,2.07)],[],1.12),
('s2','S',14.3,'At 3:17… the siren sounds. Then someone is gone.',K,[(3.26,3.48),(3.93,6.12),(7.02,8.7),(9.64,11.29)],[.02,.42,.45],1.1),
('d2','D',G2+4.25,'Where did he go?',D,[(3.18,6.02)],[],1.15),('s3','S',G2+7.25,'Who?','POV/audio/take_shopkeeper_who.wav',[(12.1,12.89)],[],1.0)]
o=[]
for i,w,t,x,f,p,g,s in L:d,e=cut(f,p,g,s,f'POV/audio/{i}.wav');o.append(dict(id=i,who=w,t=round(t,2),d=d,text=x,env=e));print(i,t,'->',round(t+d,2),x)
json.dump(dict(gone1=2.95,gone2=G2,clock=CLK,siren=CLK+.55,end=G2+17.0,lines=o),open('POV/src/time.json','w'))
