// timing sheet -> cues.json for the sound tools
import fs from "fs";
// only the maths is needed here: a tiny copy without the renderer
const tl=fs.readFileSync('src/timeline.js','utf8').replace(/import .*core.js';/,''),core=fs.readFileSync('src/core.js','utf8'),pick=n=>core.match(new RegExp('^(export )?const '+n+'=.*(\\n .*)*','m'))[0].replace('export ','');
const src=[pick('cl'),pick('rnd'),pick('EASE'),pick('P'),tl].join('\n');fs.writeFileSync('output/t.mjs',src);const m=await import('../output/t.mjs');fs.rmSync('output/t.mjs');fs.writeFileSync('assets/audio/cues.json',JSON.stringify({duration:m.DUR,sfx:m.SFX},null,1));console.log(m.SFX.length,'sound events',m.SFX.filter(e=>e.name==='month').map(e=>e.t.toFixed(2)).join(' '));
