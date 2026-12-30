# Finds finger angles that hold a pen: pads of thumb, index and middle finger touch the pen axis (prints the pose for hand.js)
import json,numpy as np
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation as Ro
H=json.load(open('src/hand_data.json'));B={b['name']:b for b in H['bones']}
def fk(n,p):
    M=Ro.identity();o=np.array(B[n+'0']['a']);pts=[o]
    for k in range(3):
        a=np.array(B[n+str(k)]['a']);b=np.array(B[n+str(k)]['b']);d=(b-a)/np.linalg.norm(b-a);ax=np.cross(d,[0,1,0]);ax/=np.linalg.norm(ax);q=Ro.from_rotvec(ax*-p[k])
        if k==0:q=Ro.from_euler('z',p[4])*Ro.from_euler('y',p[3])*q
        M=M*q;o=o+M.apply(b-a);pts.append(o)
    return np.array(pts)
def dist(p,a,d):
    v=p-a;s=v@d;return np.linalg.norm(v-s*d),s,v-s*d
def cost(x,out=False):
    tip,web=x[:3],x[3:6];L=np.linalg.norm(web-tip);d=(web-tip)/L;ps={'thumb':np.r_[x[6:9],x[9],x[10]],'index':np.r_[x[11:14],x[14],0],'middle':np.r_[x[15:18],x[18],0]};c=0;P={}
    T={'thumb':(.0132,.034),'index':(.0118,.030),'middle':(.0122,.021)};V={}
    for n,(r,s) in T.items():
        P[n]=fk(n,ps[n]);pad=P[n][3]*.75+P[n][2]*.25;a,b,v=dist(pad,tip,d);V[n]=v/(np.linalg.norm(v)+1e-9);c+=((a-r)/.001)**2+((b-s)/.004)**2*.5
    c+=20*((V['thumb']@V['index']+.55)**2+(V['thumb']@V['middle']+.45)**2+(V['index']@V['middle']+.35)**2)
    k=P['index'][0]+np.array([-.004,.016,.004]);a,b,v=dist(k,tip,d);c+=((a-.006)/.004)**2 # rests near the index knuckle
    i,m=P['index'],P['middle'];c+=sum(max(0,.0165-np.linalg.norm(i[q]-m[q]))**2*4e5 for q in(1,2,3));t=P['thumb'];c+=sum(max(0,.019-np.linalg.norm(t[3]-z))**2*4e5 for z in(i[3],m[3],i[2]))
    lim=[(0,1.1),(0,.9),(-.1,.9),(-1.0,.4),(-.9,.9),(.3,1.3),(.3,1.4),(0,.7),(-.25,.25),(.4,1.4),(.5,1.5),(.1,.8),(-.25,.25)];c+=sum(300*(max(0,l-v)**2+max(0,v-h)**2) for v,(l,h) in zip(x[6:],lim))
    return (c,tip,d,ps) if out else c
best=None;rg=np.random.default_rng(3)
for _ in range(14):
    x0=np.r_[-.035,-.075,-.15,-.03,.01,-.08,.5,.3,.3,-.4,.2,.8,.8,.3,0,1.,1.,.4,0]+rg.normal(0,1,19)*np.r_[[.015]*6,[.2]*13]
    r=minimize(cost,x0,method='L-BFGS-B',options={'maxiter':600})
    if best is None or r.fun<best.fun:best=r
c,tip,d,ps=cost(best.x,True);f=lambda v:'['+','.join(f'{q:.3f}' for q in v)+']'
print('cost',round(c,2));print('POSE',{k:f(v) for k,v in ps.items()});print('TIP',f(tip),'DIR',f(d))
json.dump({'pose':{k:[round(float(q),4) for q in v] for k,v in ps.items()},'tip':[round(float(q),5) for q in tip],'dir':[round(float(q),5) for q in d]},open('src/grip.json','w'))
