// render.mjs still 0,1,3 <out> | video <part> <parts> <out> [first] [last].   env: FRAMES=<3D frames folder> STEP=2 SIZE=720 (width)
import {createRequire} from 'module';import http from 'http';import fs from 'fs';import path from 'path';
const {chromium}=createRequire(import.meta.url)('playwright'),B=path.resolve(import.meta.dirname,'..'),E=process.env,mime={'.js':'text/javascript','.html':'text/html','.ttf':'font/ttf','.json':'application/json','.jpg':'image/jpeg'};
const srv=http.createServer((q,r)=>{if(q.url=='/step')return r.end(E.STEP||'1');const f=q.url.startsWith('/frames/')?path.join(E.FRAMES||'/nope',path.basename(q.url)):q.url.startsWith('/data/')?path.join(B,q.url):path.join(B,'src',q.url=='/'?'index.html':q.url);if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});
await new Promise(k=>srv.listen(0,'127.0.0.1',k));const b=await chromium.launch(),w=+(E.SIZE||1080),p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('PAGE ERROR',e.message));await p.goto(`http://127.0.0.1:${srv.address().port}/`);await p.waitForFunction('window.ready',null,{timeout:30000});
const shot=async(t,f)=>{await p.evaluate(async t=>{await prepare(t);draw(t)},t);if(w==1080)return p.screenshot({path:f,type:f.endsWith('png')?'png':'jpeg',...(f.endsWith('png')?{}:{quality:95})});
  fs.writeFileSync(f,Buffer.from((await p.evaluate(w=>{const c=document.createElement('canvas');c.width=w;c.height=w*16/9;const x=c.getContext('2d');x.imageSmoothingQuality='high';x.drawImage(document.getElementById('c'),0,0,c.width,c.height);return c.toDataURL('image/jpeg',.93).split(',')[1]},w)),'base64'))};
const [,,m,a,n,d,f0=0,f1=1559]=process.argv;
if(m=='still'){fs.mkdirSync(n,{recursive:true});for(const t of a.split(','))await shot(+t,`${n}/${(+t).toFixed(2).padStart(5,'0')}.jpg`)}else{fs.mkdirSync(d,{recursive:true});for(let i=+f0+ +a;i<=+f1;i+=+n)await shot(i/30,`${d}/${String(i).padStart(4,'0')}.jpg`)}
const x=await p.evaluate('window.missing||0');x&&console.log('missing 3D frames:',x);await b.close();srv.close();
