// Ball and visitor motion: pure functions of sim time s (works for negative s too, so the loop has no seam).
export const R=.26, FLOOR=0;
// [colour, period of one bounce, phase, height, x speed, x offset, z]
export const BALLS=[
 ['c',2.30,.55,1.55,.55,.30,.35],['c',2.85,1.40,1.85,-.42,1.20,-.30],['c',3.40,1.05,2.05,.36,2.10,.05],
 ['p',2.05,1.10,1.45,-.50,.70,-.45],['p',2.60,.40,1.75,.47,1.60,.50],['p',3.10,2.20,1.95,-.33,2.60,-.05],['p',3.70,1.35,2.15,.40,.10,.20]];
const tri=(u,a)=>{const p=4*a,m=((u%p)+p)%p;return m<2*a?-a+m:3*a-m};   // ping-pong between -a and a
export function ball(b,s){const[,T,ph,h,vx,ox,z]=b;return{x:tri(s*vx+ox,1.75),y:R+h*Math.abs(Math.sin(Math.PI*(s+ph)/T)),z}}
export function bounces(b,s0,s1){const[,T,ph]=b,o=[];for(let k=Math.ceil((s0+ph)/T);k*T-ph<s1;k++)o.push(k*T-ph);return o}
export const COUNT_END=14;
export const cyanCount=()=>BALLS.filter(b=>b[0]=='c').reduce((n,b)=>n+bounces(b,0,COUNT_END).length,0);
// the visitor walks in from the right at 7.6 s and is gone at 12.6 s
export const V0=7.6,V1=12.6;export const visitorX=s=>3.0-6.0*(s-V0)/(V1-V0);
