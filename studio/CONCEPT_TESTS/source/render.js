const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [,,pg,mode,out,a,b]=process.argv;fs.mkdirSync(out,{recursive:true});
const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await br.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>/error|warn/i.test(m.type())&&console.log(m.text().slice(0,400)));
await p.goto('http://localhost:8765/'+pg+'.html');await p.waitForFunction('window.ready===true',null,{timeout:120000});const N=await p.evaluate('window.N');
let fr=[];if(mode==='snap')fr=a.split(',').map(Number);else for(let f=+a;f<N;f+=+b)fr.push(f);
const t0=Date.now();for(const f of fr){const d=await p.evaluate(f=>{window.setFrame(f);return document.querySelector('canvas').toDataURL('image/jpeg',.94)},f);fs.writeFileSync(`${out}/f${String(f).padStart(4,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64'));}
console.log(pg,'frames',fr.length,'of',N,((Date.now()-t0)/fr.length|0)+'ms/f');await br.close();})();
