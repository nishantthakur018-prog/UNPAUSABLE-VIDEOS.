import puppeteer from 'puppeteer-core';
import fs from 'fs';
const frames=process.argv.slice(2).map(Number);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage(); p.on('pageerror',e=>console.log('ERR',e.message)); p.on('console',m=>{if(!m.text().includes('GPU stall')&&!m.text().includes('404'))console.log('LOG',m.text())});
await p.setViewport({width:540,height:960,deviceScaleFactor:1});
await p.goto('http://localhost:8765/cel2.html'); await p.waitForFunction('window.ready===true',{timeout:90000});
for(const f of frames){const t0=Date.now();const info=await p.evaluate(f=>window.setFrame(f),f);
 const url=await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/jpeg',0.92));
 fs.writeFileSync(`t2_${f}.jpg`,Buffer.from(url.split(',')[1],'base64'));console.log(f,Date.now()-t0,'ms',info.stage);}
await b.close();
