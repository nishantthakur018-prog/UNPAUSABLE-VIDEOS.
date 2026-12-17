import puppeteer from 'puppeteer-core';import fs from 'fs';
const fr=process.argv.slice(2).map(Number);
const br=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await br.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log('LOG',m.text()));
await p.setViewport({width:540,height:960,deviceScaleFactor:1});
await p.goto('http://localhost:8765/engine.html');await p.waitForFunction('window.ready===true',{timeout:90000});
for(const f of fr){const t=Date.now();const i=await p.evaluate(f=>window.setFrame(f),f);
 fs.writeFileSync(`e_${f}.jpg`,Buffer.from((await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/jpeg',0.9))).split(',')[1],'base64'));console.log(f,Date.now()-t,'ms',JSON.stringify(i.an).slice(0,80));}
await br.close();
