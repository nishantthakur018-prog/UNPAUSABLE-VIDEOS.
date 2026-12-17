import puppeteer from 'puppeteer-core';
import fs from 'fs';
const [,,a,b,out]=process.argv; const A=+a,B=+b;
const BL=new Set();for(let f=122;f<=135;f++)BL.add(f);for(let f=716;f<=725;f++)BL.add(f);for(let f=1558;f<=1566;f++)BL.add(f);
const br=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await br.newPage(); p.on('pageerror',e=>console.log('ERR',e.message));
await p.setViewport({width:540,height:960,deviceScaleFactor:1});
await p.goto('http://localhost:8765/cel2.html'); await p.waitForFunction('window.ready===true',{timeout:90000});
const an={}; const grab=async()=>Buffer.from((await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/jpeg',0.94))).split(',')[1],'base64');
for(let f=A;f<=B;f++){
  const pad=String(f).padStart(4,'0');
  if(BL.has(f)){const offs=[-0.4,-0.2,0,0.2,0.4];for(let i=0;i<offs.length;i++){await p.evaluate((f)=>window.setFrame(f),f+offs[i]);fs.writeFileSync(`${out}/b${pad}_${i}.jpg`,await grab());}}
  const info=await p.evaluate(f=>window.setFrame(f),f); fs.writeFileSync(`${out}/f${pad}.jpg`,await grab()); an[f]=info;
  if(f%100===0)console.log('at',f);
}
fs.writeFileSync(`${out}/an_${A}.json`,JSON.stringify(an)); await br.close(); console.log('done',A,B);
