import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[1]);n=0;first=last=prev=None;mv=0;black=[];cut=[];cen=set();s=int(c.get(3))/1080
while 1:
    ok,f=c.read()
    if not ok:break
    g=f.mean(2)
    if first is None:first=g
    if n<=600:
        a=g[int(620*s):int(780*s),int(860*s):int(1000*s)];ys,xs=np.where(a>128);cen.add((round((xs.mean()+int(860*s))/s),round((ys.mean()+int(620*s))/s)));b=g[int(640*s):int(760*s),int(90*s):int(210*s)];mv=max(mv,abs(b-first[int(640*s):int(760*s),int(90*s):int(210*s)])[20:-20,12:-12].max())
    if g.max()<60:black.append(n)
    if prev is not None and abs(g-prev).mean()>22:cut.append((n,round(float(abs(g-prev).mean()),1)))
    prev=last=g;n+=1
print('frames',n,'| dot centre 0-20 s (1080 scale):',cen,'| cross change',round(float(mv),1),'of 255 | empty frames:',black,'| sudden jumps:',cut,'| last frame against first, mean difference',round(float(abs(last-first).mean()),2),'of 255')
