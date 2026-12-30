import {buildSync} from 'esbuild';import fs from 'fs';
buildSync({entryPoints:['src/audio_engine.js'],bundle:true,format:'esm',platform:'node',outfile:'/tmp/bq_cues.mjs',logLevel:'error'});const m=await import('/tmp/bq_cues.mjs');fs.writeFileSync('assets/audio/cues.json',JSON.stringify({duration:m.DUR,scenes:m.SCENES,sfx:m.SFX},null,1));console.log(m.SFX.length,'sound events, film',m.DUR,'s');
