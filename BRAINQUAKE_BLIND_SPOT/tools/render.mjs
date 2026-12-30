// node render.mjs still 0,1,3   |   node render.mjs video <part> <parts> <frames folder>
import {createRequire} from 'module';import http from 'http';import fs from 'fs';import path from 'path';
const {chromium}=createRequire(import.meta.url)('playwright');const root=path.resolve(import.meta.dirname,'../src');
const mime={'.js':'text/javascript','.html':'text/html','.ttf':'font/ttf'};
const srv=http.createServer((q,r)=>{const f=path.join(root,q.url=='/'?'index.html':q.url);if(!f.startsWith(root)||!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});
await new Promise(k=>srv.listen(0,'127.0.0.1',k));
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('PAGE ERROR',e.message));p.on('console',m=>m.type()=='error'&&console.log(m.text()));
await p.goto(`http://127.0.0.1:${srv.address().port}/`);await p.waitForFunction('window.ready',null,{timeout:40000});
const [,,mode,a,n,dir]=process.argv,shot=async(t,f)=>{await p.evaluate(t=>draw(t),t);await p.screenshot({path:f,type:'png'})};
if(mode=='still')for(const t of a.split(','))await shot(+t,`output/stills/${(+t).toFixed(2)}.png`);
else for(let i=+a;i<600;i+=+n)if(!fs.existsSync(`${dir}/${String(i).padStart(4,'0')}.png`))await shot(i/30,`${dir}/${String(i).padStart(4,'0')}.png`);
await b.close();srv.close();
