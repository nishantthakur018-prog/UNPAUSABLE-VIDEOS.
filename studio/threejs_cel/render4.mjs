import puppeteer from 'puppeteer-core';
import fs from 'fs';
const [,,a,b,out]=process.argv; const A=+a,B=+b;
const BL=new Set();
const br=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await br.newPage(); p.on('pageerror',e=>console.log('ERR',e.message));
await p.setViewport({width:540,height:960,deviceScaleFactor:1});
await p.goto('http://localhost:8765/engine.html'); await p.waitForFunction('window.ready===true',{timeout:90000});
const an={}; const grab=async()=>Buffer.from((await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/jpeg',0.94))).split(',')[1],'base64');
for(let f=A;f<=B;f++){
  const pad=String(f).padStart(4,'0');
  const sp=await p.evaluate(f=>window.spd(f),f);const isV=!(f>=91&&f<=570);
  if(isV&&sp>9){const offs=[-0.375,-0.125,0.125,0.375];for(let i=0;i<offs.length;i++){await p.evaluate((f)=>window.setFrame(f),f+offs[i]);fs.writeFileSync(`${out}/b${pad}_${i}.jpg`,await grab());}}
  const info=await p.evaluate(f=>window.setFrame(f),f); fs.writeFileSync(`${out}/f${pad}.jpg`,await grab()); an[f]=info;
  if(f%100===0)console.log('at',f);
}
fs.writeFileSync(`${out}/an_${A}.json`,JSON.stringify(an)); await br.close(); console.log('done',A,B);
