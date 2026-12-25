// Render chain: scene -> dim -> type -> (sub-frame motion blur) -> bloom -> lens/glitch/grade
import * as THREE from 'three';
const V='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
export const fx={dim:0,bloom:.36,bk:1,ca:0,glitch:0,zoom:0,vig:.55,grain:.05,fade:0,flash:0,flashR:.25,flashG:.55,flashB:.95,warm:0,cx:.5,cy:.5};
export class Post{
  constructor(r,W,H){this.r=r;this.W=W;this.H=H;const rt=(w,h,o={})=>new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,...o});
    this.main=rt(W,H,{samples:4});this.acc=rt(W,H,{depthBuffer:false});this.b1=rt(W>>2,H>>2,{depthBuffer:false});this.b2=rt(W>>2,H>>2,{depthBuffer:false});
    this.cam=new THREE.OrthographicCamera(-1,1,1,-1,0,1);this.q=new THREE.Mesh(new THREE.PlaneGeometry(2,2));this.q.frustumCulled=false;this.sc=new THREE.Scene();this.sc.add(this.q);
    const m=(f,u,o={})=>new THREE.ShaderMaterial({vertexShader:V,fragmentShader:'varying vec2 v;'+f,uniforms:u,depthTest:false,depthWrite:false,...o});
    this.dimM=m('uniform float a;void main(){gl_FragColor=vec4(.0028,.0048,.0105,a);}',{a:{value:0}},{transparent:true});
    this.addM=m('uniform sampler2D t;uniform float k;void main(){gl_FragColor=vec4(max(min(texture2D(t,v).rgb,vec3(20.)),0.)*k,1.);}',{t:{value:null},k:{value:1}},{blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor,transparent:true});
    this.brM=m('uniform sampler2D t;uniform vec2 p;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 o=vec2(float(i%2)*2.-1.,float(i/2)*2.-1.)*p;c+=min(texture2D(t,v+o).rgb,vec3(6.));}c*=.25;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(.55,1.5,l),1.);}',{t:{value:null},p:{value:new THREE.Vector2(1/W,1/H)}});
    this.blM=m('uniform sampler2D t;uniform vec2 d;void main(){vec3 c=vec3(0.);float w=0.;for(int i=-7;i<=7;i++){float g=exp(-float(i*i)/22.);c+=texture2D(t,v+d*float(i)).rgb*g;w+=g;}gl_FragColor=vec4(c/w,1.);}',{t:{value:null},d:{value:new THREE.Vector2()}});
    this.fM=m(`uniform sampler2D t,b;uniform float bloom,ca,glitch,zoom,vig,grain,fade,flash,warm,T;uniform vec3 fc;uniform vec2 ctr;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec3 S(vec2 u){vec2 d=(u-.5);float k=ca*(.3+dot(d,d)*2.2);return vec3(texture2D(t,u+d*k).r,texture2D(t,u).g,texture2D(t,u-d*k).b);}
void main(){vec2 u=v;
 if(glitch>.001){float F=floor(T*15.);float r=floor(u.y*(9.+h(vec2(F,3.))*26.));float a=h(vec2(r,F));if(a<glitch*.75)u.x+=(h(vec2(r,F+9.))-.5)*.34*glitch;if(h(vec2(F,r+2.))<glitch*.2)u.y+=.02;}
 vec3 c;if(zoom>.001){c=vec3(0.);float j=h(v*917.+T);for(int i=0;i<12;i++)c+=S(mix(u,ctr,zoom*(float(i)+j)/12.));c/=12.;}else c=S(u);
 c+=texture2D(b,u).rgb*bloom;
 c=mix(c,c*vec3(1.10,1.,.86)+vec3(.012,.004,0.),warm);
 vec2 d=v-.5;c*=1.-vig*smoothstep(.18,.85,dot(d,d)*1.9);
 c+=fc*flash*(.35+.65*(1.-c.g));c*=1.-fade;
 vec3 x=max(c,0.);c=mix(x,1.-exp(-(x-.62)/.38)*.38,step(.62,x));
 c=mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c));
 c+=(h(v*vec2(1080.,1920.)*.37+fract(T*7.13)*91.)-.5)*grain*(1.-.45*c.g);gl_FragColor=vec4(c,1.);}`,
     {t:{value:null},b:{value:null},bloom:{value:0},ca:{value:0},glitch:{value:0},zoom:{value:0},vig:{value:0},grain:{value:0},fade:{value:0},flash:{value:0},warm:{value:0},T:{value:0},fc:{value:new THREE.Vector3(1,1,1)},ctr:{value:new THREE.Vector2(.5,.5)}});}
  pass(m,to){this.q.material=m;this.r.setRenderTarget(to);this.r.render(this.sc,this.cam)}
  begin(){this.r.setRenderTarget(this.acc);this.r.setClearColor(0,1);this.r.clear()}
  sub(scene,cam,type,typeCam,k){const r=this.r;r.setRenderTarget(this.main);r.setClearColor(0,1);r.clear();if(scene)r.render(scene,cam);if(fx.dim>.002){this.dimM.uniforms.a.value=fx.dim;this.pass(this.dimM,this.main)}r.setRenderTarget(this.main);r.clearDepth();r.render(type,typeCam);this.addM.uniforms.t.value=this.main.texture;this.addM.uniforms.k.value=k;this.pass(this.addM,this.acc)}
  end(t){const u=this.fM.uniforms;this.brM.uniforms.t.value=this.acc.texture;this.pass(this.brM,this.b1);const w=4/this.W,h=4/this.H;for(const s of [1,2.6]){this.blM.uniforms.t.value=this.b1.texture;this.blM.uniforms.d.value.set(w*s,0);this.pass(this.blM,this.b2);this.blM.uniforms.t.value=this.b2.texture;this.blM.uniforms.d.value.set(0,h*s);this.pass(this.blM,this.b1)}
    u.t.value=this.acc.texture;u.b.value=this.b1.texture;for(const k of ['bloom','ca','glitch','zoom','vig','grain','fade','flash','warm'])u[k].value=fx[k];u.bloom.value*=fx.bk;u.fc.value.set(fx.flashR,fx.flashG,fx.flashB);u.ctr.value.set(fx.cx,fx.cy);u.T.value=t;this.pass(this.fM,null)}
}
