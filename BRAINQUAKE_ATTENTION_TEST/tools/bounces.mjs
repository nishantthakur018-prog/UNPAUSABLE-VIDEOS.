// writes audio/bounces.json: film times of every floor bounce (live part, slow replay, and the loop-in before 25 s)
import fs from 'fs';import {BALLS,bounces} from '../src/sim.js';
const o=[];BALLS.forEach((b,i)=>{for(const s of bounces(b,-3,14))if(s>0)o.push({t:s,i,c:b[0]});
  for(const s of bounces(b,7.2,10.1))o.push({t:16.1+(s-7.2)*4.5/2.9,i,c:b[0],slow:1});
  for(const s of bounces(b,-2,0))o.push({t:s+25,i,c:b[0]})});
fs.writeFileSync('audio/bounces.json',JSON.stringify(o.sort((a,b)=>a.t-b.t)));console.log(o.length,'bounces');
